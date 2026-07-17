#!/usr/bin/env python3
"""Build V45 from V42's power-working system and V44's non-stopping guard."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V42 = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb"
V44 = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard"
OUT = ROOT / "12_build_outputs" / "y2-v45-v42-system-nonstopping-guard"
ZIP = ROOT / "12_build_outputs" / "y2-v45-v42-system-nonstopping-guard.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v45-v42-system-nonstopping-guard.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-16T08:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 8, 0, 0)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v44_builder = load_module(
    "v44_builder", ROOT / "00_tools" / "build_y2_v44_nonstopping_route_guard.py"
)
FILES = v44_builder.FILES
REPORT_JSON = "y2-v45-v42-system-nonstopping-guard.json"
REPORT_MD = "y2-v45-v42-system-nonstopping-guard.md"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def copy_inputs() -> None:
    missing = [
        str(base / name)
        for base in (V42, V44)
        for name in FILES
        if not (base / name).is_file()
    ]
    if missing:
        raise FileNotFoundError("Missing V42/V44 inputs: " + ", ".join(missing))

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # V42 is the semantic base because its first clean stock gate physically passed.
    for name in FILES:
        shutil.copy2(V42 / name, OUT / name)

    # Carry forward only V44's already-built and validated non-stopping guard images.
    for name in ("boot.img", "recovery.img"):
        shutil.copy2(V44 / name, OUT / name)


def write_reports() -> dict:
    files = {}
    for name in FILES:
        current = sha256(OUT / name)
        v42_hash = sha256(V42 / name)
        v44_hash = sha256(V44 / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": current,
            "v42_sha256": v42_hash,
            "v44_sha256": v44_hash,
            "changed_from_v42": current != v42_hash,
            "changed_from_v44": current != v44_hash,
        }

    manifest = {
        "build": "y2-v45-v42-system-nonstopping-guard",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "composition": {
            "semantic_base": "y2-v42-boot-scoped-usb",
            "system": "exact V42 system.img",
            "boot": "exact V44 boot.img",
            "recovery": "exact V44 recovery.img",
            "all_other_firmware": "exact V42 files; also byte-identical between V42 and V44",
        },
        "physical_trigger": {
            "official_stock_baseline": (
                "Stock sleep/wake, idle timeout, USB storage, and post-USB sleep/wake all passed"
            ),
            "v44_clean_stock": (
                "The first no-key V44 boot reached stock, but short-power sleep/wake, "
                "idle timeout, and USB storage failed before any alternate route ran"
            ),
            "v42_clean_stock": (
                "The first no-key V42 boot physically passed stock sleep/wake"
            ),
        },
        "inference": (
            "V44's clean first-stock failure isolates the immediate regression to the "
            "V43 system image inherited by V44. V45 rolls that image back while retaining "
            "V44's package-state-safe alternate-route guard."
        ),
        "test_boundary": (
            "Restore and re-prove official stock first. Gate A is no-key stock sleep/wake, "
            "idle timeout, and USB. Do not run Rockbox unless Gate A passes."
        ),
        "files": files,
        "flash_scope_from_v42": "boot.img and recovery.img only",
        "flash_scope_from_v44": "system.img only",
        "selection_authority": "unchanged LK keypad matrix and selected init file",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# Y2 V45 V42 System with Non-Stopping Guard",
        "",
        "V45 is a narrow regression-isolation composition. It restores the exact V42",
        "system image that passed its first clean stock power gate and retains the exact",
        "V44 boot/recovery images whose alternate-route guard never changes package state.",
        "",
        "## Byte-level composition",
        "",
        "- `system.img`: exact V42.",
        "- `boot.img` and `recovery.img`: exact V44.",
        "- Every other firmware image: exact V42 and byte-identical between V42 and V44.",
        "- No cache, userdata, partition-table, preloader, LK, logo, or secro change.",
        "",
        "## Physical boundary",
        "",
        "Restore official stock and re-prove its complete power/USB baseline first.",
        "Stop V45 at the first no-key stock failure; do not run Rockbox unless Gate A passes.",
        "",
    ]
    (OUT / REPORT_MD).write_text("\n".join(lines), encoding="utf-8")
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
                "changed_from_v44": [
                    name
                    for name, item in manifest["files"].items()
                    if item["changed_from_v44"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
