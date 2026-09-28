#!/usr/bin/env python3
"""Build the deterministic Beta V2.5 release wrapper from passed RC6 bytes."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "build-intermediates/beta-v2.5-class-a-candidate-rc6/Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
SOURCE_SHA256 = "8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54"
MAC_NAME = "Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
WINDOWS_NAME = "Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip"
PAYLOADS = ("MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img", "logo.bin", "system.img")
ORDER = PAYLOADS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
FIXED_DATE = (2026, 9, 28, 0, 0, 0)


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


def build(output_dir: Path) -> dict[str, object]:
    if not SOURCE.is_file() or file_hash(SOURCE) != SOURCE_SHA256:
        raise RuntimeError("physically passed RC6 archive is missing or drifted")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise RuntimeError(f"refusing to overwrite non-empty output directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(SOURCE) as archive:
        if archive.testzip() is not None or archive.namelist() != list(ORDER):
            raise RuntimeError("passed RC6 archive inventory or CRC drifted")
        members = {name: archive.read(name) for name in ORDER}

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest.update({
        "status": "BETA V2.5 RELEASE - GUARDED CLASS A UPDATE ONLY",
        "publication_authorized": True,
        "release_gate": (
            "keep private until this exact wrapper hash passes final manual-selection verification; "
            "then publish these exact bytes without rebuilding"
        ),
        "build_timestamp_policy": "fixed ZIP timestamp 2026-09-28T00:00:00",
    })
    manifest["build_identity"].update({
        "release": "Beta V2.5",
        "release_version": "v0.2.5-beta",
        "firmware_source_commit": "ee669ca726c5d6dc20a8ffbaba818a9a19cfe6ed",
    })
    manifest["source"].update({
        "role": "physically qualified RC6 firmware payload wrapped for Beta V2.5 release",
        "qualification_archive_sha256": SOURCE_SHA256,
        "reproduction_model": "deterministic metadata-only rewrap of exact physically passed RC6 payloads",
    })
    manifest["safety_gate_acknowledgement"]["package_approval"] = (
        "RC6 payload passed macOS and Windows; exact release wrapper requires final exact-hash confirmation"
    )
    manifest["physical_evidence"] = {
        "status": "RC6 PAYLOAD PASSED BOTH PLATFORMS; EXACT RELEASE WRAPPER FINAL GATE REQUIRED",
        "macos_clean_stock_3.2_to_rc6": "PASS",
        "windows_clean_stock_3.2_to_rc6": "PASS",
        "qualification_archive_sha256": SOURCE_SHA256,
        "required_references": [
            "00_project_docs/P20_20260923_V25_RELEASE_QUALIFICATION_AND_UPSTREAM_STATUS.md",
            "00_project_docs/P20_20260928_V25_RC6_WINDOWS_PHYSICAL_PASS.md",
        ],
    }
    manifest["updater_contract"].update({
        "route_version": "beta-v2.5-release-class-a-v1",
        "selection_mode": "manual exact UPDATE-ONLY ZIP selection",
        "compatible_filenames": [MAC_NAME, WINDOWS_NAME],
        "community_rom_y2_name_permitted": False,
    })
    manifest["installer_contract"].update({
        "clean_omitted_partitions_permitted": False,
        "whole_user_erase_permitted": False,
    })
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in PAYLOADS
    ).encode("ascii")

    mac = output_dir / MAC_NAME
    with zipfile.ZipFile(mac, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ORDER:
            archive.writestr(zip_info(name), members[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    windows = output_dir / WINDOWS_NAME
    shutil.copyfile(mac, windows)
    if file_hash(mac) != file_hash(windows):
        raise RuntimeError("Mac and Windows release aliases are not byte-identical")

    report = {
        "status": "PRIVATE FINAL RELEASE CANDIDATE - EXACT WRAPPER VERIFICATION REQUIRED",
        "source_qualification_sha256": SOURCE_SHA256,
        "release_sha256": file_hash(mac),
        "release_size": mac.stat().st_size,
        "mac_filename": MAC_NAME,
        "windows_filename": WINDOWS_NAME,
        "byte_identical": True,
        "payloads_byte_identical_to_physically_passed_rc6": True,
        "publication_requires_exact_wrapper_gate": True,
        "device_accessed": False,
    }
    (output_dir / "build-report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (output_dir / "RELEASE-SHA256SUMS.txt").write_text(
        f"{file_hash(mac)}  {MAC_NAME}\n{file_hash(windows)}  {WINDOWS_NAME}\n",
        encoding="ascii",
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output-dir", type=Path,
        default=ROOT / "build-intermediates/beta-v2.5-final-release-candidate",
    )
    args = parser.parse_args()
    print(json.dumps(build(args.output_dir.resolve()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
