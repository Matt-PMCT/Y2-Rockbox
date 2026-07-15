#!/usr/bin/env python3
"""Build Y2 V29 firmware-level debug/root package.

This is a firmware-level diagnostic build, not another Android boot-key
experiment. It keeps stock preloader and stock LK, patches boot.img ramdisk
properties to expose ADB/debug behavior, and keeps the V29 Rockbox-capable
system image available as the Android payload.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import shutil
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V29_FULLRAW = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v29-recovery-debug-fullraw"
OUT = ROOT / "12_build_outputs" / "y2-rockbox-v29-firmware-debug-root"
ZIP = ROOT / "12_build_outputs" / "y2-rockbox-v29-firmware-debug-root.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-rockbox-v29-firmware-debug-root.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-15T00:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 15, 0, 0, 0)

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
    "persist.sys.usb.config": "mass_storage,adb",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def align(value: int, page_size: int) -> int:
    return ((value + page_size - 1) // page_size) * page_size


def parse_boot_image(data: bytes) -> dict:
    if data[:8] != b"ANDROID!":
        raise RuntimeError("boot.img is not an Android boot image")
    header = struct.unpack("<8s10I16s512s8I", data[:608])
    (
        magic,
        kernel_size,
        kernel_addr,
        ramdisk_size,
        ramdisk_addr,
        second_size,
        second_addr,
        tags_addr,
        page_size,
        dt_size,
        unused,
        name,
        cmdline,
        *image_id,
    ) = header
    kernel_offset = page_size
    ramdisk_offset = kernel_offset + align(kernel_size, page_size)
    second_offset = ramdisk_offset + align(ramdisk_size, page_size)
    dt_offset = second_offset + align(second_size, page_size)
    return {
        "magic": magic,
        "kernel_size": kernel_size,
        "kernel_addr": kernel_addr,
        "ramdisk_size": ramdisk_size,
        "ramdisk_addr": ramdisk_addr,
        "second_size": second_size,
        "second_addr": second_addr,
        "tags_addr": tags_addr,
        "page_size": page_size,
        "dt_size": dt_size,
        "unused": unused,
        "name": name,
        "cmdline": cmdline,
        "image_id": image_id,
        "kernel": data[kernel_offset : kernel_offset + kernel_size],
        "ramdisk": data[ramdisk_offset : ramdisk_offset + ramdisk_size],
        "second": data[second_offset : second_offset + second_size],
        "dt": data[dt_offset : dt_offset + dt_size],
    }


def parse_mtk_ramdisk(ramdisk: bytes) -> tuple[bytes, bytes]:
    if len(ramdisk) < 512 or ramdisk[8:14] != b"ROOTFS":
        raise RuntimeError("ramdisk does not have the expected 512-byte MTK ROOTFS header")
    payload_size = struct.unpack("<I", ramdisk[4:8])[0]
    payload = ramdisk[512 : 512 + payload_size]
    if payload[:2] != b"\x1f\x8b":
        raise RuntimeError("MTK ROOTFS payload is not gzip")
    cpio = gzip.decompress(payload)
    return ramdisk[:512], cpio


def parse_cpio_newc(cpio: bytes) -> list[dict]:
    entries = []
    pos = 0
    while pos + 110 <= len(cpio):
        header = cpio[pos : pos + 110]
        if header[:6] != b"070701":
            raise RuntimeError(f"bad cpio magic at offset {pos}")

        def field(start: int, end: int) -> int:
            return int(header[start:end], 16)

        namesize = field(94, 102)
        filesize = field(54, 62)
        name_start = pos + 110
        name_end = name_start + namesize
        name = cpio[name_start : name_end - 1].decode("utf-8")
        data_start = align(name_end, 4)
        data_end = data_start + filesize
        entries.append({
            "name": name,
            "ino": field(6, 14),
            "mode": field(14, 22),
            "uid": field(22, 30),
            "gid": field(30, 38),
            "nlink": field(38, 46),
            "mtime": field(46, 54),
            "data": cpio[data_start:data_end],
            "devmajor": field(62, 70),
            "devminor": field(70, 78),
            "rdevmajor": field(78, 86),
            "rdevminor": field(86, 94),
        })
        pos = align(data_end, 4)
        if name == "TRAILER!!!":
            break
    return entries


def build_cpio_newc(entries: list[dict]) -> bytes:
    out = bytearray()
    for entry in entries:
        name_bytes = entry["name"].encode("utf-8") + b"\0"
        data = entry["data"]
        fields = [
            "070701",
            f"{entry['ino']:08x}",
            f"{entry['mode']:08x}",
            f"{entry['uid']:08x}",
            f"{entry['gid']:08x}",
            f"{entry['nlink']:08x}",
            f"{entry['mtime']:08x}",
            f"{len(data):08x}",
            f"{entry['devmajor']:08x}",
            f"{entry['devminor']:08x}",
            f"{entry['rdevmajor']:08x}",
            f"{entry['rdevminor']:08x}",
            f"{len(name_bytes):08x}",
            "00000000",
        ]
        out.extend("".join(fields).encode("ascii"))
        out.extend(name_bytes)
        while len(out) % 4:
            out.append(0)
        out.extend(data)
        while len(out) % 4:
            out.append(0)
    return bytes(out)


def patch_default_prop(cpio: bytes) -> tuple[bytes, str, str]:
    entries = parse_cpio_newc(cpio)
    before = None
    after = None
    for entry in entries:
        if entry["name"] != "default.prop":
            continue
        before = entry["data"].decode("utf-8")
        lines = before.splitlines()
        seen = set()
        patched_lines = []
        for line in lines:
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
        raise RuntimeError("default.prop not found in boot ramdisk")
    return build_cpio_newc(entries), before, after


def build_mtk_ramdisk(original_header: bytes, cpio: bytes) -> bytes:
    payload = gzip.compress(cpio, compresslevel=9, mtime=0)
    header = bytearray(original_header)
    struct.pack_into("<I", header, 4, len(payload))
    return bytes(header) + payload


def build_boot_image(parts: dict, new_ramdisk: bytes) -> bytes:
    page_size = parts["page_size"]
    second = parts["second"]
    dt = parts["dt"]
    image_id_bytes = hashlib.sha1(
        parts["kernel"] + struct.pack("<I", len(parts["kernel"]))
        + new_ramdisk + struct.pack("<I", len(new_ramdisk))
        + second + struct.pack("<I", len(second))
    ).digest()
    image_id_words = list(struct.unpack("<5I", image_id_bytes)) + [0, 0, 0]

    header = struct.pack(
        "<8s10I16s512s8I",
        b"ANDROID!",
        len(parts["kernel"]),
        parts["kernel_addr"],
        len(new_ramdisk),
        parts["ramdisk_addr"],
        len(second),
        parts["second_addr"],
        parts["tags_addr"],
        page_size,
        len(dt),
        parts["unused"],
        parts["name"],
        parts["cmdline"],
        *image_id_words,
    )
    out = bytearray(header)
    out.extend(b"\0" * (page_size - len(out)))
    out.extend(parts["kernel"])
    out.extend(b"\0" * (align(len(parts["kernel"]), page_size) - len(parts["kernel"])))
    out.extend(new_ramdisk)
    out.extend(b"\0" * (align(len(new_ramdisk), page_size) - len(new_ramdisk)))
    out.extend(second)
    out.extend(b"\0" * (align(len(second), page_size) - len(second)))
    out.extend(dt)
    out.extend(b"\0" * (align(len(dt), page_size) - len(dt)))
    return bytes(out)


def copy_inputs() -> None:
    if not (V29_FULLRAW / "system.img").exists():
        raise FileNotFoundError(f"Missing V29 system image: {V29_FULLRAW / 'system.img'}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = V29_FULLRAW / name if name == "system.img" else STOCK / name
        shutil.copy2(source, OUT / name)


def patch_boot() -> dict:
    boot = OUT / "boot.img"
    original = boot.read_bytes()
    parts = parse_boot_image(original)
    mtk_header, cpio = parse_mtk_ramdisk(parts["ramdisk"])
    patched_cpio, before, after = patch_default_prop(cpio)
    new_ramdisk = build_mtk_ramdisk(mtk_header, patched_cpio)
    patched_boot = build_boot_image(parts, new_ramdisk)
    boot.write_bytes(patched_boot)
    return {
        "file": "boot.img",
        "kind": "Android boot image with MTK ROOTFS-wrapped gzip cpio ramdisk",
        "page_size": parts["page_size"],
        "old_ramdisk_size": parts["ramdisk_size"],
        "new_ramdisk_size": len(new_ramdisk),
        "default_prop_before": before,
        "default_prop_after": after,
        "patch": DEFAULT_PROP_PATCH,
    }


def write_reports(boot_patch: dict) -> dict:
    files = {}
    for name in FILES:
        out_path = OUT / name
        stock_path = STOCK / name
        out_hash = sha256(out_path)
        stock_hash = sha256(stock_path)
        files[name] = {
            "size": out_path.stat().st_size,
            "sha256": out_hash,
            "stock_sha256": stock_hash,
            "changed_from_stock": out_hash != stock_hash,
            "source": "v29_recovery_debug_fullraw" if name == "system.img" else "stock",
        }

    manifest = {
        "build": "y2-rockbox-v29-firmware-debug-root",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "source_rockbox_system": str((V29_FULLRAW / "system.img").relative_to(ROOT)),
        "flash_scope": "full flasher package shape; boot.img and system.img intentionally differ from stock",
        "files": files,
        "boot_patch": boot_patch,
        "safety": {
            "preloader": "stock",
            "lk": "stock",
            "preandroid_selector": "not implemented in this build",
            "reason": (
                "V28 failed after code-cave/raw-MMIO LK patching. V29 firmware debug "
                "keeps boot-chain executable code stock while enabling lower-level Android "
                "debug access for the next selector investigation."
            ),
        },
        "expected_test_signal": [
            "Device should power on normally because preloader and LK are stock.",
            "USB should expose ADB alongside mass storage if the ramdisk properties are honored.",
            "If ADB appears, test `adb shell id`, `adb root`, and `adb shell getprop ro.secure ro.debuggable ro.adb.secure persist.sys.usb.config`.",
            "Rockbox should still be available through the V29 system image route.",
            "Held-button routing is not implemented here; this is the firmware-level debug/root foothold for the next LK/preloader selector build.",
        ],
    }
    (OUT / "y2-rockbox-v29-firmware-debug-root.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, info in files.items() if info["changed_from_stock"]]
    md = [
        "# Y2 Rockbox V29 Firmware Debug Root",
        "",
        "## Scope",
        "",
        "- Flash package: full Y2 flasher package shape.",
        "- Firmware-level change: `boot.img` ramdisk `default.prop` debug/root properties.",
        "- Rockbox payload: V29 recovery-debug `system.img`.",
        "- Preloader: stock.",
        "- LK: stock.",
        f"- Changed files: `{', '.join(changed) if changed else 'none'}`.",
        "",
        "## Boot Ramdisk Patch",
        "",
    ]
    for key, value in DEFAULT_PROP_PATCH.items():
        md.append(f"- `{key}={value}`")
    md.extend([
        "",
        "## Why LK Is Stock In This Build",
        "",
        "V28 failed after branching from LK into a late code cave and reading raw keypad MMIO. This build does not repeat that pattern. It is still firmware-level work because `boot.img` is changed, but it keeps preloader/LK executable code stock so the device should remain recoverable while we try to gain ADB/root diagnostics.",
        "",
        "## Test Signal",
        "",
    ])
    md.extend(f"- {item}" for item in manifest["expected_test_signal"])
    md.extend(["", "## default.prop Before", "", "```text", boot_patch["default_prop_before"].rstrip(), "```"])
    md.extend(["", "## default.prop After", "", "```text", boot_patch["default_prop_after"].rstrip(), "```"])
    md.extend(["", "## File Hashes", ""])
    for name, info in files.items():
        md.append(
            f"- `{name}`: sha256 `{info['sha256']}`; "
            f"changed_from_stock `{str(info['changed_from_stock']).lower()}`; "
            f"source `{info['source']}`"
        )
    md.append("")
    (OUT / "y2-rockbox-v29-firmware-debug-root.md").write_text(
        "\n".join(md), encoding="utf-8"
    )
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
    copy_inputs()
    boot_patch = patch_boot()
    manifest = write_reports(boot_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(json.dumps({
        "output_dir": str(OUT.relative_to(ROOT)),
        "zip": str(ZIP.relative_to(ROOT)),
        "zip_sha256": zip_hash,
        "changed_files": [
            name for name, info in manifest["files"].items()
            if info["changed_from_stock"]
        ],
        "boot_patch": DEFAULT_PROP_PATCH,
    }, indent=2))


if __name__ == "__main__":
    main()
