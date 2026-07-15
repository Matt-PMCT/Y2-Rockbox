#!/usr/bin/env python3
"""Build a Y2 V33 patched-adbd root ADB test package.

V31 proved normal ADB works after adding the missing `/sbin/adbd` binary to
the Y2 boot ramdisk. V32 proved the Y1 daemon ignores root properties because
its startup path unconditionally drops to uid/gid 2000. V33 skips only that
privilege-drop block while preserving the known-working daemon and USB setup.
"""

from __future__ import annotations

import importlib.util
import hashlib
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
Y1_ADB_BOOT = ROOT / "13_external_tools" / "y1_stock_adb_rom_extract" / "boot.img"
OUT = ROOT / "12_build_outputs" / "y2-v33-adbd-privdrop-bypass"
ZIP = ROOT / "12_build_outputs" / "y2-v33-adbd-privdrop-bypass.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v33-adbd-privdrop-bypass.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-15T00:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 15, 0, 0, 0)

BASE_SCRIPT = ROOT / "00_tools" / "build_y2_v29_firmware_debug_root.py"
spec = importlib.util.spec_from_file_location("v29_boot_tools", BASE_SCRIPT)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot import {BASE_SCRIPT}")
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

DEFAULT_PROP_PATCH = {
    "ro.secure": "0",
    "ro.debuggable": "1",
    "ro.adb.secure": "0",
    "service.adb.root": "1",
    "persist.sys.usb.config": "mass_storage,adb",
}

# ELF virtual address 0x9480 maps to file offset 0x1480. The original Thumb
# instructions begin the unconditional setgroups/setgid/setuid/capset block.
# The replacement is `b.w 0x9502`, assembled as `f000 b83f` (little-endian).
ADBD_PATCH_OFFSET = 0x1480
ADBD_PATCH_VADDR = 0x9480
ADBD_PATCH_TARGET_VADDR = 0x9502
ADBD_ORIGINAL = bytes.fromhex("00 25 08 20")
ADBD_PATCHED = bytes.fromhex("00 f0 3f b8")


def copy_stock_inputs() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(STOCK / name, OUT / name)


def patch_default_prop(entries: list[dict]) -> tuple[str, str]:
    before = None
    after = None
    for entry in entries:
        if entry["name"] != "default.prop":
            continue
        before = entry["data"].decode("utf-8")
        patched_lines = []
        seen = set()
        for line in before.splitlines():
            if "=" not in line or line.lstrip().startswith("#"):
                patched_lines.append(line)
                continue
            key, _value = line.split("=", 1)
            if key in DEFAULT_PROP_PATCH:
                patched_lines.append(f"{key}={DEFAULT_PROP_PATCH[key]}")
                seen.add(key)
            else:
                patched_lines.append(line)
        for key, value in DEFAULT_PROP_PATCH.items():
            if key not in seen:
                patched_lines.append(f"{key}={value}")
        after = "\n".join(patched_lines) + "\n"
        entry["data"] = after.encode("utf-8")
        break
    if before is None or after is None:
        raise RuntimeError("default.prop not found")
    return before, after


def extract_y1_adbd() -> tuple[dict, bytes]:
    parts = boot_tools.parse_boot_image(Y1_ADB_BOOT.read_bytes())
    _mtk_header, cpio = boot_tools.parse_mtk_ramdisk(parts["ramdisk"])
    for entry in boot_tools.parse_cpio_newc(cpio):
        if entry["name"] == "sbin/adbd":
            return entry, entry["data"]
    raise RuntimeError(f"sbin/adbd not found in {Y1_ADB_BOOT}")


def patch_adbd_privilege_drop(adbd_data: bytes) -> tuple[bytes, dict]:
    before = adbd_data[ADBD_PATCH_OFFSET:ADBD_PATCH_OFFSET + len(ADBD_ORIGINAL)]
    if before != ADBD_ORIGINAL:
        raise RuntimeError(
            f"Unexpected adbd bytes at 0x{ADBD_PATCH_OFFSET:x}: "
            f"{before.hex(' ')} != {ADBD_ORIGINAL.hex(' ')}"
        )
    patched = bytearray(adbd_data)
    patched[ADBD_PATCH_OFFSET:ADBD_PATCH_OFFSET + len(ADBD_PATCHED)] = ADBD_PATCHED
    return bytes(patched), {
        "file_offset": hex(ADBD_PATCH_OFFSET),
        "virtual_address": hex(ADBD_PATCH_VADDR),
        "target_virtual_address": hex(ADBD_PATCH_TARGET_VADDR),
        "original_bytes": ADBD_ORIGINAL.hex(" "),
        "patched_bytes": ADBD_PATCHED.hex(" "),
        "instruction": "b.w 0x9502",
        "effect": "skip unconditional setgroups/setgid/setuid/capset privilege drop",
    }


def add_adbd(entries: list[dict], source_entry: dict, adbd_data: bytes) -> dict:
    if any(entry["name"] == "sbin/adbd" for entry in entries):
        raise RuntimeError("Y2 ramdisk unexpectedly already contains sbin/adbd")
    trailer_index = next(i for i, entry in enumerate(entries) if entry["name"] == "TRAILER!!!")
    max_ino = max(entry["ino"] for entry in entries)
    new_entry = {
        "name": "sbin/adbd",
        "ino": max_ino + 1,
        "mode": source_entry["mode"],
        "uid": 0,
        "gid": 0,
        "nlink": 1,
        "mtime": source_entry["mtime"],
        "data": adbd_data,
        "devmajor": source_entry["devmajor"],
        "devminor": source_entry["devminor"],
        "rdevmajor": source_entry["rdevmajor"],
        "rdevminor": source_entry["rdevminor"],
    }
    entries.insert(trailer_index, new_entry)
    return new_entry


def patch_boot() -> dict:
    boot = OUT / "boot.img"
    original = boot.read_bytes()
    parts = boot_tools.parse_boot_image(original)
    mtk_header, cpio = boot_tools.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    before, after = patch_default_prop(entries)
    source_entry, original_adbd_data = extract_y1_adbd()
    adbd_data, adbd_binary_patch = patch_adbd_privilege_drop(original_adbd_data)
    adbd_entry = add_adbd(entries, source_entry, adbd_data)
    patched_cpio = boot_tools.build_cpio_newc(entries)
    new_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    boot.write_bytes(boot_tools.build_boot_image(parts, new_ramdisk))
    return {
        "file": "boot.img",
        "kind": "Android boot image with MTK ROOTFS-wrapped gzip cpio ramdisk",
        "page_size": parts["page_size"],
        "old_ramdisk_size": parts["ramdisk_size"],
        "new_ramdisk_size": len(new_ramdisk),
        "default_prop_before": before,
        "default_prop_after": after,
        "default_prop_patch": DEFAULT_PROP_PATCH,
        "added_adbd": {
            "source": str(Y1_ADB_BOOT.relative_to(ROOT)),
            "name": adbd_entry["name"],
            "mode": oct(adbd_entry["mode"]),
            "uid": adbd_entry["uid"],
            "gid": adbd_entry["gid"],
            "size": len(adbd_data),
            "source_sha256": "f64d7916f3a7683d1d72209979013e8c95825e60e0874e9995b304d21a2c1452",
            "patched_sha256": hashlib.sha256(adbd_data).hexdigest(),
            "binary_patch": adbd_binary_patch,
        },
    }


def write_reports(boot_patch: dict) -> dict:
    files = {}
    for name in FILES:
        out_path = OUT / name
        stock_path = STOCK / name
        out_hash = boot_tools.sha256(out_path)
        stock_hash = boot_tools.sha256(stock_path)
        files[name] = {
            "size": out_path.stat().st_size,
            "sha256": out_hash,
            "stock_sha256": stock_hash,
            "changed_from_stock": out_hash != stock_hash,
            "source": "stock",
        }

    manifest = {
        "build": "y2-v33-adbd-privdrop-bypass",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "flash_scope": "full flasher package shape; boot.img only intentionally differs from stock",
        "files": files,
        "boot_patch": boot_patch,
        "safety": {
            "preloader": "stock",
            "lk": "stock",
            "system": "stock",
            "reason": "V32 proved root properties apply but the Y1 adbd binary unconditionally drops to uid/gid 2000.",
        },
        "expected_test_signal": [
            "Device should power on normally because preloader, LK, and system are stock.",
            "`adb devices -l` should remain device.",
            "`adb shell id` should immediately return uid=0(root).",
            "`adb root` should report that adbd is already running as root.",
        ],
    }
    (OUT / "y2-v33-adbd-privdrop-bypass.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, info in files.items() if info["changed_from_stock"]]
    md = [
        "# Y2 V33 ADBD Privilege-Drop Bypass",
        "",
        "## Scope",
        "",
        "- Flash package: full Y2 flasher package shape.",
        "- Intentional firmware change: `boot.img` ramdisk only.",
        "- Added the known-working Y1 `/sbin/adbd` with one four-byte Thumb branch patch.",
        "- Preloader: stock.",
        "- LK: stock.",
        "- System image: stock.",
        f"- Changed files: `{', '.join(changed) if changed else 'none'}`.",
        "",
        "## Test Question",
        "",
        "Does bypassing the daemon's unconditional uid/gid 2000 drop produce root ADB?",
        "",
        "## default.prop After",
        "",
        "```text",
        boot_patch["default_prop_after"].rstrip(),
        "```",
        "",
        "## Added adbd",
        "",
        "```json",
        json.dumps(boot_patch["added_adbd"], indent=2),
        "```",
        "",
        "## Expected Physical Result",
        "",
    ]
    md.extend(f"- {item}" for item in manifest["expected_test_signal"])
    md.extend(["", "## File Hashes", ""])
    for name, info in files.items():
        md.append(
            f"- `{name}`: sha256 `{info['sha256']}`; "
            f"changed_from_stock `{str(info['changed_from_stock']).lower()}`"
        )
    md.append("")
    (OUT / "y2-v33-adbd-privdrop-bypass.md").write_text("\n".join(md), encoding="utf-8")
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(OUT.iterdir()):
            info = zipfile.ZipInfo(path.name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())


def main() -> None:
    copy_stock_inputs()
    boot_patch = patch_boot()
    manifest = write_reports(boot_patch)
    write_zip()
    zip_hash = boot_tools.sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(json.dumps({
        "output_dir": str(OUT.relative_to(ROOT)),
        "zip": str(ZIP.relative_to(ROOT)),
        "zip_sha256": zip_hash,
        "changed_files": [
            name for name, info in manifest["files"].items()
            if info["changed_from_stock"]
        ],
        "default_prop_patch": DEFAULT_PROP_PATCH,
        "added_adbd": boot_patch["added_adbd"],
    }, indent=2))


if __name__ == "__main__":
    main()
