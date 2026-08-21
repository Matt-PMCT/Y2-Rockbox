#!/usr/bin/env python3
"""Build Stock Bluetooth V7 with clean route-specific presentation handoff."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-stock-v6-test.zip"
BASE_SHA256 = "D729B48953235E5BA1E248CDE8D32469059675418B575541AFCE7DDF232220A3"
IMAGE_WORK = WORK / "beta2-07-bluetooth-stock-v7-images"
OUT = WORK / "beta2-07-bluetooth-stock-v7-test.zip"
OUT_SHA = WORK / "beta2-07-bluetooth-stock-v7-test.zip.sha256.txt"
REPORT = WORK / "beta2-07-bluetooth-stock-v7-build.json"
ZIP_TIMESTAMP = (2026, 8, 21, 21, 0, 0)
CPIO_MTIME = 1787338800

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


v6 = load(
    "bluetooth_stock_v7_v6_tools",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v6.py",
)
PATCHER = v6.PATCHER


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
        raise RuntimeError(f"Stock Bluetooth V7 {label} anchor drifted")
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
            raise RuntimeError("Stock Bluetooth V7 package failed CRC")


def patch_route_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v6-explicit-stock-handoff"',
        'BUILD="y2-beta2-bluetooth-stock-v7-clean-presentation-handoff"',
        "route identity",
    )
    anchor = r'''            record_stock_processes_inline
            echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) inline=target-foreground-proved action=observe-only-single-owner-coordinator" >> "$INLINE_LOG"
            if [ "$ROUTE" = "stock" ]; then
'''
    replacement = r'''            record_stock_processes_inline
            if [ "$ROUTE" = "rockbox" ]; then
                # A paired A2DP reconnect can restart Y1Application after the
                # earlier route-policy force-stop. That application always starts
                # StateBarService, whose vendor window is the upper-right residue.
                # Remove it while native bootanimation still owns the display;
                # Rockbox's first complete framebuffer is posted afterwards.
                echo "event=rockbox-cold-handoff-stock-cleanup-begin" >> "$OUT/09-route-outcome-timeline.txt"
                am force-stop "$STOCK_PACKAGE" >> "$OUT/09-route-outcome-timeline.txt" 2>&1
                if ps | grep -F " $STOCK_PACKAGE " >/dev/null 2>&1; then
                    echo "event=rockbox-cold-handoff-stock-cleanup-failed" >> "$OUT/09-route-outcome-timeline.txt"
                    finish_capture fail-safe rockbox-hidden-stock-cleanup-failed
                fi
                echo "event=rockbox-cold-handoff-stock-cleanup-complete" >> "$OUT/09-route-outcome-timeline.txt"
            fi
            echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) inline=target-foreground-proved action=single-owner-route-cleanup-complete" >> "$INLINE_LOG"
            if [ "$ROUTE" = "stock" ]; then
'''
    text = replace_once(text, anchor, replacement, "Rockbox cold-handoff cleanup")
    early_haptic = r'''if [ "$ROUTE" != "rockbox" ] &&
   [ -w /sys/class/timed_output/vibrator/enable ]; then
    echo 65 > /sys/class/timed_output/vibrator/enable
fi
'''
    gated_haptic = r'''if [ "$ROUTE" != "rockbox" ] &&
   { [ "$ROUTE" != "stock" ] ||
     [ "$PHYSICAL_ROUTE_SOURCE" != "lk-sw-reboot-marker-volume-up" ]; } &&
   [ -w /sys/class/timed_output/vibrator/enable ]; then
    echo 65 > /sys/class/timed_output/vibrator/enable
fi
'''
    text = replace_once(
        text, early_haptic, gated_haptic,
        "defer explicit Stock ready haptic",
    )
    stock_marker = r'''                echo "event=stock-runtime-isolation-complete marker=$STOCK_QUIESCED" >> "$OUT/09-route-outcome-timeline.txt"
            fi
'''
    stock_marker_with_haptic = r'''                echo "event=stock-runtime-isolation-complete marker=$STOCK_QUIESCED" >> "$OUT/09-route-outcome-timeline.txt"
                if [ "$PHYSICAL_ROUTE_SOURCE" = "lk-sw-reboot-marker-volume-up" ] &&
                   [ -w /sys/class/timed_output/vibrator/enable ]; then
                    echo 65 > /sys/class/timed_output/vibrator/enable
                    echo "event=stock-ready-haptic-after-foreground-quiescence" >> "$OUT/09-route-outcome-timeline.txt"
                fi
            fi
'''
    text = replace_once(
        text, stock_marker, stock_marker_with_haptic,
        "Stock ready haptic",
    )
    return text.encode("ascii")


def patch_guard_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v3-stock-runtime-isolated"',
        'BUILD="y2-beta2-bluetooth-stock-v7-clean-presentation-handoff"',
        "guard identity",
    )
    old_cases = r'''            stock|settings)
                if [ "$(getprop "$ANDROID_EXIT_PROPERTY" 2>/dev/null)" = "1" ]; then
                    RELEASE_REASON="android-framework-ready-$WATCH_ROUTE"
                fi
                ;;
'''
    new_cases = r'''            stock)
                # Android boot-complete precedes the explicit Volume-Up Stock
                # handoff by several seconds. Keep the native animation until
                # Stock Main is foreground and Rockbox runtime isolation is done.
                if [ -f "$STOCK_QUIESCED" ]; then
                    RELEASE_REASON="stock-main-foreground-quiesced"
                fi
                ;;
            settings)
                if [ "$(getprop "$ANDROID_EXIT_PROPERTY" 2>/dev/null)" = "1" ]; then
                    RELEASE_REASON="android-framework-ready-$WATCH_ROUTE"
                fi
                ;;
'''
    text = replace_once(text, old_cases, new_cases, "Stock presentation release")
    old_exit = r'''    if [ "$ROUTE" = "stock" ] && [ -f "$STOCK_QUIESCED" ]; then
        log_event "guard=exit reason=stock-runtime-isolated marker=$STOCK_QUIESCED cycles=$CYCLE"
        exit 0
    fi
'''
    new_exit = r'''    if [ "$ROUTE" = "stock" ] && [ -f "$STOCK_QUIESCED" ]; then
        setprop "$NATIVE_RELEASE_PROPERTY" 1
        if [ "$(getprop "$NATIVE_RELEASE_PROPERTY" 2>/dev/null)" = "1" ]; then
            log_event "bootanimation=released route=stock reason=stock-main-foreground-quiesced marker=$STOCK_QUIESCED cycles=$CYCLE"
        else
            log_event "bootanimation=release-failed route=stock reason=stock-main-foreground-quiesced property=$NATIVE_RELEASE_PROPERTY"
        fi
        log_event "guard=exit reason=stock-runtime-isolated marker=$STOCK_QUIESCED cycles=$CYCLE"
        exit 0
    fi
'''
    text = replace_once(text, old_exit, new_exit, "synchronous Stock release")
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Stock Bluetooth V7 image path: {IMAGE_WORK}")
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
        raise RuntimeError("Stock Bluetooth V6 package is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Stock Bluetooth V6 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    changed = [name for name in FIRMWARE_FILES if members[name] != base_firmware[name]]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected Stock Bluetooth V7 delta: {changed}")

    manifest = {
        "package": "beta2-07-bluetooth-stock-v7-test",
        "release_gate": "Beta v1.2.0 item 7 Stock and Rockbox presentation closure",
        "branch": "beta2/07-bluetooth-stock-ui",
        "iteration": "v7",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256},
        "evidence": {
            "rockbox_failure": "paired JBL reconnect restarted com.innioasis.y2 and StateBarService before final reveal",
            "stock_failure": "native animation released about nine seconds before Stock Main foreground",
        },
        "changes": [
            "force-stop the hidden Stock process after Rockbox owns foreground and before its first complete frame",
            "fail closed if that Rockbox cold-handoff cleanup does not quiesce the Stock process",
            "keep native animation over Volume-Up Stock until Stock Main is foreground and Rockbox isolation completes",
            "retain V6 explicit Stock Main handoff and both accepted Bluetooth implementations",
        ],
        "preserved": [
            "V6 LK Volume-Up SW_REBOOT route marker",
            "signed Stock launcher, Android Bluetooth stack and Rockbox Bluetooth payload",
            "system, userdata, cache, preloader, logo, kernels and partition layout",
        ],
        "changed_from_stock_v6": changed,
        "boot_image_patches": image_reports,
        "image_sha256": {name: sha256_bytes(members[name]) for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    members["BETA2-07-BLUETOOTH-STOCK-V7-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 07 - STOCK BLUETOOTH V7\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Route-specific presentation stays covered until the selected UI is ready.\n"
    ).encode("utf-8")
    members["beta2-07-bluetooth-stock-v7-test.json"] = (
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
        "sha256": sha256(OUT), "changed_from_stock_v6": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
