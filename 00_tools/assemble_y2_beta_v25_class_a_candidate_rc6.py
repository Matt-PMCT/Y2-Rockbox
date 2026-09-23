#!/usr/bin/env python3
"""Derive byte-identical platform Class A candidates from frozen reset RC6."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc6-TEST-ONLY.zip"
SOURCE_SHA256 = "6b7ae6e082c6f66548d3480e6c83bdf8f14e493cd2e7095c431f238c65784535"
OUT_DIR = ROOT / "build-intermediates/beta-v2.5-class-a-candidate-rc6"
MAC_NAME = "Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
WINDOWS_NAME = "Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip"
WRITER_MANIFEST = ROOT / "config/y2-beta-v2.5-mac-class-a-rc6-writer-manifest.json"
PAYLOADS = ("MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img", "logo.bin", "system.img")
ORDER = PAYLOADS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
RAW_SYSTEM_SIZE = 859_832_320
RAW_SYSTEM_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
FIXED_DATE = (2026, 9, 23, 0, 0, 0)
ROCKBOX_SOURCE_COMMIT = "5073cc9d380f8d01016ace6dceea89e0684038c1"
STOCK_320_ARCHIVE_SHA256 = "a9e04111fc8b87c54324e7bc111f1a75d0080de3ea07fa48c82ec30933d833c0"
STOCK_320_RAW_SYSTEM_SHA256 = "1dae7a2a47a921243359ec255f0a65a0a7722687d30742fce628929f8432dc84"
SAFETY_GATE_COMMIT = "eb3af6da5f07e191971e7cd2e2046e0a205cebd5"
SAFETY_GATE_SHA256 = "70ae0ba0f62e603d4324d9df2a271b2baf9b4263e2c2411436c361bcf742963b"
LEGACY_USER_BIAS = 0xB80000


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


def repository_commit() -> str:
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
        capture_output=True, text=True,
    ).stdout.strip()
    if len(commit) != 40:
        raise RuntimeError("could not resolve the exact source commit")
    return commit


def main() -> None:
    source_commit = repository_commit()
    if file_hash(SOURCE) != SOURCE_SHA256:
        raise RuntimeError("frozen reset RC6 source package drifted")
    with zipfile.ZipFile(SOURCE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("frozen reset RC6 source CRC failed")
        members = {name: archive.read(name) for name in PAYLOADS}
    manifest = {
        "schema": 2,
        "status": "QUALIFICATION CANDIDATE - NOT FOR PUBLICATION",
        "publication_authorized": False,
        "release_gate": "publish these exact bytes only after Windows and macOS physical qualification evidence passes",
        "build_timestamp_policy": "fixed ZIP timestamp 2026-09-23T00:00:00",
        "build_identity": {
            "release": "Beta V2.5",
            "source_commit": source_commit,
            "runtime_baseline": "Beta V2",
            "runtime_candidate": "reset RC6 early seven-component Stock isolation",
            "stock_ui": "3.2.0",
            "rockbox_fm": "not included; deferred to V3",
            "rockbox_source_commit": ROCKBOX_SOURCE_COMMIT,
        },
        "product_identity": {"model": "Y2", "product": "Innioasis Y2",
                             "project": "eastaeon82_wet_kk", "soc": "MT6582"},
        "source": {
            "role": "frozen reset RC6 qualification candidate",
            "sha256": SOURCE_SHA256,
            "reproduction_model": "committed assembler plus hash-pinned frozen RC6 input",
            "official_stock_3.2.0_archive_sha256": STOCK_320_ARCHIVE_SHA256,
            "official_stock_3.2.0_raw_system_sha256": STOCK_320_RAW_SYSTEM_SHA256,
            "rockbox_source_commit": ROCKBOX_SOURCE_COMMIT,
        },
        "supported_baselines": ["Stock 3.2.0"],
        "safety_gate_acknowledgement": {
            "document": "00_project_docs/BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md",
            "commit": SAFETY_GATE_COMMIT,
            "sha256": SAFETY_GATE_SHA256,
            "installation_class": "Class A state-preserving Rockbox update",
            "package_approval": "pending exact macOS and Windows physical qualification",
        },
        "updater_contract": {
            "contract_id": "y2-class-a-five-target-full-readback-v1",
            "route_version": "beta-v2.5-rc6-final-qualification",
            "mac_application": "RockBox Y2 Beta V2.5 GUARDED TEST",
            "mac_helper_release": "Y2MacClassAHelper-v0.2.5-macOS-arm64-rc6-final",
            "windows_application": "Innioasis Updater CE guarded Y2 Class A route",
            "selection_mode": "manual exact UPDATE-ONLY archive selection",
            "archive_binding": "exact filename, size, SHA-256 and eight-member inventory",
            "success_receipt": "one ready receipt followed by exactly five full readbacks",
            "binary_hash_record": "external qualification evidence; excluded here to avoid circular archive/writer hashing",
        },
        "physical_evidence": {
            "status": "pending",
            "macos_clean_stock_3.2_to_rc6": "not run",
            "windows_clean_stock_3.2_to_rc6": "not run",
            "required_reference": "00_project_docs/P20_20260923_V25_RELEASE_QUALIFICATION_AND_UPSTREAM_STATUS.md",
        },
        "installer_contract": {
            "class": "state-preserving update-only",
            "format_all_permitted": False,
            "erase_omitted_partitions_permitted": False,
            "post_write_verification_required": True,
        },
        "writer_address_model": {
            "storage_region": "EMMC_USER",
            "legacy_user_address_bias": hex(LEGACY_USER_BIAS),
            "effective_start_formula": "scatter physical_start_addr + legacy_user_address_bias",
        },
        "enabled_partitions": {
            "UBOOT": {"file_name": "lk.bin", "linear_start_addr": "0x3120000",
                      "scatter_physical_start_addr": "0x1d20000", "effective_write_start_addr": "0x28a0000",
                      "effective_partition_end_exclusive": "0x2900000", "partition_size": "0x60000", "region": "EMMC_USER"},
            "BOOTIMG": {"file_name": "boot.img", "linear_start_addr": "0x3180000",
                        "scatter_physical_start_addr": "0x1d80000", "effective_write_start_addr": "0x2900000",
                        "effective_partition_end_exclusive": "0x3900000", "partition_size": "0x1000000", "region": "EMMC_USER"},
            "RECOVERY": {"file_name": "recovery.img", "linear_start_addr": "0x4180000",
                         "scatter_physical_start_addr": "0x2d80000", "effective_write_start_addr": "0x3900000",
                         "effective_partition_end_exclusive": "0x4900000", "partition_size": "0x1000000", "region": "EMMC_USER"},
            "LOGO": {"file_name": "logo.bin", "linear_start_addr": "0x5800000",
                     "scatter_physical_start_addr": "0x4400000", "effective_write_start_addr": "0x4f80000",
                     "effective_partition_end_exclusive": "0x5280000", "partition_size": "0x300000", "region": "EMMC_USER"},
            "ANDROID": {"file_name": "system.img", "linear_start_addr": "0x6580000",
                        "scatter_physical_start_addr": "0x5180000", "effective_write_start_addr": "0x5d00000",
                        "effective_partition_end_exclusive": "0x39100000", "partition_size": "0x33400000", "region": "EMMC_USER"},
        },
        "files": {name: {"size": len(data), "sha256": digest(data)} for name, data in members.items()},
        "image_contract": {
            "system_format": "Android sparse", "system_sparse_sha256": digest(members["system.img"]),
            "system_decoded_size": RAW_SYSTEM_SIZE, "system_decoded_sha256": RAW_SYSTEM_SHA256,
            "write_lengths": {"UBOOT": hex(len(members["lk.bin"])), "BOOTIMG": hex(len(members["boot.img"])),
                              "RECOVERY": hex(len(members["recovery.img"])), "LOGO": hex(len(members["logo.bin"])),
                              "ANDROID": hex(RAW_SYSTEM_SIZE)},
        },
        "verification_contract": {
            "automatic_retry": False,
            "prewrite": "logical EMMC_USER MBR at 0x01400000 length 0x200",
            "postwrite": "five-range readback; exact four payloads and sparse-aware ANDROID filesystem/content verification",
        },
    }
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(f"{digest(members[name])}  {name}\n" for name in PAYLOADS).encode("ascii")
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)
    mac = OUT_DIR / MAC_NAME
    with zipfile.ZipFile(mac, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ORDER:
            archive.writestr(zip_info(name), members[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    windows = OUT_DIR / WINDOWS_NAME
    shutil.copyfile(mac, windows)
    if mac.read_bytes() != windows.read_bytes():
        raise RuntimeError("platform candidates are not byte-identical")
    with zipfile.ZipFile(mac) as archive:
        inventory = [{"name": info.filename, "size": info.file_size,
                      "sha256": digest(archive.read(info))}
                     for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(mac), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {"status": "BUILT-PUBLICATION-BLOCKED", "source_sha256": SOURCE_SHA256,
              "candidate_sha256": file_hash(mac), "candidate_size": mac.stat().st_size,
              "mac": str(mac), "windows": str(windows), "byte_identical": True,
              "writer_manifest": str(WRITER_MANIFEST), "publication_authorized": False}
    (OUT_DIR / "build-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
