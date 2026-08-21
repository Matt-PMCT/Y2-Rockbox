#!/usr/bin/env python3
"""Build the isolated Stock-UI Bluetooth V1 physical-test candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-v2-test.zip"
BASE_SHA256 = "0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA"
IMAGE_WORK = WORK / "beta2-07-bluetooth-stock-v1-images"
OUT = WORK / "beta2-07-bluetooth-stock-v1-test.zip"
OUT_SHA = WORK / "beta2-07-bluetooth-stock-v1-test.zip.sha256.txt"
REPORT = WORK / "beta2-07-bluetooth-stock-v1-build.json"
ZIP_TIMESTAMP = (2026, 8, 19, 16, 0, 0)
CPIO_MTIME = 1787126400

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
    "bluetooth_stock_v1_v99_tools",
    ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py",
)
PATCHER = v99.PATCHER
ROUTE_GUARD = v99.ROUTE_GUARD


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
            raise RuntimeError("Stock Bluetooth V1 package failed CRC")


def patch_route_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    identity = 'BUILD="y2-beta2-boot-v6-presentation-fail-open"'
    if text.count(identity) != 1:
        raise RuntimeError("Stock Bluetooth V1 route-guard identity drifted")
    text = text.replace(
        identity, 'BUILD="y2-beta2-bluetooth-stock-v1-redirect"', 1)

    constants_anchor = (
        'STOCK_MAIN="com.innioasis.y2/'
        'com.innioasis.y1.activity.MainActivity"\n'
    )
    constants = constants_anchor + (
        'STOCK_BLUETOOTH="com.innioasis.y2/'
        'com.innioasis.y1.bluetooth.BluetoothActivity"\n'
        'ANDROID_BLUETOOTH_ACTION="android.settings.BLUETOOTH_SETTINGS"\n'
    )
    if text.count(constants_anchor) != 1:
        raise RuntimeError("Stock Bluetooth V1 component anchor drifted")
    text = text.replace(constants_anchor, constants, 1)

    counters_anchor = 'REPAIRS=0\n'
    counters = counters_anchor + (
        'STOCK_BT_REDIRECT_ACTIVE=0\n'
        'STOCK_BT_REDIRECTS=0\n'
    )
    if text.count(counters_anchor) != 1:
        raise RuntimeError("Stock Bluetooth V1 counter anchor drifted")
    text = text.replace(counters_anchor, counters, 1)

    focus_anchor = r'''    FOCUS=""
    if { [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; } &&
       [ -n "$SIGNAL" ] && [ -f "$SIGNAL" ]; then
'''
    focus_replacement = r'''    FOCUS=""
    if [ "$ROUTE" = "stock" ] &&
       [ -n "$SIGNAL" ] && [ -f "$SIGNAL" ]; then
        FOCUS=$(dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity")
        case "$FOCUS" in
            *"$STOCK_BLUETOOTH"*)
                if [ "$STOCK_BT_REDIRECT_ACTIVE" -eq 0 ]; then
                    STOCK_BT_REDIRECT_ACTIVE=1
                    STOCK_BT_REDIRECTS=$((STOCK_BT_REDIRECTS + 1))
                    log_event "stock_bluetooth=redirect-begin count=$STOCK_BT_REDIRECTS source=$STOCK_BLUETOOTH target=$ANDROID_BLUETOOTH_ACTION policy=clear-stock-bluetooth-before-standard-settings"
                    echo "$FOCUS" >> "$LOG"
                    STOCK_MAIN_OUTPUT=$(am start -W -f 0x04000000 -n "$STOCK_MAIN" 2>&1)
                    STOCK_MAIN_EXIT=$?
                    ANDROID_BT_OUTPUT=$(am start -W -a "$ANDROID_BLUETOOTH_ACTION" 2>&1)
                    ANDROID_BT_EXIT=$?
                    log_event "stock_bluetooth=redirect-result count=$STOCK_BT_REDIRECTS main_exit=$STOCK_MAIN_EXIT settings_exit=$ANDROID_BT_EXIT"
                    echo "stock_main_output=$STOCK_MAIN_OUTPUT" >> "$LOG"
                    echo "android_bluetooth_output=$ANDROID_BT_OUTPUT" >> "$LOG"
                    chmod 0644 "$LOG"
                fi
                ;;
            *"$STOCK_MAIN"*)
                if [ "$STOCK_BT_REDIRECT_ACTIVE" -eq 1 ]; then
                    STOCK_BT_REDIRECT_ACTIVE=0
                    log_event "stock_bluetooth=redirect-rearmed count=$STOCK_BT_REDIRECTS reason=stock-main-foreground"
                fi
                ;;
        esac
    elif { [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; } &&
       [ -n "$SIGNAL" ] && [ -f "$SIGNAL" ]; then
'''
    if text.count(focus_anchor) != 1:
        raise RuntimeError("Stock Bluetooth V1 focus anchor drifted")
    text = text.replace(focus_anchor, focus_replacement, 1)
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Stock Bluetooth V1 image path: {IMAGE_WORK}")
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
        reports[name] = PATCHER.patch_image(
            name, {ROUTE_GUARD: patch_route_guard(source[ROUTE_GUARD])})
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("accepted Bluetooth V2 package is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Bluetooth V2 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    changed = [
        name for name in FIRMWARE_FILES
        if members[name] != base_firmware[name]
    ]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected Stock Bluetooth V1 delta: {changed}")

    manifest = {
        "package": "beta2-07-bluetooth-stock-v1-test",
        "release_gate": "Beta v1.2.0 item 7 reopened Stock-UI compatibility",
        "branch": "beta2/07-bluetooth-stock-ui",
        "iteration": "v1",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {
            "package": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": "Rockbox Bluetooth V2 accepted on hardware",
        },
        "root_cause": (
            "Stock's private BluetoothActivity stalls its hidden A2DP connect "
            "path while the same bond and speaker connect through Android Settings"
        ),
        "changes": [
            "detect only Stock's private BluetoothActivity on the Stock route",
            "clear that activity back to Stock MainActivity",
            "open the proven Android Bluetooth Settings action once per entry",
            "rearm only after Stock MainActivity returns to the foreground",
            "record redirect, result, and rearm evidence in the route log",
        ],
        "preserved": [
            "accepted Bluetooth V2 system image and Rockbox APK byte-for-byte",
            "signed Stock MyLauncher APK byte-for-byte",
            "Rockbox Bluetooth behavior and all non-Stock routes",
            "kernels, preloader, LK, logo, cache, userdata and partition layout",
        ],
        "changed_from_bluetooth_v2": changed,
        "boot_image_patches": image_reports,
        "image_sha256": {
            name: sha256_bytes(members[name]) for name in FIRMWARE_FILES
        },
        "device_action": "none",
    }
    members["BETA2-07-BLUETOOTH-STOCK-V1-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 07 - STOCK BLUETOOTH V1\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only boot.img and recovery.img change from accepted Bluetooth V2.\n"
        "Stock Bluetooth is redirected to Android's proven Bluetooth Settings.\n"
    ).encode("utf-8")
    members["beta2-07-bluetooth-stock-v1-test.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "changed_from_bluetooth_v2": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
