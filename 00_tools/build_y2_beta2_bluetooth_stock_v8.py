#!/usr/bin/env python3
"""Build Stock Bluetooth V8 with a single native Stock startup handoff."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-stock-v7-test.zip"
BASE_SHA256 = "1A66A8CD252F3D9997C411EA08991A19A74F8AB6C577530320492D88FA5BB0B8"
IMAGE_WORK = WORK / "beta2-07-bluetooth-stock-v8-images"
OUT = WORK / "beta2-07-bluetooth-stock-v8-test.zip"
OUT_SHA = WORK / "beta2-07-bluetooth-stock-v8-test.zip.sha256.txt"
REPORT = WORK / "beta2-07-bluetooth-stock-v8-build.json"
ZIP_TIMESTAMP = (2026, 8, 21, 22, 0, 0)
CPIO_MTIME = 1787342400

FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)
ROUTE_SCRIPT = "sbin/y2v36route.sh"
GUARD_SCRIPT = "sbin/y2v40routeguard.sh"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v7 = load(
    "bluetooth_stock_v8_v7_tools",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v7.py",
)
PATCHER = v7.PATCHER


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise RuntimeError(f"Stock Bluetooth V8 {label} anchor drifted")
    return text.replace(old, new, 1)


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
            raise RuntimeError("Stock Bluetooth V8 package failed CRC")


def patch_route_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v7-clean-presentation-handoff"',
        'BUILD="y2-beta2-bluetooth-stock-v8-native-stock-startup"',
        "route identity",
    )
    old_target = r'''snapshot_has_target() {
    if [ -z "$TARGET_PACKAGE" ] || [ -z "$TARGET_CLASS" ]; then
        return 1
    fi
    echo "$1" | grep -F "$TARGET_PACKAGE" | grep -F "$TARGET_CLASS" >/dev/null 2>&1
}
'''
    new_target = r'''snapshot_has_target() {
    if [ -z "$TARGET_PACKAGE" ] || [ -z "$TARGET_CLASS" ]; then
        return 1
    fi
    if [ "$ROUTE" = "stock" ]; then
        # Splash, first-run language selection, scan dialogs and Main are all
        # legitimate signed Stock-owned foreground states. Requiring Main alone
        # made V7 relaunch it ten times while SetLanguageActivity was correctly
        # in front, disrupting first-use media scanning and forcing timeout.
        echo "$1" | grep -F "$STOCK_PACKAGE/" >/dev/null 2>&1
        return $?
    fi
    echo "$1" | grep -F "$TARGET_PACKAGE" | grep -F "$TARGET_CLASS" >/dev/null 2>&1
}
'''
    text = replace_once(text, old_target, new_target, "Stock foreground family")
    old_handoff = r'''if [ "$ROUTE" = "stock" ] &&
   [ "$PHYSICAL_ROUTE_SOURCE" = "lk-sw-reboot-marker-volume-up" ]; then
    STOCK_HANDOFF_ATTEMPT=0
    STOCK_HANDOFF_OK=0
    while [ "$STOCK_HANDOFF_ATTEMPT" -lt 10 ]; do
        STOCK_HANDOFF_RESULT="$OUT/.stock-handoff-$STOCK_HANDOFF_ATTEMPT.txt"
        am start -W -f 0x04000000 -n "$TARGET_COMPONENT" > "$STOCK_HANDOFF_RESULT" 2>&1
        STOCK_HANDOFF_WRAPPER_RESULT=$?
        STOCK_HANDOFF_ERROR=0
        if grep -E "Error:|Exception|Permission Denial|does not exist" \
                "$STOCK_HANDOFF_RESULT" >/dev/null 2>&1; then
            STOCK_HANDOFF_ERROR=1
        fi
        STOCK_HANDOFF_FOCUS=$(foreground_snapshot)
        {
            echo "stock_handoff_attempt=$STOCK_HANDOFF_ATTEMPT wrapper_result=$STOCK_HANDOFF_WRAPPER_RESULT error=$STOCK_HANDOFF_ERROR date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
            cat "$STOCK_HANDOFF_RESULT"
            echo "--- foreground after explicit Stock start ---"
            echo "$STOCK_HANDOFF_FOCUS"
        } >> "$OUT/08-route-dispatch.txt"
        rm -f "$STOCK_HANDOFF_RESULT"
        if [ "$STOCK_HANDOFF_WRAPPER_RESULT" -eq 0 ] &&
           [ "$STOCK_HANDOFF_ERROR" -eq 0 ] &&
           snapshot_has_target "$STOCK_HANDOFF_FOCUS"; then
            STOCK_HANDOFF_OK=1
            echo "stock_handoff=success attempt=$STOCK_HANDOFF_ATTEMPT component=$TARGET_COMPONENT" >> "$OUT/08-route-dispatch.txt"
            break
        fi
        STOCK_HANDOFF_ATTEMPT=$((STOCK_HANDOFF_ATTEMPT + 1))
        sleep 1
    done
    if [ "$STOCK_HANDOFF_OK" -ne 1 ]; then
        echo "stock_handoff=failed attempts=$STOCK_HANDOFF_ATTEMPT action=retain-diagnostics" >> "$OUT/08-route-dispatch.txt"
        finish_capture fail-safe explicit-stock-handoff-failed
    fi
fi
'''
    new_handoff = r'''if [ "$ROUTE" = "stock" ] &&
   [ "$PHYSICAL_ROUTE_SOURCE" = "lk-sw-reboot-marker-volume-up" ]; then
    # Start Stock once through its real HOME/Splash entry point. From here its
    # own signed application controls Splash -> first-run language -> Main and
    # the first-use database scan. Never relaunch Main over a valid Stock page.
    STOCK_HANDOFF_RESULT="$OUT/.stock-handoff-single.txt"
    am start -W -f 0x10000000 -n "$STOCK_HOME_ACTIVITY" > "$STOCK_HANDOFF_RESULT" 2>&1
    STOCK_HANDOFF_WRAPPER_RESULT=$?
    STOCK_HANDOFF_ERROR=0
    if grep -E "Error:|Exception|Permission Denial|does not exist" \
            "$STOCK_HANDOFF_RESULT" >/dev/null 2>&1; then
        STOCK_HANDOFF_ERROR=1
    fi
    STOCK_HANDOFF_FOCUS=$(foreground_snapshot)
    {
        echo "stock_handoff=single-native-splash-start wrapper_result=$STOCK_HANDOFF_WRAPPER_RESULT error=$STOCK_HANDOFF_ERROR date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
        cat "$STOCK_HANDOFF_RESULT"
        echo "--- foreground after single native Stock start ---"
        echo "$STOCK_HANDOFF_FOCUS"
    } >> "$OUT/08-route-dispatch.txt"
    rm -f "$STOCK_HANDOFF_RESULT"
    if [ "$STOCK_HANDOFF_WRAPPER_RESULT" -ne 0 ] ||
       [ "$STOCK_HANDOFF_ERROR" -ne 0 ]; then
        echo "stock_handoff=failed action=retain-diagnostics" >> "$OUT/08-route-dispatch.txt"
        finish_capture fail-safe native-stock-splash-start-failed
    fi
    echo "stock_handoff=submitted-once component=$STOCK_HOME_ACTIVITY followup=passive-stock-foreground-proof" >> "$OUT/08-route-dispatch.txt"
fi
'''
    text = replace_once(text, old_handoff, new_handoff, "single Stock startup")
    return text.encode("ascii")


def patch_guard_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v7-clean-presentation-handoff"',
        'BUILD="y2-beta2-bluetooth-stock-v8-native-stock-startup"',
        "guard identity",
    )
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Stock Bluetooth V8 image path: {IMAGE_WORK}")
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
        reports[name] = PATCHER.patch_image(name, {
            ROUTE_SCRIPT: patch_route_script(source[ROUTE_SCRIPT]),
            GUARD_SCRIPT: patch_guard_script(source[GUARD_SCRIPT]),
        })
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Stock Bluetooth V7 package is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Stock Bluetooth V7 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    changed = [name for name in FIRMWARE_FILES if members[name] != base_firmware[name]]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected Stock Bluetooth V8 delta: {changed}")

    manifest = {
        "package": "beta2-07-bluetooth-stock-v8-test",
        "release_gate": "Beta v1.2.0 item 7 integrated Stock startup and media scan",
        "branch": "beta2/07-bluetooth-stock-ui",
        "iteration": "v8",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256},
        "evidence": {
            "v7_failure": "valid SetLanguageActivity was rejected as not MainActivity, causing ten repeated Main starts and a 75-second presentation fail-open",
            "storage_state": "Stock Files saw SD music; Stock database remained empty because the first-use scan path was disrupted",
        },
        "changes": [
            "start signed Stock SplashActivity exactly once on the reconstructed Volume-Up route",
            "passively accept any foreground Activity owned by the signed Stock package, including Splash, first-run language and Main",
            "never relaunch MainActivity over a legitimate Stock first-run screen",
            "retain V7 Rockbox hidden-Stock cleanup and foreground-bound presentation release",
        ],
        "preserved": [
            "accepted Rockbox Bluetooth V2 and official Stock Bluetooth/launcher/media payloads",
            "V7 LK SW_REBOOT marker and every system, userdata, cache and hardware partition byte",
            "Rockbox route behavior outside the two route/guard script identities",
        ],
        "changed_from_stock_v7": changed,
        "boot_image_patches": image_reports,
        "image_sha256": {name: sha256_bytes(members[name]) for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    members["BETA2-07-BLUETOOTH-STOCK-V8-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 07 - STOCK BLUETOOTH V8\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Stock starts once through its native Splash/language/Main sequence.\n"
    ).encode("utf-8")
    members["beta2-07-bluetooth-stock-v8-test.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")
    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT), "changed_from_stock_v7": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
