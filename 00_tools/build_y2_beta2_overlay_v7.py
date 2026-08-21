#!/usr/bin/env python3
"""Build Overlay V7 with a Rockbox-only stable-disconnect USB latch."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-04-overlay-v6-test.zip"
BASE_SHA256 = "FEED939F3CAC7E99EF631AAD0F844DC7D9565AF243254FA7CC4C53B0E134F266"
IMAGE_WORK = WORK / "beta2-04-overlay-v7-images"
OUT = WORK / "beta2-04-overlay-v7-test.zip"
OUT_SHA = WORK / "beta2-04-overlay-v7-test.zip.sha256.txt"
REPORT = WORK / "beta2-04-overlay-v7-validation.json"
ZIP_TIMESTAMP = (2026, 8, 16, 5, 0, 0)
CPIO_MTIME = 1786856400
DISCONNECT_REARM_CYCLES = 5

FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v99 = load(
    "overlay_v7_v99_tools",
    ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py",
)
PATCHER = v99.PATCHER
USB_GUARD = v99.USB_GUARD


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
            raise RuntimeError("item 4 Overlay V7 package failed CRC")


def patch_usb_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    identity = 'BUILD="y2-v99-first-connect-usb-repair"'
    if text.count(identity) != 1:
        raise RuntimeError("Overlay V7 USB broker identity anchor drifted")
    text = text.replace(
        identity, 'BUILD="y2-beta2-overlay-v7-usb-session-latch"', 1
    )

    loop_start = text.find('LAST_STATE="unknown"\n')
    if loop_start < 0 or text.count('while true; do\n') != 1:
        raise RuntimeError("Overlay V7 USB broker loop anchor drifted")
    old_loop = text[loop_start:]
    required = (
        'PROMPTED=0',
        'action=root-start',
        'action=connection-ended',
        'action=stop-hidden-stock-after-rockbox-return',
    )
    if any(token not in old_loop for token in required):
        raise RuntimeError("Overlay V7 USB broker behavior anchor drifted")

    new_loop = f'''LAST_STATE="unknown"
PROMPTED=0
USB_SESSION_LATCHED=0
DISCONNECT_CYCLES=0
DISCONNECT_REARM_CYCLES={DISCONNECT_REARM_CYCLES}
log_event "broker=start route=$ROUTE route_wait=$WAIT parser=shell-builtins authority=root-init-shell activity=$USB_ACTIVITY policy=rockbox-session-latched-stable-disconnect-rearm rearm_cycles=$DISCONNECT_REARM_CYCLES"
while true; do
    STATE=$(cat "$STATE_FILE" 2>/dev/null)
    [ -n "$STATE" ] || STATE="unknown"
    if [ "$STATE" != "$LAST_STATE" ]; then
        log_event "usb_state_change previous=$LAST_STATE current=$STATE config=$(getprop sys.usb.config) framework_state=$(getprop sys.usb.state) session_latched=$USB_SESSION_LATCHED disconnect_cycles=$DISCONNECT_CYCLES prompted=$PROMPTED"
    fi
    if [ "$STATE" = "CONFIGURED" ] || [ "$STATE" = "CONNECTED" ]; then
        if [ "$ROUTE" = "rockbox" ]; then
            if [ "$USB_SESSION_LATCHED" -eq 0 ]; then
                USB_SESSION_LATCHED=1
                log_event "usb=$STATE action=session-latched reason=new-stable-connection"
            elif [ "$DISCONNECT_CYCLES" -gt 0 ]; then
                log_event "usb=$STATE action=transient-reconfigure-suppressed disconnect_cycles=$DISCONNECT_CYCLES prompted=$PROMPTED"
            fi
            DISCONNECT_CYCLES=0
        fi
        if [ "$PROMPTED" -eq 0 ]; then
            RESULT_FILE="$DATA_ROOT/.usb-activity-$BOOT_ID.txt"
            am start -W -n "$USB_ACTIVITY" > "$RESULT_FILE" 2>&1
            RESULT=$?
            HAS_ERROR=0
            if grep -E "Error:|Exception|Permission Denial|does not exist" "$RESULT_FILE" >/dev/null 2>&1; then
                HAS_ERROR=1
            fi
            log_event "usb=$STATE action=root-start result=$RESULT has_error=$HAS_ERROR"
            cat "$RESULT_FILE" >> "$LOG"
            rm -f "$RESULT_FILE"
            if [ "$RESULT" -eq 0 ] && [ "$HAS_ERROR" -eq 0 ]; then
                PROMPTED=1
            fi
        fi
    else
        if [ "$LAST_STATE" = "CONFIGURED" ] || [ "$LAST_STATE" = "CONNECTED" ]; then
            log_event "usb=$STATE action=connection-ended-candidate"
            if [ "$ROUTE" = "rockbox" ]; then
                am force-stop com.innioasis.y2 >> "$LOG" 2>&1
                log_event "usb=$STATE action=stop-hidden-stock-after-rockbox-return"
            fi
        fi
        if [ "$ROUTE" = "rockbox" ] && [ "$USB_SESSION_LATCHED" -eq 1 ]; then
            DISCONNECT_CYCLES=$((DISCONNECT_CYCLES + 1))
            if [ "$DISCONNECT_CYCLES" -ge "$DISCONNECT_REARM_CYCLES" ]; then
                USB_SESSION_LATCHED=0
                DISCONNECT_CYCLES=0
                PROMPTED=0
                log_event "usb=$STATE action=session-rearmed reason=stable-disconnect stable_cycles=$DISCONNECT_REARM_CYCLES"
            fi
        else
            PROMPTED=0
        fi
    fi
    LAST_STATE="$STATE"
    sleep 1
done
'''
    return (text[:loop_start] + new_loop).encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"Unsafe Overlay V7 image work path: {IMAGE_WORK}")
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
        payloads = {USB_GUARD: patch_usb_guard(source[USB_GUARD])}
        reports[name] = PATCHER.patch_image(name, payloads)
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("physical Overlay V6 package is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Overlay V6 base failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected item 4 Overlay V7 delta: {changed}")

    manifest = {
        "package": "beta2-04-overlay-v7-test",
        "release_gate": "Beta v1.2.0 item 4",
        "branch": "beta2/04-rockbox-stock-overlay-suppression",
        "iteration": "v7",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {
            "package": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": (
                "hidden cleanup passed without artifacts or crash popup; "
                "USB activity reopened after same-cable reconfiguration"
            ),
        },
        "changes": [
            "latch the Rockbox USB prompt for the current cable session",
            "preserve the latch across brief disconnected/configured reconfiguration",
            f"rearm only after {DISCONNECT_REARM_CYCLES} consecutive disconnected polls",
            "retain V6 hidden Stock cleanup on each disconnect edge",
        ],
        "physical_pass_gate": [
            "USB storage opens once on initial cable connection",
            "Rockbox returns cleanly after storage is turned off",
            "USB storage does not reopen while the same cable remains connected",
            "after physical unplug and a five-second wait, reconnect opens USB once",
            "no upper-right artifacts and no Y1 crash popup",
        ],
        "preserved": [
            "V6 system.img and Rockbox APK byte-for-byte",
            "V6 hidden Stock cleanup request and acknowledgement",
            "Stock-route USB prompt behavior",
            "kernels, preloader, LK, logo, cache, userdata and partition layout",
        ],
        "boot_image_patches": image_reports,
        "changed_from_v6": changed,
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    members["BETA2-04-OVERLAY-V7-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 04 - ROCKBOX STOCK-OVERLAY SUPPRESSION V7\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only boot.img and recovery.img change from physical Overlay V6.\n"
        "V7 suppresses same-cable USB prompt re-entry.\n"
    ).encode("utf-8")
    members["beta2-04-overlay-v7-test.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    manifest["package_sha256"] = sha256(OUT)
    manifest["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "changed_from_v6": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
