#!/usr/bin/env python3
"""Derive byte-identical platform Class A candidates from accepted reset RC5."""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc5-TEST-ONLY.zip"
SOURCE_SHA256 = "eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9"
OUT_DIR = ROOT / "build-intermediates/beta-v2.5-class-a-candidate-rc5"
MAC_NAME = "Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
WINDOWS_NAME = "Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip"
PAYLOADS = ("MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img", "logo.bin", "system.img")
ORDER = PAYLOADS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
RAW_SYSTEM_SIZE = 859_832_320
RAW_SYSTEM_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
FIXED_DATE = (2026, 9, 23, 0, 0, 0)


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


def main() -> None:
    if file_hash(SOURCE) != SOURCE_SHA256:
        raise RuntimeError("accepted reset RC5 source package drifted")
    with zipfile.ZipFile(SOURCE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted reset RC5 source CRC failed")
        members = {name: archive.read(name) for name in PAYLOADS}
    manifest = {
        "schema": 2,
        "status": "PRODUCTION RELEASE - CLASS A UPDATE ONLY",
        "release_gate": "publish these exact bytes only after Windows and macOS physical qualification evidence passes",
        "build_timestamp_policy": "fixed ZIP timestamp 2026-09-23T00:00:00",
        "build_identity": {
            "release": "Beta V2.5",
            "source_commit": "b74c45ae5c118a65ece5248442347822fc747b64",
            "runtime_baseline": "Beta V2",
            "stock_ui": "3.2.0",
            "rockbox_fm": "not included; deferred to V3",
        },
        "product_identity": {"model": "Y2", "product": "Innioasis Y2",
                             "project": "eastaeon82_wet_kk", "soc": "MT6582"},
        "source": {"role": "accepted reset RC5 runtime baseline", "sha256": SOURCE_SHA256},
        "supported_baselines": ["Stock 3.2.0"],
        "installer_contract": {
            "class": "state-preserving update-only",
            "format_all_permitted": False,
            "erase_omitted_partitions_permitted": False,
            "post_write_verification_required": True,
        },
        "enabled_partitions": {
            "UBOOT": {"file_name": "lk.bin", "linear_start_addr": "0x3120000",
                      "physical_start_addr": "0x1d20000", "partition_size": "0x60000", "region": "EMMC_USER"},
            "BOOTIMG": {"file_name": "boot.img", "linear_start_addr": "0x3180000",
                        "physical_start_addr": "0x1d80000", "partition_size": "0x1000000", "region": "EMMC_USER"},
            "RECOVERY": {"file_name": "recovery.img", "linear_start_addr": "0x4180000",
                         "physical_start_addr": "0x2d80000", "partition_size": "0x1000000", "region": "EMMC_USER"},
            "LOGO": {"file_name": "logo.bin", "linear_start_addr": "0x5800000",
                     "physical_start_addr": "0x4400000", "partition_size": "0x300000", "region": "EMMC_USER"},
            "ANDROID": {"file_name": "system.img", "linear_start_addr": "0x6580000",
                        "physical_start_addr": "0x5180000", "partition_size": "0x33400000", "region": "EMMC_USER"},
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
    report = {"status": "BUILT-PUBLICATION-BLOCKED", "source_sha256": SOURCE_SHA256,
              "candidate_sha256": file_hash(mac), "candidate_size": mac.stat().st_size,
              "mac": str(mac), "windows": str(windows), "byte_identical": True,
              "publication_authorized": False}
    (OUT_DIR / "build-report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
