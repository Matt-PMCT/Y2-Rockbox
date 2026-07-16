#!/usr/bin/env python3
"""Build the V43 stock-power-isolation package from V42."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V42 = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb"
V43_SYSTEM = (
    ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v43-stock-power-isolation"
)
OUT = ROOT / "12_build_outputs" / "y2-v43-stock-power-isolation"
ZIP = ROOT / "12_build_outputs" / "y2-v43-stock-power-isolation.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v43-stock-power-isolation.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-16T04:35:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 4, 35, 0)

V42_BUILDER_PATH = ROOT / "00_tools" / "build_y2_v42_boot_scoped_usb.py"
spec = importlib.util.spec_from_file_location("v42_builder", V42_BUILDER_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot import {V42_BUILDER_PATH}")
v42_builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v42_builder)
FILES = v42_builder.FILES


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def copy_inputs() -> None:
    missing = [name for name in FILES if not (V42 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V42 inputs: " + ", ".join(missing))
    system_image = V43_SYSTEM / "system.img"
    if not system_image.is_file():
        raise FileNotFoundError(f"Missing V43 system image: {system_image}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = system_image if name == "system.img" else V42 / name
        shutil.copy2(source, OUT / name)


def write_reports() -> dict:
    files = {}
    for name in FILES:
        current = sha256(OUT / name)
        previous = sha256(V42 / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": current,
            "v42_sha256": previous,
            "changed_from_v42": current != previous,
        }

    manifest = {
        "build": "y2-v43-stock-power-isolation",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v42-boot-scoped-usb",
        "physical_trigger": {
            "v42_initial_pass": (
                "Stock and Rockbox cold boots, Rockbox sleep/wake, and one USB return passed"
            ),
            "v42_stock_power_failure": (
                "After a Rockbox session and restart, stock power-button sleep/wake failed; "
                "a later full no-key stock boot still failed"
            ),
        },
        "audit": {
            "wake_mechanisms": (
                "No Java wake lock, global screen-timeout write, or power-button handler exists; "
                "the only app wake mechanism found was window wake flags"
            ),
            "restoration_risks": (
                "RockboxActivity re-added wake flags on every resume without a route check, and "
                "RockboxService returned START_STICKY"
            ),
        },
        "fixes": {
            "wake_flags": (
                "RockboxActivity and the firmware HOME shield clear SHOW_WHEN_LOCKED, "
                "TURN_SCREEN_ON, and KEEP_SCREEN_ON instead of setting them"
            ),
            "activity_route_guard": (
                "RockboxActivity rechecks firmware authority on storage waits, service start, "
                "new intents, and resume, then finishes immediately on a non-Rockbox route"
            ),
            "service_restoration": (
                "RockboxService is START_NOT_STICKY so Android cannot recreate it after process loss"
            ),
            "stock_cleanup": (
                "The HOME shield explicitly blocks Rockbox launch, cancels delayed launch work, "
                "starts stock, and stops any existing Rockbox service"
            ),
        },
        "unchanged": (
            "V42 boot-scoped USB logic, V41 theme/config and database fixes, V40 route "
            "guards, LK/key mappings, kernels, logo.bin, boot animation, partition tables, "
            "native Rockbox libraries, cache, and userdata"
        ),
        "files": files,
        "flash_scope_from_v42": "system.img only; complete ZIP remains the supported package",
        "selection_authority": "unchanged LK keypad matrix and selected init file",
    }
    (OUT / "y2-v43-stock-power-isolation.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v42"]]
    lines = [
        "# Y2 V43 Stock Power Isolation",
        "",
        "V43 removes the Rockbox app's ability to force the display awake, makes",
        "Rockbox service restoration non-sticky, and enforces the firmware route",
        "whenever an existing Rockbox activity is re-entered.",
        "",
        "## Changed from V42",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        "- Boot, recovery, LK, kernels, route guards, logos, partition tables,",
        "  cache, and userdata are byte-identical to V42.",
        "- All 42 native Rockbox libraries are byte-identical to V42.",
        "",
        "Use the complete V43 ZIP with Download Only. Never use Format All.",
        "",
    ]
    (OUT / "y2-v43-stock-power-isolation.md").write_text(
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
                "changed_from_v42": [
                    name
                    for name, item in manifest["files"].items()
                    if item["changed_from_v42"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
