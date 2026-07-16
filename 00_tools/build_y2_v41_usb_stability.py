#!/usr/bin/env python3
"""Build the V41 USB/theme/database stability package from V40."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V40 = ROOT / "12_build_outputs" / "y2-v40-route-isolation"
V41_SYSTEM = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v41-usb-stability"
OUT = ROOT / "12_build_outputs" / "y2-v41-usb-stability"
ZIP = ROOT / "12_build_outputs" / "y2-v41-usb-stability.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v41-usb-stability.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-16T03:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 3, 0, 0)

V40_BUILDER_PATH = ROOT / "00_tools" / "build_y2_v40_route_isolation.py"
spec = importlib.util.spec_from_file_location("v40_builder", V40_BUILDER_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot import {V40_BUILDER_PATH}")
v40_builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v40_builder)
FILES = v40_builder.FILES


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def copy_inputs() -> None:
    missing = [name for name in FILES if not (V40 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V40 inputs: " + ", ".join(missing))
    system_image = V41_SYSTEM / "system.img"
    if not system_image.is_file():
        raise FileNotFoundError(f"Missing V41 system image: {system_image}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = system_image if name == "system.img" else V40 / name
        shutil.copy2(source, OUT / name)


def write_reports() -> dict:
    files = {}
    for name in FILES:
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": sha256(OUT / name),
            "v40_sha256": sha256(V40 / name),
            "changed_from_v40": (OUT / name).read_bytes() != (V40 / name).read_bytes(),
        }

    manifest = {
        "build": "y2-v41-usb-stability",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v40-route-isolation",
        "physical_trigger": {
            "theme_persistence": "V40 replaced a user-selected SNAZZ3 config with MacClassic after USB return",
            "database_recovery": "V40 relaunched Rockbox around an interrupted tagcache update and repeated its recovery prompt",
        },
        "fixes": {
            "user_config": "Only outdated Y2-generated configs are upgraded; user-managed Rockbox configs are preserved",
            "database_temp": "Empty tagcache temp headers are removed while temp files containing recoverable payload are preserved",
            "stable_usb_return": "Storage broadcasts are coalesced behind a five-second quiet/readiness gate",
            "relaunch_guard": "Two rapid unlogged Rockbox process losses hold the firmware-home black shield until reboot",
            "diagnostics": "V41 records storage gating, process health, relaunch decisions, and database cleanup",
        },
        "unchanged": (
            "V40 boot/recovery route guards, normal stock init, LK/key mappings, "
            "kernels, logo.bin, boot animation, partition tables, native Rockbox "
            "libraries, cache, and userdata"
        ),
        "files": files,
        "flash_scope_from_v40": "system.img only; complete ZIP remains the supported package",
        "selection_authority": "unchanged LK keypad matrix and selected init file",
    }
    (OUT / "y2-v41-usb-stability.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v40"]]
    lines = [
        "# Y2 V41 USB Stability",
        "",
        "V41 preserves user themes, waits for stable storage before returning to",
        "Rockbox, cleans only empty tagcache recovery headers, and stops rapid",
        "unlogged process relaunches on the black route shield.",
        "",
        "## Changed from V40",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        "- Boot, recovery, LK, kernels, route guards, logos, partition tables,",
        "  cache, and userdata are byte-identical to V40.",
        "- All 42 native Rockbox libraries are byte-identical to V40.",
        "",
        "Use the complete V41 ZIP with Download Only. Never use Format All.",
        "",
    ]
    (OUT / "y2-v41-usb-stability.md").write_text(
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
    copy_inputs()
    manifest = write_reports()
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(OUT.relative_to(ROOT)),
                "zip": str(ZIP.relative_to(ROOT)),
                "zip_sha256": zip_hash,
                "changed_from_v40": [
                    name
                    for name, item in manifest["files"].items()
                    if item["changed_from_v40"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
