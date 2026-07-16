#!/usr/bin/env python3
"""Build the Y2 V37 recovery-container correction from the tested V36 package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V36 = ROOT / "12_build_outputs" / "y2-v36-firmware-routes"
OUT = ROOT / "12_build_outputs" / "y2-v37-recovery-container-fix"
ZIP = ROOT / "12_build_outputs" / "y2-v37-recovery-container-fix.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v37-recovery-container-fix.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-15T13:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 15, 13, 30, 0)
RECOVERY_PARTITION_SIZE = 16 * 1024 * 1024

BOOT_TOOLS_PATH = ROOT / "00_tools" / "build_y2_v29_firmware_debug_root.py"
spec = importlib.util.spec_from_file_location("v29_boot_tools", BOOT_TOOLS_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot import {BOOT_TOOLS_PATH}")
boot_tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boot_tools)

FILES = [
    "MT6582_Android_scatter.txt",
    "preloader_eastaeon82_wet_kk.bin",
    "MBR",
    "EBR1",
    "EBR2",
    "lk.bin",
    "boot.img",
    "recovery.img",
    "secro.img",
    "logo.bin",
    "system.img",
    "cache.img",
    "userdata.img",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def align(value: int, alignment: int) -> int:
    return (value + alignment - 1) // alignment * alignment


def ramdisk_offset(parts: dict) -> int:
    return parts["page_size"] + align(parts["kernel_size"], parts["page_size"])


def mtk_header_and_payload(ramdisk: bytes) -> tuple[bytes, bytes, str]:
    if len(ramdisk) < 512 or ramdisk[:4] != b"\x88\x16\x88\x58":
        raise RuntimeError("Ramdisk is missing the 512-byte MTK header")
    payload_size = struct.unpack_from("<I", ramdisk, 4)[0]
    payload = ramdisk[512 : 512 + payload_size]
    if len(payload) != payload_size:
        raise RuntimeError("MTK ramdisk payload is truncated")
    label = ramdisk[8:40].split(b"\0", 1)[0].decode("ascii")
    return ramdisk[:512], payload, label


def copy_v36_inputs() -> None:
    missing = [name for name in FILES if not (V36 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V36 inputs: " + ", ".join(missing))
    if not (STOCK / "recovery.img").is_file():
        raise FileNotFoundError(f"Missing stock recovery image: {STOCK / 'recovery.img'}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(V36 / name, OUT / name)


def patch_recovery_container() -> dict:
    destination = OUT / "recovery.img"
    v36_data = destination.read_bytes()
    v36_parts = boot_tools.parse_boot_image(v36_data)
    stock_parts = boot_tools.parse_boot_image((STOCK / "recovery.img").read_bytes())

    rebuilt_v36 = boot_tools.build_boot_image(v36_parts, v36_parts["ramdisk"])
    if rebuilt_v36 != v36_data:
        raise RuntimeError("Boot image helper cannot reproduce the V36 recovery image exactly")

    v36_header, v36_payload, v36_label = mtk_header_and_payload(v36_parts["ramdisk"])
    stock_header, _, stock_label = mtk_header_and_payload(stock_parts["ramdisk"])
    if v36_label != "ROOTFS":
        raise RuntimeError(f"Expected V36 recovery MTK label ROOTFS, found {v36_label!r}")
    if stock_label != "RECOVERY":
        raise RuntimeError(f"Expected stock recovery MTK label RECOVERY, found {stock_label!r}")
    if v36_parts["kernel"] != stock_parts["kernel"]:
        raise RuntimeError("V36 and stock recovery kernels differ unexpectedly")

    normalized_v36_header = bytearray(v36_header)
    normalized_stock_header = bytearray(stock_header)
    normalized_v36_header[4:8] = b"\0" * 4
    normalized_stock_header[4:8] = b"\0" * 4
    normalized_v36_header[8:40] = b"\0" * 32
    normalized_stock_header[8:40] = b"\0" * 32
    if normalized_v36_header != normalized_stock_header:
        raise RuntimeError("V36 and stock MTK headers differ beyond size and image label")

    patched_header = bytearray(v36_header)
    patched_header[8:40] = stock_header[8:40]
    patched_ramdisk = bytes(patched_header) + v36_payload

    patched_parts = dict(v36_parts)
    patched_parts["name"] = stock_parts["name"]
    patched_data = boot_tools.build_boot_image(patched_parts, patched_ramdisk)
    destination.write_bytes(patched_data)

    final_parts = boot_tools.parse_boot_image(patched_data)
    final_header, final_payload, final_label = mtk_header_and_payload(final_parts["ramdisk"])
    if final_label != "RECOVERY" or final_payload != v36_payload:
        raise RuntimeError("V37 recovery container verification failed")
    if final_parts["name"] != stock_parts["name"]:
        raise RuntimeError("V37 outer recovery image name does not match stock")
    if len(patched_data) > RECOVERY_PARTITION_SIZE:
        raise RuntimeError("V37 recovery image exceeds its 16 MiB partition")

    offset = ramdisk_offset(v36_parts)
    allowed_offsets = set(range(48, 64))
    allowed_offsets.update(range(576, 608))
    allowed_offsets.update(range(offset + 8, offset + 40))
    diff_offsets = [
        index
        for index, (before, after) in enumerate(zip(v36_data, patched_data))
        if before != after
    ]
    if len(v36_data) != len(patched_data):
        raise RuntimeError("V37 recovery size changed unexpectedly")
    unexpected = [index for index in diff_offsets if index not in allowed_offsets]
    if unexpected:
        raise RuntimeError(f"Unexpected V37 recovery differences: {unexpected[:16]}")

    return {
        "base": str((V36 / "recovery.img").relative_to(ROOT)),
        "file": "recovery.img",
        "size": len(patched_data),
        "partition_size": RECOVERY_PARTITION_SIZE,
        "v36_sha256": sha256_bytes(v36_data),
        "v37_sha256": sha256_bytes(patched_data),
        "v36_outer_name": v36_parts["name"].rstrip(b"\0").decode("ascii"),
        "v37_outer_name": final_parts["name"].rstrip(b"\0").decode("ascii"),
        "stock_outer_name": stock_parts["name"].rstrip(b"\0").decode("ascii"),
        "v36_mtk_label": v36_label,
        "v37_mtk_label": final_label,
        "stock_mtk_label": stock_label,
        "payload_unchanged_from_v36": final_payload == v36_payload,
        "kernel_unchanged_from_v36": final_parts["kernel"] == v36_parts["kernel"],
        "diff_count": len(diff_offsets),
        "diff_offsets": [f"0x{index:x}" for index in diff_offsets],
        "allowed_diff_regions": [
            "outer Android name field 0x30..0x3f",
            "recomputed Android image ID 0x240..0x25f",
            f"inner MTK name field 0x{offset + 8:x}..0x{offset + 39:x}",
        ],
    }


def write_reports(recovery: dict) -> dict:
    files = {}
    for name in FILES:
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": sha256(OUT / name),
            "v36_sha256": sha256(V36 / name),
            "changed_from_v36": (OUT / name).read_bytes() != (V36 / name).read_bytes(),
        }

    manifest = {
        "build": "y2-v37-recovery-container-fix",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v36-firmware-routes",
        "physical_trigger": {
            "input": "Volume Down held before Power",
            "observed_twice": "Innioasis logo, black reset, logo, splash, stock UI",
            "transient_adb": "never appeared before the fallback normal boot",
            "final_route": "stock",
        },
        "root_cause": (
            "V36 put a ROOTFS-labelled MTK ramdisk and boot-image outer name into "
            "the recovery slot; stock recovery uses a RECOVERY label and blank outer name"
        ),
        "fix": recovery,
        "files": files,
        "flash_scope_from_v36": "RECOVERY only, SP Flash Tool Download Only",
        "diagnostic_compatibility": (
            "The Android payload remains V36, so successful markers and folders retain "
            "the Y2_V36_DEBUG and y2_v36_* names"
        ),
    }
    (OUT / "y2-v37-recovery-container-fix.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v36"]]
    lines = [
        "# Y2 V37 Recovery Container Fix",
        "",
        "V36 physically passed the no-key stock route but the held Volume Down route reset",
        "before ADB or Rockbox started, then fell back to a normal stock boot.",
        "",
        "Offline comparison found that V36 copied the normal boot container metadata into",
        "`recovery.img`: its inner MTK label was `ROOTFS`, while the proven stock recovery",
        "image uses `RECOVERY`. V37 restores the stock recovery container identity while",
        "leaving the V36 Android-hosted Rockbox ramdisk payload and kernel unchanged.",
        "",
        "## Changed from V36",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        f"- Recovery SHA-256: `{recovery['v37_sha256']}`",
        "- MTK ramdisk label: `ROOTFS` -> `RECOVERY`",
        "- Outer Android image name: V36 boot build name -> stock recovery blank name",
        "- Compressed ramdisk payload: byte-identical to V36",
        "- Kernel: byte-identical to V36 and stock",
        "",
        "## Flash from V36",
        "",
        "Use SP Flash Tool in `Download Only` mode and select only:",
        "",
        "- `RECOVERY` -> `recovery.img`",
        "",
        "Do not select preloader, partition tables, UBOOT, BOOTIMG, ANDROID, cache, or",
        "userdata. Never use `Format All`.",
        "",
        "The successful Rockbox route will still write V36-named diagnostic markers because",
        "the payload itself is intentionally unchanged.",
        "",
    ]
    (OUT / "y2-v37-recovery-container-fix.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(OUT.iterdir()):
            info = zipfile.ZipInfo(path.name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())


def main() -> None:
    copy_v36_inputs()
    recovery = patch_recovery_container()
    manifest = write_reports(recovery)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(json.dumps({
        "output_dir": str(OUT.relative_to(ROOT)),
        "zip": str(ZIP.relative_to(ROOT)),
        "zip_sha256": zip_hash,
        "changed_from_v36": [
            name for name, item in manifest["files"].items() if item["changed_from_v36"]
        ],
        "recovery_mtk_label": recovery["v37_mtk_label"],
    }, indent=2))


if __name__ == "__main__":
    main()
