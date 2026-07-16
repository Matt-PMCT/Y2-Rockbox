#!/usr/bin/env python3
"""Build V38 with Android-4.4-compatible Rockbox and Settings init service names."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import shutil
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V37 = ROOT / "12_build_outputs" / "y2-v37-recovery-container-fix"
OUT = ROOT / "12_build_outputs" / "y2-v38-init-service-name-fix"
ZIP = ROOT / "12_build_outputs" / "y2-v38-init-service-name-fix.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v38-init-service-name-fix.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-15T14:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 15, 14, 0, 0)
PARTITION_SIZE = 16 * 1024 * 1024

OLD_ROCKBOX_SERVICE = "y2v36rockboxroute"
NEW_ROCKBOX_SERVICE = "y2v38rbroute"
OLD_SETTINGS_SERVICE = "y2v36settingsroute"
NEW_SETTINGS_SERVICE = "y2v38setroute"
ANDROID_44_SERVICE_NAME_MAX = 16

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


def parse_mtk_ramdisk_any(ramdisk: bytes) -> tuple[bytes, bytes, bytes, str]:
    if len(ramdisk) < 512 or ramdisk[:4] != b"\x88\x16\x88\x58":
        raise RuntimeError("Ramdisk is missing the 512-byte MTK header")
    payload_size = struct.unpack_from("<I", ramdisk, 4)[0]
    payload = ramdisk[512 : 512 + payload_size]
    if len(payload) != payload_size or payload[:2] != b"\x1f\x8b":
        raise RuntimeError("MTK gzip payload is missing or truncated")
    cpio = gzip.decompress(payload)
    label = ramdisk[8:40].split(b"\0", 1)[0].decode("ascii")
    return ramdisk[:512], payload, cpio, label


def copy_v37_inputs() -> None:
    missing = [name for name in FILES if not (V37 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V37 inputs: " + ", ".join(missing))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(V37 / name, OUT / name)


def patch_init_service_name(
    image_name: str,
    entry_name: str,
    old_service: str,
    new_service: str,
    expected_label: str,
) -> dict:
    if len(new_service) > ANDROID_44_SERVICE_NAME_MAX:
        raise RuntimeError(f"Replacement service name remains too long: {new_service}")

    path = OUT / image_name
    before_image = path.read_bytes()
    parts = boot_tools.parse_boot_image(before_image)
    mtk_header, before_payload, cpio, label = parse_mtk_ramdisk_any(parts["ramdisk"])
    if label != expected_label:
        raise RuntimeError(
            f"{image_name} expected MTK label {expected_label}, found {label}"
        )

    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError(f"{image_name} cpio does not round-trip exactly")
    target = next(entry for entry in entries if entry["name"] == entry_name)
    old_bytes = old_service.encode("ascii")
    new_bytes = new_service.encode("ascii")
    occurrence_count = target["data"].count(old_bytes)
    if occurrence_count != 2:
        raise RuntimeError(
            f"Expected two {old_service} references in {entry_name}, found {occurrence_count}"
        )
    target["data"] = target["data"].replace(old_bytes, new_bytes)

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after_image = boot_tools.build_boot_image(parts, patched_ramdisk)
    path.write_bytes(after_image)

    final_parts = boot_tools.parse_boot_image(after_image)
    _, final_payload, final_cpio, final_label = parse_mtk_ramdisk_any(
        final_parts["ramdisk"]
    )
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    final_target = final_entries[entry_name]["data"]
    if old_bytes in final_target or final_target.count(new_bytes) != 2:
        raise RuntimeError(f"{image_name} service-name replacement did not verify")
    if final_label != expected_label or final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{image_name} container or kernel changed unexpectedly")
    if len(after_image) > PARTITION_SIZE:
        raise RuntimeError(f"{image_name} exceeds its 16 MiB partition")

    return {
        "image": image_name,
        "entry": entry_name,
        "mtk_label": final_label,
        "old_service": old_service,
        "old_length": len(old_service),
        "new_service": new_service,
        "new_length": len(new_service),
        "service_name_limit": ANDROID_44_SERVICE_NAME_MAX,
        "reference_count": occurrence_count,
        "kernel_unchanged": final_parts["kernel"] == parts["kernel"],
        "outer_name_unchanged": final_parts["name"] == parts["name"],
        "before_payload_sha256": sha256_bytes(before_payload),
        "after_payload_sha256": sha256_bytes(final_payload),
        "before_cpio_sha256": sha256_bytes(cpio),
        "after_cpio_sha256": sha256_bytes(final_cpio),
        "before_image_sha256": sha256_bytes(before_image),
        "after_image_sha256": sha256_bytes(after_image),
        "before_size": len(before_image),
        "after_size": len(after_image),
    }


def write_reports(boot_fix: dict, recovery_fix: dict) -> dict:
    files = {}
    for name in FILES:
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": sha256(OUT / name),
            "v37_sha256": sha256(V37 / name),
            "changed_from_v37": (OUT / name).read_bytes() != (V37 / name).read_bytes(),
        }

    manifest = {
        "build": "y2-v38-init-service-name-fix",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v37-recovery-container-fix",
        "physical_trigger": {
            "input": "Volume Down held before Power",
            "video_result": "single fast boot to stock UI with no reset cycle",
            "live_ramdisk": "recovery image with y2v36rockboxroute in /init.rc",
            "init_service_state": "service absent and manual ctl.start ignored",
        },
        "root_cause": (
            "Android 4.4 init accepts service names up to 16 characters. "
            "V37 used 17 characters for Rockbox and 18 for Settings."
        ),
        "fixes": {
            "settings": boot_fix,
            "rockbox": recovery_fix,
        },
        "files": files,
        "flash_scope_from_v37": "boot.img and recovery.img differ; full ZIP supported",
        "unchanged_authority": (
            "LK still owns the held-button selection; V38 only makes the already-selected "
            "init services valid on Android 4.4"
        ),
    }
    (OUT / "y2-v38-init-service-name-fix.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v37"]]
    lines = [
        "# Y2 V38 Init Service Name Fix",
        "",
        "V37 physically proved that held Volume Down selected and booted the corrected",
        "recovery ramdisk. Rockbox did not become visible because Android 4.4 init rejected",
        "the 17-character Rockbox service name. The 18-character Settings service had the",
        "same latent problem. The working stock route name is 15 characters.",
        "",
        "## Changed from V37",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        f"- Rockbox service: `{OLD_ROCKBOX_SERVICE}` -> `{NEW_ROCKBOX_SERVICE}`",
        f"- Settings service: `{OLD_SETTINGS_SERVICE}` -> `{NEW_SETTINGS_SERVICE}`",
        "- LK, system image, APK, route script, kernels, recovery container label, and all",
        "  other firmware files are unchanged.",
        "",
        "## Flash",
        "",
        "Use the complete V38 ZIP with the same updater workflow used for V36 and V37.",
        "Never use `Format All` if the updater presents such an option.",
        "",
    ]
    (OUT / "y2-v38-init-service-name-fix.md").write_text(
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
    copy_v37_inputs()
    boot_fix = patch_init_service_name(
        "boot.img",
        "factory_init.rc",
        OLD_SETTINGS_SERVICE,
        NEW_SETTINGS_SERVICE,
        "ROOTFS",
    )
    recovery_fix = patch_init_service_name(
        "recovery.img",
        "init.rc",
        OLD_ROCKBOX_SERVICE,
        NEW_ROCKBOX_SERVICE,
        "RECOVERY",
    )
    manifest = write_reports(boot_fix, recovery_fix)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(json.dumps({
        "output_dir": str(OUT.relative_to(ROOT)),
        "zip": str(ZIP.relative_to(ROOT)),
        "zip_sha256": zip_hash,
        "changed_from_v37": [
            name for name, item in manifest["files"].items() if item["changed_from_v37"]
        ],
        "rockbox_service": NEW_ROCKBOX_SERVICE,
        "settings_service": NEW_SETTINGS_SERVICE,
    }, indent=2))


if __name__ == "__main__":
    main()
