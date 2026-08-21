#!/usr/bin/env python3
"""Build Stock Bluetooth V3 with a quiescent, isolated Stock runtime."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-stock-v2-test.zip"
BASE_SHA256 = "83C9AFF38D545A84948A549BE5E1040CDBD07726E96E60CD570648F833C174F1"
IMAGE_WORK = WORK / "beta2-07-bluetooth-stock-v3-images"
OUT = WORK / "beta2-07-bluetooth-stock-v3-test.zip"
OUT_SHA = WORK / "beta2-07-bluetooth-stock-v3-test.zip.sha256.txt"
REPORT = WORK / "beta2-07-bluetooth-stock-v3-build.json"
ZIP_TIMESTAMP = (2026, 8, 20, 17, 0, 0)
CPIO_MTIME = 1787238000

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


v2 = load(
    "bluetooth_stock_v3_v2_tools",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v2.py",
)
PATCHER = v2.PATCHER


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
        raise RuntimeError(f"Stock Bluetooth V3 {label} anchor drifted")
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
            raise RuntimeError("Stock Bluetooth V3 package failed CRC")


def patch_route_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v2-diagnostics-quiesced"',
        'BUILD="y2-beta2-bluetooth-stock-v3-stock-runtime-isolated"',
        "route identity",
    )
    text = replace_once(
        text,
        'ROUTER_HOME_ACTIVITY="org.rockbox/.Y2FirmwareHomeActivity"\n',
        'ROUTER_HOME_ACTIVITY="org.rockbox/.Y2FirmwareHomeActivity"\n'
        'ROCKBOX_ROUTE_RECEIVER="org.rockbox/org.rockbox.Y2FirmwareRouteReceiver"\n'
        'ROCKBOX_STORAGE_RECEIVER="org.rockbox/org.rockbox.Y2StorageReceiver"\n'
        'ROCKBOX_MEDIA_RECEIVER=\'org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver\'\n',
        "Rockbox Stock-isolation component definitions",
    )
    text = replace_once(
        text,
        '            pm enable "$ROUTER_HOME_ACTIVITY" 2>&1\n',
        '            pm enable "$ROUTER_HOME_ACTIVITY" 2>&1\n'
        '            pm enable "$ROCKBOX_ROUTE_RECEIVER" 2>&1\n'
        '            pm enable "$ROCKBOX_STORAGE_RECEIVER" 2>&1\n'
        '            pm enable "$ROCKBOX_MEDIA_RECEIVER" 2>&1\n',
        "per-boot Rockbox component restore",
    )
    old_foreground = (
        '            echo "event=runtime-diagnostics-quiesced route=$ROUTE '
        'target=$TARGET_COMPONENT" >> "$OUT/09-route-outcome-timeline.txt"\n'
        '            finish_capture foreground-ready runtime-diagnostics-quiesced\n'
    )
    new_foreground = r'''            if [ "$ROUTE" = "stock" ]; then
                echo "event=stock-runtime-isolation-begin" >> "$OUT/09-route-outcome-timeline.txt"
                pm disable "$ROCKBOX_ROUTE_RECEIVER" >> "$OUT/09-route-outcome-timeline.txt" 2>&1
                pm disable "$ROCKBOX_STORAGE_RECEIVER" >> "$OUT/09-route-outcome-timeline.txt" 2>&1
                pm disable "$ROCKBOX_MEDIA_RECEIVER" >> "$OUT/09-route-outcome-timeline.txt" 2>&1
                am force-stop org.rockbox >> "$OUT/09-route-outcome-timeline.txt" 2>&1
                STOCK_QUIESCED="$DATA_ROOT/stock-quiesced-$BOOT_ID.txt"
                {
                    echo "build=$BUILD"
                    echo "route=$ROUTE"
                    echo "boot_id=$BOOT_ID"
                    echo "stock_runtime=official-components-only"
                    echo "rockbox_route_receiver=disabled"
                    echo "rockbox_storage_receiver=disabled"
                    echo "rockbox_media_receiver=disabled"
                    echo "rockbox_processes=force-stopped"
                    echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
                } > "$STOCK_QUIESCED"
                chmod 0644 "$STOCK_QUIESCED"
                echo "event=stock-runtime-isolation-complete marker=$STOCK_QUIESCED" >> "$OUT/09-route-outcome-timeline.txt"
            fi
            echo "event=runtime-diagnostics-quiesced route=$ROUTE target=$TARGET_COMPONENT" >> "$OUT/09-route-outcome-timeline.txt"
            finish_capture foreground-ready runtime-diagnostics-quiesced
'''
    text = replace_once(
        text, old_foreground, new_foreground, "foreground Stock isolation",
    )
    return text.encode("ascii")


def patch_guard_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-boot-v6-presentation-fail-open"',
        'BUILD="y2-beta2-bluetooth-stock-v3-stock-runtime-isolated"',
        "guard identity",
    )
    text = replace_once(
        text,
        'LOG="$DATA_ROOT/guard-$BOOT_ID.txt"\nROUTE=""\n',
        'LOG="$DATA_ROOT/guard-$BOOT_ID.txt"\n'
        'STOCK_QUIESCED="$DATA_ROOT/stock-quiesced-$BOOT_ID.txt"\n'
        'ROUTE=""\n',
        "guard Stock marker",
    )
    text = replace_once(
        text,
        '    start_native_presentation_release_watcher\n'
        '    if [ "$ROUTE" = "settings" ] || [ "$ROUTE" = "rockbox" ]; then\n',
        '    start_native_presentation_release_watcher\n'
        '    if [ "$ROUTE" = "stock" ] && [ -f "$STOCK_QUIESCED" ]; then\n'
        '        log_event "guard=exit reason=stock-runtime-isolated marker=$STOCK_QUIESCED cycles=$CYCLE"\n'
        '        exit 0\n'
        '    fi\n'
        '    if [ "$ROUTE" = "settings" ] || [ "$ROUTE" = "rockbox" ]; then\n',
        "guard Stock exit",
    )
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Stock Bluetooth V3 image path: {IMAGE_WORK}")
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
            ROUTE_SCRIPT: patch_route_script(source[ROUTE_SCRIPT]),
            GUARD_SCRIPT: patch_guard_script(source[GUARD_SCRIPT]),
        }
        reports[name] = PATCHER.patch_image(name, payloads)
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Stock Bluetooth V2 package is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Stock Bluetooth V2 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    changed = [
        name for name in FIRMWARE_FILES if members[name] != base_firmware[name]
    ]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected Stock Bluetooth V3 delta: {changed}")

    manifest = {
        "package": "beta2-07-bluetooth-stock-v3-test",
        "release_gate": "Beta v1.2.0 item 7 reopened Stock-UI compatibility",
        "branch": "beta2/07-bluetooth-stock-ui",
        "iteration": "v3",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "Stock V2 failed native JBL discovery"},
        "evidence": {
            "userdata": "byte-identical between integrated and untouched Stock",
            "bluetooth_payload": "byte-identical between integrated and untouched Stock",
            "remaining_delta": "Rockbox route/storage/media runtime remains active on Stock",
        },
        "changes": [
            "restore Rockbox route/storage/media receivers at the start of every boot",
            "after Stock Main is foreground, disable those three Rockbox receivers",
            "force-stop all Rockbox package processes on the Stock route",
            "exit the persistent route guard after Stock isolation completes",
            "retain the root USB first-connect broker and all non-Stock behavior",
        ],
        "preserved": [
            "accepted Bluetooth V2 system image and both Bluetooth implementations",
            "Stock V2 bounded route and early diagnostics",
            "userdata, kernels, preloader, LK, logo, cache and partition layout",
            "Rockbox, Boot Settings and physical route behavior outside Stock runtime",
        ],
        "changed_from_stock_v2": changed,
        "boot_image_patches": image_reports,
        "image_sha256": {
            name: sha256_bytes(members[name]) for name in FIRMWARE_FILES
        },
        "device_action": "none",
    }
    members["BETA2-07-BLUETOOTH-STOCK-V3-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 07 - STOCK BLUETOOTH V3\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Rockbox is fully quiesced after the native Stock UI reaches foreground.\n"
    ).encode("utf-8")
    members["beta2-07-bluetooth-stock-v3-test.json"] = (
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
        "sha256": sha256(OUT), "changed_from_stock_v2": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
