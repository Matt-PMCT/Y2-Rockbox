#!/usr/bin/env python3
"""Build the Beta 2 issue-01 boot-feedback v6 recovery candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-01-boot-feedback-v4-focused-test.zip"
BASE_SHA256 = "E8CE2B5C7E0A4DDA6D5C773CA0318216156BEA58558C564CFA4F588D4B4FB59D"
IMAGE_WORK = WORK / "beta2-01-boot-feedback-v6-images"
OUT = WORK / "beta2-01-boot-feedback-v6-recovery-test.zip"
OUT_SHA = WORK / "beta2-01-boot-feedback-v6-recovery-test.zip.sha256.txt"
REPORT = WORK / "beta2-01-boot-feedback-v6-validation.json"
ZIP_TIMESTAMP = (2026, 8, 14, 10, 30, 0)
CPIO_MTIME = 1786674600
FAIL_OPEN_SECONDS = 75


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v4 = load("beta2_boot_v6_v4", ROOT / "00_tools" / "build_y2_beta2_boot_feedback_v4.py")
PATCHER = v4.PATCHER
ROUTE_SCRIPT = v4.ROUTE_SCRIPT
ROUTE_GUARD = v4.ROUTE_GUARD


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V6 recovery ZIP failed CRC")


def patch_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    if text.count('BUILD="y2-beta2-boot-v4-native-release"') != 1:
        raise RuntimeError("V6 guard build anchor drifted")
    text = text.replace(
        'BUILD="y2-beta2-boot-v4-native-release"',
        'BUILD="y2-beta2-boot-v6-presentation-fail-open"', 1)
    if text.count("NATIVE_RELEASE_FAILSAFE_CYCLES=120") != 1:
        raise RuntimeError("V6 fail-open constant anchor drifted")
    text = text.replace(
        "NATIVE_RELEASE_FAILSAFE_CYCLES=120",
        f"NATIVE_RELEASE_FAILSAFE_CYCLES={FAIL_OPEN_SECONDS}", 1)

    start = text.find("coordinate_native_bootanimation() {")
    end = text.find('\nlog_event "guard=start policy=', start)
    if start < 0 or end < 0:
        raise RuntimeError("V6 release function anchors drifted")
    watcher = r'''native_presentation_release_watcher() {
    WATCH_ROUTE="$1"
    WATCH_CYCLE=0
    while [ "$(getprop "$ROUTE_PROPERTY")" = "$PHYSICAL_ROUTE" ]; do
        RELEASE_REASON=""
        case "$WATCH_ROUTE" in
            rockbox)
                ROOT_READY_OUTPUT=$("$CONTENT" query --uri "$ROOT_READY_URI" 2>&1)
                case "$ROOT_READY_OUTPUT" in
                    *"protocol_version=3"*"boot_id=$BOOT_ID"*"route=rockbox"*"root_ready=1"*)
                        RELEASE_REASON="rockbox-root-menu-ready"
                        ;;
                esac
                ;;
            stock|settings)
                if [ "$(getprop "$ANDROID_EXIT_PROPERTY" 2>/dev/null)" = "1" ]; then
                    RELEASE_REASON="android-framework-ready-$WATCH_ROUTE"
                fi
                ;;
        esac
        if [ -z "$RELEASE_REASON" ] && \
           [ "$WATCH_CYCLE" -ge "$NATIVE_RELEASE_FAILSAFE_CYCLES" ]; then
            RELEASE_REASON="presentation-timeout-fail-open-$WATCH_ROUTE"
        fi
        if [ -n "$RELEASE_REASON" ]; then
            setprop "$NATIVE_RELEASE_PROPERTY" 1
            if [ "$(getprop "$NATIVE_RELEASE_PROPERTY" 2>/dev/null)" = "1" ]; then
                log_event "bootanimation=released route=$WATCH_ROUTE reason=$RELEASE_REASON watcher_cycle=$WATCH_CYCLE hard_fail_open_seconds=$NATIVE_RELEASE_FAILSAFE_CYCLES"
            else
                log_event "bootanimation=release-failed route=$WATCH_ROUTE reason=$RELEASE_REASON property=$NATIVE_RELEASE_PROPERTY"
            fi
            return
        fi
        WATCH_CYCLE=$((WATCH_CYCLE + 1))
        sleep 1
    done
    setprop "$NATIVE_RELEASE_PROPERTY" 1
    log_event "bootanimation=released reason=physical-route-changed-fail-open route=$WATCH_ROUTE watcher_cycle=$WATCH_CYCLE"
}

start_native_presentation_release_watcher() {
    [ -n "$ROUTE" ] || return
    [ "$NATIVE_RELEASE_INITIALIZED" -ne 1 ] || return
    setprop "$NATIVE_RELEASE_PROPERTY" 0
    if [ "$(getprop "$NATIVE_RELEASE_PROPERTY" 2>/dev/null)" != "0" ]; then
        log_event "bootanimation=release-init-failed property=$NATIVE_RELEASE_PROPERTY"
        return
    fi
    NATIVE_RELEASE_INITIALIZED=1
    native_presentation_release_watcher "$ROUTE" &
    NATIVE_RELEASE_WATCHER_PID=$!
    log_event "bootanimation=release-armed route=$ROUTE property=$NATIVE_RELEASE_PROPERTY watcher_pid=$NATIVE_RELEASE_WATCHER_PID poll_seconds=1 hard_fail_open_seconds=$NATIVE_RELEASE_FAILSAFE_CYCLES launch_owner=unchanged-v4"
}
'''
    text = text[:start] + watcher + text[end:]
    old_loop = '''    resolve_route
    coordinate_native_bootanimation
    if [ "$ROUTE" = "settings" ] || [ "$ROUTE" = "rockbox" ]; then
'''
    new_loop = '''    resolve_route
    start_native_presentation_release_watcher
    if [ "$ROUTE" = "settings" ] || [ "$ROUTE" = "rockbox" ]; then
'''
    if text.count(old_loop) != 1:
        raise RuntimeError("V6 guard-loop anchor drifted")
    text = text.replace(old_loop, new_loop, 1)
    text = text.replace(
        "policy=native-animation-release-plus-system-broker",
        "policy=launch-independent-bounded-presentation-plus-system-broker",
        1,
    )
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    reports: dict[str, object] = {}
    for name in ("boot.img", "recovery.img"):
        path = IMAGE_WORK / name
        path.write_bytes(members[name])
        entries, *_ = PATCHER.ramdisk(path.read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        payloads = {ROUTE_GUARD: patch_guard(source[ROUTE_GUARD])}
        reports[name] = PATCHER.patch_image(name, payloads)
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Immutable v4 recovery base is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("v4 package failed CRC")
        ignored = {
            "BETA2-01-BOOT-V4-READ-ME-FIRST.txt",
            "beta2-01-boot-feedback-v4-focused-test.json",
        }
        names = [name for name in archive.namelist() if name not in ignored]
        members = {name: archive.read(name) for name in names}
    base_hashes = {name: sha256_bytes(data) for name, data in members.items()}
    boot_reports = patch_boot_images(members)
    changed = [name for name in names if sha256_bytes(members[name]) != base_hashes[name]]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"Unexpected v6 delta from v4: {changed}")
    manifest = {
        "package": "beta2-01-boot-feedback-v6-recovery-test",
        "branch": "beta2/01-boot-feedback-presentation",
        "iteration": "v6",
        "status": "offline recovery-test candidate; not a Beta 2 release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "v4 launched Rockbox; v5 launch regression rejected"},
        "changes": [
            "restore the exact v4 system image and Rockbox launch implementation",
            "run native-animation release in an independent one-second watcher",
            f"release presentation unconditionally after {FAIL_OPEN_SECONDS} seconds",
            "release presentation immediately if the physical route changes",
        ],
        "preserved": [
            "v4 Android system image and APK byte-for-byte",
            "v4 writable-storage launch gate byte-for-byte",
            "v4 route script byte-for-byte in boot and recovery",
            "v4 kernels, preloader, LK, logo and partition layout byte-for-byte",
        ],
        "safety_rule": (
            "The animation may cover boot but cannot decide whether Rockbox launches, "
            "and it cannot remain visible beyond the bounded fail-open."
        ),
        "known_limit": (
            "V6 prioritizes restoration of boot function. The early static LK frame and "
            "Android display dim remain open presentation defects."
        ),
        "boot_image_patches": boot_reports,
        "changed_from_v4": changed,
        "image_sha256": {name: sha256_bytes(data) for name, data in sorted(members.items())
                         if name != "MT6582_Android_scatter.txt"},
        "device_action": "none",
    }
    members["BETA2-01-BOOT-V6-READ-ME-FIRST.txt"] = (
        "BETA 2 ISSUE 01 - BOOT FEEDBACK V6 RECOVERY TEST\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA 2 RELEASE.\n"
        "V6 restores the exact v4 Rockbox launch implementation and makes the "
        f"native animation presentation-only with a {FAIL_OPEN_SECONDS}-second fail-open.\n"
    ).encode("utf-8")
    members["beta2-01-boot-feedback-v6-recovery-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    deterministic_zip(OUT, members)
    manifest["package_sha256"] = sha256(OUT)
    manifest["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({"zip": str(OUT), "bytes": OUT.stat().st_size,
                      "sha256": sha256(OUT), "changed_from_v4": changed,
                      "device_action": "none"}, indent=2))


if __name__ == "__main__":
    main()
