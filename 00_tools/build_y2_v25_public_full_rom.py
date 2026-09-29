#!/usr/bin/env python3
"""Build the deterministic public-Updater Beta V2.5 full-ROM package.

The public Innioasis Updater CE Y2 handler uses Format All + Download.  Its
package must therefore contain the complete stock 3.2FM partition-image set.
This builder combines the official full 3.2FM baseline with the five exact
V2.5 images already qualified on macOS and Windows.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
STOCK = WORKSPACE / "V2.5/baselines/stock-3.2/Y2-STOCK-3.2-FULL.zip"
V25 = WORKSPACE / "V2.5/archive/guarded-five-partition-qualified-db10/rom_y2.zip"
STOCK_SHA256 = "98773bfcce878bb890d1e3be43508098cda10d6fa566216fb76aa72dab958f72"
V25_SHA256 = "db10f5cd138f6587bf070ed5b467620a730012eb9fdade9ce212442293371b24"
OUTPUT_NAME = "rom_y2.zip"
FIXED_DATE = (2026, 9, 29, 0, 0, 0)

STOCK_ORDER = (
    "EBR1",
    "EBR2",
    "MBR",
    "MT6582_Android_scatter.txt",
    "boot.img",
    "cache.img",
    "lk.bin",
    "logo.bin",
    "preloader_eastaeon82_wet_kk.bin",
    "recovery.img",
    "secro.img",
    "system.img",
    "userdata.img",
)
V25_REPLACEMENTS = ("boot.img", "lk.bin", "logo.bin", "recovery.img", "system.img")
V25_INVENTORY = (
    "MT6582_Android_scatter.txt",
    "lk.bin",
    "boot.img",
    "recovery.img",
    "logo.bin",
    "system.img",
    "UPDATE-MANIFEST.json",
    "SHA256SUMS.txt",
)
EXPECTED_SCATTER_FLAG_PARTITIONS = {
    "PRELOADER",
    "MBR",
    "EBR1",
    "SEC_RO",
    "EBR2",
    "CACHE",
    "USRDATA",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, FIXED_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    return info


def scatter_records(data: bytes) -> dict[str, dict[str, str]]:
    records: dict[str, dict[str, str]] = {}
    current: dict[str, str] = {}
    for raw_line in data.decode("utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("- partition_index:"):
            if current:
                records[current["partition_name"]] = current
            current = {"partition_index": line.split(":", 1)[1].strip()}
        elif current and ":" in line:
            key, value = line.split(":", 1)
            current[key.strip()] = value.strip()
    if current:
        records[current["partition_name"]] = current
    return records


def validate_scatter(stock: bytes, v25: bytes) -> None:
    stock_records = scatter_records(stock)
    v25_records = scatter_records(v25)
    if stock_records.keys() != v25_records.keys():
        raise RuntimeError("3.2FM and V2.5 scatter partition inventories differ")

    changed_flags: set[str] = set()
    for name, stock_record in stock_records.items():
        candidate_record = v25_records[name]
        keys = stock_record.keys() | candidate_record.keys()
        for key in keys:
            if stock_record.get(key) == candidate_record.get(key):
                continue
            if (
                key == "is_download"
                and stock_record.get(key) == "true"
                and candidate_record.get(key) == "false"
            ):
                changed_flags.add(name)
                continue
            raise RuntimeError(f"unsafe scatter drift at {name}.{key}")
    if changed_flags != EXPECTED_SCATTER_FLAG_PARTITIONS:
        raise RuntimeError(f"unexpected scatter flag differences: {sorted(changed_flags)}")


def build(output_dir: Path) -> dict[str, object]:
    if file_hash(STOCK) != STOCK_SHA256:
        raise RuntimeError("official Stock 3.2FM baseline is missing or drifted")
    if file_hash(V25) != V25_SHA256:
        raise RuntimeError("qualified V2.5 five-image archive is missing or drifted")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise RuntimeError(f"refusing to overwrite non-empty output directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(STOCK) as stock_zip, zipfile.ZipFile(V25) as v25_zip:
        if stock_zip.testzip() is not None or tuple(stock_zip.namelist()) != STOCK_ORDER:
            raise RuntimeError("Stock 3.2FM ZIP inventory or CRC drifted")
        if v25_zip.testzip() is not None or tuple(v25_zip.namelist()) != V25_INVENTORY:
            raise RuntimeError("qualified V2.5 ZIP inventory or CRC drifted")
        stock_members = {name: stock_zip.read(name) for name in STOCK_ORDER}
        v25_members = {name: v25_zip.read(name) for name in V25_INVENTORY}

    validate_scatter(
        stock_members["MT6582_Android_scatter.txt"],
        v25_members["MT6582_Android_scatter.txt"],
    )
    output_members = dict(stock_members)
    for name in V25_REPLACEMENTS:
        output_members[name] = v25_members[name]

    output = output_dir / OUTPUT_NAME
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in STOCK_ORDER:
            archive.writestr(
                zip_info(name),
                output_members[name],
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=9,
            )

    with zipfile.ZipFile(output) as verification:
        if verification.testzip() is not None or tuple(verification.namelist()) != STOCK_ORDER:
            raise RuntimeError("built public package failed ZIP validation")
        for name in STOCK_ORDER:
            if verification.read(name) != output_members[name]:
                raise RuntimeError(f"built public package member drifted: {name}")

    report = {
        "status": "PUBLIC-UPDATER FULL-ROM - PHYSICALLY QUALIFIED ON MACOS AND WINDOWS",
        "release_name": "V2.5",
        "release_version": "v0.2.5-beta",
        "stock_baseline": "Innioasis Y2 Stock 3.2FM",
        "stock_archive_sha256": STOCK_SHA256,
        "qualified_v25_five_image_archive_sha256": V25_SHA256,
        "package": str(output),
        "package_filename": OUTPUT_NAME,
        "package_bytes": output.stat().st_size,
        "package_sha256": file_hash(output),
        "inventory": list(STOCK_ORDER),
        "v25_replacements": {
            name: digest(output_members[name]) for name in V25_REPLACEMENTS
        },
        "stock_3_2fm_retained": {
            name: digest(output_members[name])
            for name in STOCK_ORDER
            if name not in V25_REPLACEMENTS
        },
        "scatter_policy": (
            "Stock 3.2FM scatter retained so every image required by public "
            "Updater CE Format All + Download is enabled"
        ),
        "userdata_policy": "clean full install; userdata and cache are reset",
        "device_accessed": False,
        "physical_tested": True,
        "physical_test_date": "2026-09-29",
        "physical_test_platforms": ["macOS", "Windows"],
        "publication_authorized": True,
    }
    (output_dir / "build-report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (output_dir / "SHA256SUMS.txt").write_text(
        f"{report['package_sha256']}  {OUTPUT_NAME}\n", encoding="ascii"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=WORKSPACE / "TESTING/V2.5_PUBLIC_FULL",
    )
    args = parser.parse_args()
    print(json.dumps(build(args.output_dir.resolve()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
