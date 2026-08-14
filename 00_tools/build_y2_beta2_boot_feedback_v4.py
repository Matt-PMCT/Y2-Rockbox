#!/usr/bin/env python3
"""Build the Beta 2 issue-01 boot-feedback v4 focused-test package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-01-boot-feedback-v3-focused-test.zip"
BASE_SHA256 = "359BCABF54482B49004AF6239769F8E2FD769F3065E191A86BE7D09B5FBD374B"
SYSTEM = WORK / "y2-rockbox-system-prototype-beta2v4-native-release" / "system.img"
APK = WORK / "rockbox-android-y2-beta2-boot-v4" / "rockbox-y2-beta2-boot-v4.apk"
IMAGE_WORK = WORK / "beta2-01-boot-feedback-v4-images"
OUT = WORK / "beta2-01-boot-feedback-v4-focused-test.zip"
OUT_SHA = WORK / "beta2-01-boot-feedback-v4-focused-test.zip.sha256.txt"
REPORT = WORK / "beta2-01-boot-feedback-v4-validation.json"
ZIP_TIMESTAMP = (2026, 8, 14, 0, 20, 0)
CPIO_MTIME = 1786690800


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v3 = load("beta2_boot_v4_v3", ROOT / "00_tools" / "build_y2_beta2_boot_feedback_v3.py")
PATCHER = v3.PATCHER
ROUTE_SCRIPT = v3.ROUTE_SCRIPT
ROUTE_GUARD = v3.v99.ROUTE_GUARD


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
            raise RuntimeError("V4 focused-test ZIP failed CRC")


def patch_route(data: bytes) -> bytes:
    text = data.decode("ascii")
    if text.count('BUILD="y2-beta2-boot-v3"') != 1:
        raise RuntimeError("V4 route build anchor drifted")
    text = text.replace(
        'BUILD="y2-beta2-boot-v3"', 'BUILD="y2-beta2-boot-v4"', 1)
    old = r'''    if [ "$PACKAGE_SERVICE" -eq 1 ] && \
       [ "$ACTIVITY_SERVICE" -eq 1 ] && \
       [ "$ROUTE_RECEIVER" -eq 1 ]; then
        case "$ROUTE" in
            settings)
                ROUTE_READINESS=1
                ;;
            stock)
                [ "$BOOT_COMPLETE" -eq 1 ] && ROUTE_READINESS=1
                ;;
            rockbox)
                ROUTE_READINESS=1
                ;;
        esac
    fi
'''
    new = r'''    if [ "$PACKAGE_SERVICE" -eq 1 ] && \
       [ "$ACTIVITY_SERVICE" -eq 1 ]; then
        case "$ROUTE" in
            settings)
                [ "$ROUTE_RECEIVER" -eq 1 ] && ROUTE_READINESS=1
                ;;
            stock)
                if [ "$ROUTE_RECEIVER" -eq 1 ] && \
                   [ "$BOOT_COMPLETE" -eq 1 ]; then
                    ROUTE_READINESS=1
                fi
                ;;
            rockbox)
                if [ "$ROUTE_STORAGE_READY" -eq 1 ]; then
                    ROUTE_READINESS=1
                fi
                ;;
        esac
    fi
'''
    if text.count(old) != 1:
        raise RuntimeError("V4 route readiness anchor drifted")
    text = text.replace(old, new, 1)
    text = text.replace(
        "Rockbox starts its animation owner at Android service readiness",
        "Rockbox starts behind the native animation when writable storage is ready",
        1,
    )
    text = text.replace(
        'echo "service.bootanim.exit=$(getprop service.bootanim.exit 2>/dev/null)"',
        'echo "service.bootanim.exit=$(getprop service.bootanim.exit 2>/dev/null)"\n'
        '    echo "y2.bootanim.rootready=$(getprop y2.bootanim.rootready 2>/dev/null)"',
        1,
    )
    return text.encode("ascii")


def patch_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    if text.count('BUILD="y2-v99-system-broker-launcher-v5"') != 1:
        raise RuntimeError("V4 guard build anchor drifted")
    text = text.replace(
        'BUILD="y2-v99-system-broker-launcher-v5"',
        'BUILD="y2-beta2-boot-v4-native-release"', 1)
    constants = '''CONTENT="/system/bin/content"
ROOT_READY_URI="content://org.rockbox.y2.bootroutes/root_ready"
NATIVE_RELEASE_PROPERTY="y2.bootanim.rootready"
ANDROID_EXIT_PROPERTY="service.bootanim.exit"
NATIVE_RELEASED=0
NATIVE_RELEASE_INITIALIZED=0
NATIVE_RELEASE_FAILSAFE_CYCLES=120
'''
    anchor = 'BROKER_POLL_ERROR=""\n\nread_kv() {'
    if text.count(anchor) != 1:
        raise RuntimeError("V4 guard constants anchor drifted")
    text = text.replace(
        anchor, 'BROKER_POLL_ERROR=""\n' + constants + '\nread_kv() {', 1)

    release_function = r'''
coordinate_native_bootanimation() {
    [ -n "$ROUTE" ] || return
    if [ "$NATIVE_RELEASE_INITIALIZED" -ne 1 ]; then
        setprop "$NATIVE_RELEASE_PROPERTY" 0
        if [ "$(getprop "$NATIVE_RELEASE_PROPERTY" 2>/dev/null)" != "0" ]; then
            log_event "bootanimation=release-init-failed property=$NATIVE_RELEASE_PROPERTY"
            return
        fi
        NATIVE_RELEASE_INITIALIZED=1
        log_event "bootanimation=release-armed route=$ROUTE property=$NATIVE_RELEASE_PROPERTY"
    fi
    [ "$NATIVE_RELEASED" -ne 1 ] || return

    RELEASE_REASON=""
    case "$ROUTE" in
        rockbox)
            ROOT_READY_OUTPUT=$("$CONTENT" query --uri "$ROOT_READY_URI" 2>&1)
            case "$ROOT_READY_OUTPUT" in
                *"protocol_version=3"*"boot_id=$BOOT_ID"*"route=rockbox"*"root_ready=1"*)
                    RELEASE_REASON="rockbox-root-menu-ready"
                    ;;
            esac
            if [ -n "$RELEASE_REASON" ]; then
                :
            elif [ "$CYCLE" -ge "$NATIVE_RELEASE_FAILSAFE_CYCLES" ]; then
                RELEASE_REASON="rockbox-root-ready-timeout-fail-open"
            fi
            ;;
        stock|settings)
            if [ "$(getprop "$ANDROID_EXIT_PROPERTY" 2>/dev/null)" = "1" ]; then
                RELEASE_REASON="android-framework-ready-$ROUTE"
            fi
            ;;
    esac
    [ -n "$RELEASE_REASON" ] || return
    setprop "$NATIVE_RELEASE_PROPERTY" 1
    if [ "$(getprop "$NATIVE_RELEASE_PROPERTY" 2>/dev/null)" = "1" ]; then
        NATIVE_RELEASED=1
        log_event "bootanimation=released route=$ROUTE reason=$RELEASE_REASON cycle=$CYCLE ready_uri=$ROOT_READY_URI"
    else
        log_event "bootanimation=release-failed route=$ROUTE reason=$RELEASE_REASON property=$NATIVE_RELEASE_PROPERTY"
    fi
}
'''
    guard_start = 'log_event "guard=start policy='
    if text.count(guard_start) != 1:
        raise RuntimeError("V4 guard function anchor drifted")
    text = text.replace(guard_start, release_function + guard_start, 1)
    loop_anchor = '''    resolve_route
    if [ "$ROUTE" = "settings" ] || [ "$ROUTE" = "rockbox" ]; then
'''
    loop_new = '''    resolve_route
    coordinate_native_bootanimation
    if [ "$ROUTE" = "settings" ] || [ "$ROUTE" = "rockbox" ]; then
'''
    if text.count(loop_anchor) != 1:
        raise RuntimeError("V4 guard loop anchor drifted")
    text = text.replace(loop_anchor, loop_new, 1)
    text = text.replace(
        "policy=rockbox-clock-plus-settings-save-system-broker",
        "policy=native-animation-release-plus-system-broker",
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
        payloads = {
            ROUTE_SCRIPT: patch_route(source[ROUTE_SCRIPT]),
            ROUTE_GUARD: patch_guard(source[ROUTE_GUARD]),
        }
        reports[name] = PATCHER.patch_image(name, payloads)
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    for path, label in ((BASE, "v3 package"), (SYSTEM, "v4 system"), (APK, "v4 APK")):
        if not path.is_file():
            raise RuntimeError(f"Missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Immutable v3 package drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("v3 package failed CRC")
        ignored = {
            "BETA2-01-BOOT-V3-READ-ME-FIRST.txt",
            "beta2-01-boot-feedback-v3-focused-test.json",
        }
        names = [name for name in archive.namelist() if name not in ignored]
        members = {name: archive.read(name) for name in names}
    base_hashes = {name: sha256_bytes(data) for name, data in members.items()}
    boot_reports = patch_boot_images(members)
    members["system.img"] = SYSTEM.read_bytes()
    changed = [name for name in names if sha256_bytes(members[name]) != base_hashes[name]]
    if changed != ["boot.img", "recovery.img", "system.img"]:
        raise RuntimeError(f"Unexpected v4 delta from v3: {changed}")
    manifest = {
        "package": "beta2-01-boot-feedback-v4-focused-test",
        "branch": "beta2/01-boot-feedback-presentation",
        "iteration": "v4",
        "status": "offline focused-test candidate; not a Beta 2 release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "immediate haptic passed; continuous animation failed"},
        "changes": [
            "keep the native SPYCE animation alive past Android's generic boot exit",
            "launch Rockbox behind that native animation once writable storage is ready",
            "publish a boot-ID-bound release signal only after the root menu is drawn",
            "release the native animation after root readiness and the second haptic",
            "remove the competing Java cold-boot animation overlay and brightness request",
            "fail open after 120 guard cycles if Rockbox never reports root readiness",
        ],
        "preserved": [
            "v2 LK immediate haptic and backlight patch",
            "v2 MTK first-frame logo slots",
            "Volume-Up, Volume-Down and both-volume route behavior",
            "preloader, LK, logo and partition layout",
        ],
        "known_limit": (
            "The pre-Android interval remains a static first frame because the repository "
            "contains no Y2 LK/kernel display source for a safe early frame animator."
        ),
        "boot_image_patches": boot_reports,
        "changed_from_v3": changed,
        "apk_sha256": sha256(APK),
        "system_sha256": sha256(SYSTEM),
        "image_sha256": {name: sha256_bytes(data) for name, data in sorted(members.items())
                         if name != "MT6582_Android_scatter.txt"},
        "device_action": "none",
    }
    members["BETA2-01-BOOT-V4-READ-ME-FIRST.txt"] = (
        "BETA 2 ISSUE 01 - BOOT FEEDBACK V4 FOCUSED TEST\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA 2 RELEASE.\n"
        "V4 makes the native SPYCE animation own the full Android-to-Rockbox "
        "handoff and releases it only after the Rockbox root menu is ready.\n"
    ).encode("utf-8")
    members["beta2-01-boot-feedback-v4-focused-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    deterministic_zip(OUT, members)
    manifest["package_sha256"] = sha256(OUT)
    manifest["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({"zip": str(OUT), "bytes": OUT.stat().st_size,
                      "sha256": sha256(OUT), "changed_from_v3": changed,
                      "device_action": "none"}, indent=2))


if __name__ == "__main__":
    main()
