#!/usr/bin/env python3
"""Build a Y2 V30 ADB no-auth shell test package.

This is deliberately narrower than V29 firmware-debug-root:
- stock preloader
- stock LK
- stock system.img
- patched boot.img default.prop only

The test question is whether disabling secure ADB auth while keeping
ro.secure=1 moves the device from `adb offline` to a normal shell.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
OUT = ROOT / "12_build_outputs" / "y2-v30-adb-noauth-shell"
ZIP = ROOT / "12_build_outputs" / "y2-v30-adb-noauth-shell.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v30-adb-noauth-shell.zip.sha256.txt"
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
    "ro.secure": "1",
    "ro.debuggable": "1",
    "ro.adb.secure": "0",
    "persist.sys.usb.config": "mass_storage,adb",
}


def copy_stock_inputs() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(STOCK / name, OUT / name)


def patch_default_prop(cpio: bytes) -> tuple[bytes, str, str]:
    entries = boot_tools.parse_cpio_newc(cpio)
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
    return boot_tools.build_cpio_newc(entries), before, after


def patch_boot() -> dict:
    boot = OUT / "boot.img"
    original = boot.read_bytes()
    parts = boot_tools.parse_boot_image(original)
    mtk_header, cpio = boot_tools.parse_mtk_ramdisk(parts["ramdisk"])
    patched_cpio, before, after = patch_default_prop(cpio)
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
        "patch": DEFAULT_PROP_PATCH,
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
        "build": "y2-v30-adb-noauth-shell",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "flash_scope": "full flasher package shape; boot.img only intentionally differs from stock",
        "files": files,
        "boot_patch": boot_patch,
        "safety": {
            "preloader": "stock",
            "lk": "stock",
            "system": "stock",
            "root": "not enabled",
            "reason": "Test only whether ro.adb.secure=0 with ro.secure=1 brings ADB online.",
        },
        "expected_test_signal": [
            "Device should power on normally because preloader, LK, and system are stock.",
            "USB should expose mass_storage,adb as V29 already proved possible.",
            "`adb devices -l` should move from offline to device if secure ADB auth was the blocker.",
            "`adb shell id` should return uid=2000(shell), not root.",
        ],
    }
    (OUT / "y2-v30-adb-noauth-shell.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, info in files.items() if info["changed_from_stock"]]
    md = [
        "# Y2 V30 ADB No-Auth Shell",
        "",
        "## Scope",
        "",
        "- Flash package: full Y2 flasher package shape.",
        "- Intentional firmware change: `boot.img` ramdisk `default.prop` only.",
        "- Preloader: stock.",
        "- LK: stock.",
        "- System image: stock.",
        "- Root: not enabled.",
        f"- Changed files: `{', '.join(changed) if changed else 'none'}`.",
        "",
        "## Test Question",
        "",
        "Does disabling secure ADB authentication while keeping `ro.secure=1` move the V29-style ADB interface from `offline` to a normal shell?",
        "",
        "## default.prop Before",
        "",
        "```text",
        boot_patch["default_prop_before"].rstrip(),
        "```",
        "",
        "## default.prop After",
        "",
        "```text",
        boot_patch["default_prop_after"].rstrip(),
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
    (OUT / "y2-v30-adb-noauth-shell.md").write_text("\n".join(md), encoding="utf-8")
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
        "boot_patch": DEFAULT_PROP_PATCH,
    }, indent=2))


if __name__ == "__main__":
    main()
