#!/usr/bin/env python3
"""Build Stock Bluetooth V4 with Volume-Up routed through normal Android boot."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-stock-v3-test.zip"
BASE_SHA256 = "D073603CD4730291BAB33B2F25A921F827DB7EF81BC546409A56D4F6CF989D18"
IMAGE_WORK = WORK / "beta2-07-bluetooth-stock-v4-images"
OUT = WORK / "beta2-07-bluetooth-stock-v4-test.zip"
OUT_SHA = WORK / "beta2-07-bluetooth-stock-v4-test.zip.sha256.txt"
REPORT = WORK / "beta2-07-bluetooth-stock-v4-build.json"
ZIP_TIMESTAMP = (2026, 8, 21, 10, 0, 0)
CPIO_MTIME = 1787299200

FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)
ROUTE_SCRIPT = "sbin/y2v36route.sh"

# V3/V36 writes FACTORY_BOOT=4 for Volume Up. V4 uses ALARM_BOOT=7 instead:
# MediaTek LK loads boot.img for ALARM_BOOT and does not emit the META/FACTORY
# ATAG that selects sbin/multi_init. The normal init route then recognizes the
# kernel's ALARM BOOT marker as the physical Volume-Up route.
LK_PATCH_OFFSET = 0x1670
LK_PATCH_END = 0x16A2
LK_V3_PREIMAGE_HEX = (
    "044641f20403c1f20103188810f0030003280bd0d0f103025200002808bf6322"
    "4cf21443c8f2e3131a6038bd15f06cf938bd"
)
LK_V4_PATCH_HEX = (
    "41f20403c1f20103188810f0030003280cd00722022808bf0222002808bf6322"
    "174be3581a6038bd00bf00bf15f06cf938bd"
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v3 = load(
    "bluetooth_stock_v4_v3_tools",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v3.py",
)
PATCHER = v3.PATCHER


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
        raise RuntimeError(f"Stock Bluetooth V4 {label} anchor drifted")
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
            raise RuntimeError("Stock Bluetooth V4 package failed CRC")


def patch_route_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v3-stock-runtime-isolated"',
        'BUILD="y2-beta2-bluetooth-stock-v4-normal-stock-boot"',
        "route identity",
    )
    text = replace_once(
        text,
        'PHYSICAL_ROUTE="$ROUTE"\nROUTE_MAP_FILE="/data/system/y2_boot_routes.conf"\n',
        r'''PHYSICAL_ROUTE="$ROUTE"
PHYSICAL_ROUTE_SOURCE="init-argument"
KERNEL_BOOT_MODE_TEXT=$(cat /proc/boot_mode 2>/dev/null)
# Volume Up is encoded by LK as ALARM_BOOT=7 so it still loads boot.img and
# avoids the FACTORY/META ATAG. Reconstruct the established physical Settings
# route here before applying the saved no-button/Volume-Up mapping.
if [ "$ROUTE" = "stock" ]; then
    case "$KERNEL_BOOT_MODE_TEXT" in
        *"ALARM BOOT"*)
            PHYSICAL_ROUTE="settings"
            PHYSICAL_ROUTE_SOURCE="lk-alarm-marker-volume-up"
            ;;
    esac
fi
ROUTE_MAP_FILE="/data/system/y2_boot_routes.conf"
''',
        "normal-boot Volume-Up reconstruction",
    )
    text = replace_once(
        text,
        '    echo "physical_route=$PHYSICAL_ROUTE"\n'
        '    echo "route=$ROUTE"\n'
        '    echo "boot_id=$BOOT_ID"\n',
        '    echo "physical_route=$PHYSICAL_ROUTE"\n'
        '    echo "physical_route_source=$PHYSICAL_ROUTE_SOURCE"\n'
        '    echo "kernel_boot_mode_text=$KERNEL_BOOT_MODE_TEXT"\n'
        '    echo "route=$ROUTE"\n'
        '    echo "boot_id=$BOOT_ID"\n',
        "effective-route evidence",
    )
    return text.encode("ascii")


def patch_lk(data: bytes) -> tuple[bytes, dict[str, object]]:
    expected = bytes.fromhex(LK_V3_PREIMAGE_HEX)
    replacement = bytes.fromhex(LK_V4_PATCH_HEX)
    if len(expected) != LK_PATCH_END - LK_PATCH_OFFSET:
        raise RuntimeError("Stock Bluetooth V4 LK preimage length is invalid")
    if len(replacement) != len(expected):
        raise RuntimeError("Stock Bluetooth V4 LK patch length is invalid")
    actual = data[LK_PATCH_OFFSET:LK_PATCH_END]
    if actual != expected:
        raise RuntimeError(
            "Stock Bluetooth V4 LK preimage drifted: "
            f"expected {expected.hex()}, got {actual.hex()}"
        )
    patched = bytearray(data)
    patched[LK_PATCH_OFFSET:LK_PATCH_END] = replacement
    changed_offsets = [
        index for index, (old, new) in enumerate(zip(data, patched)) if old != new
    ]
    if not changed_offsets or min(changed_offsets) < LK_PATCH_OFFSET or max(changed_offsets) >= LK_PATCH_END:
        raise RuntimeError("Stock Bluetooth V4 LK delta escaped its bounded patch")
    return bytes(patched), {
        "offset": f"0x{LK_PATCH_OFFSET:x}",
        "end": f"0x{LK_PATCH_END:x}",
        "window_bytes": len(replacement),
        "changed_byte_count": len(changed_offsets),
        "changed_offset_min": f"0x{min(changed_offsets):x}",
        "changed_offset_max": f"0x{max(changed_offsets):x}",
        "v3_preimage_hex": expected.hex(),
        "v4_patch_hex": replacement.hex(),
        "volume_down": "RECOVERY_BOOT=2",
        "volume_up": "ALARM_BOOT=7 loading normal boot.img without META/FACTORY ATAG",
        "both_volume_keys": "FASTBOOT=99",
        "no_button": "unchanged stock LK normal path",
    }


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Stock Bluetooth V4 image path: {IMAGE_WORK}")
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
            name, {ROUTE_SCRIPT: patch_route_script(source[ROUTE_SCRIPT])}
        )
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Stock Bluetooth V3 package is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Stock Bluetooth V3 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    members["lk.bin"], lk_report = patch_lk(members["lk.bin"])
    changed = [
        name for name in FIRMWARE_FILES if members[name] != base_firmware[name]
    ]
    if changed != ["boot.img", "lk.bin", "recovery.img"]:
        raise RuntimeError(f"unexpected Stock Bluetooth V4 delta: {changed}")

    manifest = {
        "package": "beta2-07-bluetooth-stock-v4-test",
        "release_gate": "Beta v1.2.0 item 7 Stock-UI compatibility",
        "branch": "beta2/07-bluetooth-stock-ui",
        "iteration": "v4",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {
            "package": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": "V3 Stock discovery failed only on Volume-Up factory boot",
        },
        "physical_evidence": {
            "volume_up_factory_route": "native Stock did not discover JBL",
            "normal_boot_stock_route": "native Stock discovered, paired and played JBL",
            "normal_boot_controls": "play/pause, next, disconnect pause and reconnect passed",
            "conclusion": "factory boot mode is causal; Stock app, radio and payload pass",
        },
        "changes": [
            "encode held Volume Up as MediaTek ALARM_BOOT=7 instead of FACTORY_BOOT=4",
            "load normal boot.img and omit the FACTORY/META ATAG on held Volume Up",
            "recognize ALARM BOOT in the root route script as the physical Volume-Up route",
            "preserve saved no-button and Volume-Up effective-route mappings",
            "retain V3 Stock runtime isolation and accepted Bluetooth payloads",
        ],
        "preserved": [
            "no-button, Volume-Down and both-volume LK outcomes",
            "signed Stock launcher and complete Android Bluetooth stack",
            "accepted Rockbox Bluetooth implementation and system image",
            "userdata, kernels, preloader, logo, cache and partition layout",
        ],
        "changed_from_stock_v3": changed,
        "boot_image_patches": image_reports,
        "lk_patch": lk_report,
        "image_sha256": {
            name: sha256_bytes(members[name]) for name in FIRMWARE_FILES
        },
        "device_action": "none",
    }
    members["BETA2-07-BLUETOOTH-STOCK-V4-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 07 - STOCK BLUETOOTH V4\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Volume Up now identifies Stock while retaining normal Android boot semantics.\n"
    ).encode("utf-8")
    members["beta2-07-bluetooth-stock-v4-test.json"] = (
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
        "sha256": sha256(OUT), "changed_from_stock_v3": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
