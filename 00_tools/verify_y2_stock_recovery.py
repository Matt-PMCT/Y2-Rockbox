#!/usr/bin/env python3
"""Verify the offline Y2 stock-recovery chain without accessing a device."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import struct
import zipfile

from y2_pipeline import DIST_ROOT, PIPELINE_ROOT, load_profile, resolve_path, sha256_file


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROFILE = "y2-stock-3-1-7-recovery"
REPORT_ROOT = ROOT / "build-intermediates/y2-stock-recovery"
SPARSE_MAGIC = 0xED26FF3A
EXPECTED_DOWNLOADS = (
    ("PRELOADER", "preloader_eastaeon82_wet_kk.bin", "EMMC_BOOT_1"),
    ("MBR", "MBR", "EMMC_USER"),
    ("EBR1", "EBR1", "EMMC_USER"),
    ("UBOOT", "lk.bin", "EMMC_USER"),
    ("BOOTIMG", "boot.img", "EMMC_USER"),
    ("RECOVERY", "recovery.img", "EMMC_USER"),
    ("SEC_RO", "secro.img", "EMMC_USER"),
    ("LOGO", "logo.bin", "EMMC_USER"),
    ("EBR2", "EBR2", "EMMC_USER"),
    ("ANDROID", "system.img", "EMMC_USER"),
    ("CACHE", "cache.img", "EMMC_USER"),
    ("USRDATA", "userdata.img", "EMMC_USER"),
)


def zip_member_sha256(archive: zipfile.ZipFile, name: str) -> str:
    digest = hashlib.sha256()
    with archive.open(name) as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sparse_raw_size(archive: zipfile.ZipFile, name: str) -> int | None:
    with archive.open(name) as handle:
        header = handle.read(28)
    if len(header) != 28:
        return None
    magic, _major, _minor, _fh, _ch, block_size, blocks, _chunks, _crc = struct.unpack(
        "<I4H4I", header
    )
    return block_size * blocks if magic == SPARSE_MAGIC else None


def parse_scatter(text: str) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("- partition_index:"):
            if current:
                entries.append(current)
            current = {"partition_index": line.split(":", 1)[1].strip()}
        elif current and ":" in line and not line.startswith("#"):
            key, value = line.split(":", 1)
            current[key.strip()] = value.strip()
    if current:
        entries.append(current)
    return entries


def validate_source(profile: dict[str, object]) -> dict[str, object]:
    stock = profile["components"]["stock"]  # type: ignore[index]
    source = resolve_path(str(stock["path"]))  # type: ignore[index]
    expected_hash = str(stock["sha256"]).lower()  # type: ignore[index]
    actual_hash = sha256_file(source)
    if actual_hash != expected_hash:
        raise ValueError(f"Official stock ZIP hash mismatch: {actual_hash}")

    with zipfile.ZipFile(source) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Official stock ZIP CRC failure: {bad}")
        names = archive.namelist()
        manifest_name = "y2-official-stock-v3.1.7-20260601-full.json"
        manifest = json.loads(archive.read(manifest_name))
        required = list(manifest["required_flash_members"])
        missing = sorted(set(required) - set(names))
        if missing:
            raise ValueError(f"Official stock ZIP is missing: {', '.join(missing)}")

        file_results: list[dict[str, object]] = []
        for name in required:
            record = manifest["files"][name]
            info = archive.getinfo(name)
            actual_member_hash = zip_member_sha256(archive, name)
            if info.file_size != record["size"]:
                raise ValueError(f"Official member size mismatch: {name}")
            if actual_member_hash != str(record["sha256"]).lower():
                raise ValueError(f"Official member hash mismatch: {name}")
            if record.get("matches_independent_extract") is not True:
                raise ValueError(f"Independent-extract evidence is missing: {name}")
            file_results.append(
                {"name": name, "bytes": info.file_size, "sha256": actual_member_hash}
            )

        scatter_text = archive.read("MT6582_Android_scatter.txt").decode(
            "utf-8", errors="strict"
        )
        downloads = [
            entry for entry in parse_scatter(scatter_text)
            if entry.get("is_download", "").lower() == "true"
        ]
        observed = tuple(
            (entry.get("partition_name"), entry.get("file_name"), entry.get("region"))
            for entry in downloads
        )
        if observed != EXPECTED_DOWNLOADS:
            raise ValueError(f"Official scatter download plan changed: {observed!r}")

        partition_results: list[dict[str, object]] = []
        for entry in downloads:
            name = entry["file_name"]
            partition_size = int(entry["partition_size"], 0)
            stored_size = archive.getinfo(name).file_size
            raw_size = sparse_raw_size(archive, name) or stored_size
            if raw_size > partition_size:
                raise ValueError(f"{name} exceeds {entry['partition_name']}")
            partition_results.append(
                {
                    "partition": entry["partition_name"],
                    "file": name,
                    "region": entry["region"],
                    "physical_start_addr": entry["physical_start_addr"],
                    "partition_bytes": partition_size,
                    "image_bytes_on_disk": stored_size,
                    "image_bytes_when_written": raw_size,
                    "fits": True,
                }
            )

    return {
        "path": str(source),
        "bytes": source.stat().st_size,
        "sha256": actual_hash,
        "independently_matched_members": file_results,
        "scatter_downloads": partition_results,
    }


def validate_built_packages(profile: dict[str, object]) -> dict[str, object]:
    profile_id = str(profile["id"])
    packaging = profile["packaging"]  # type: ignore[index]
    windows = DIST_ROOT / profile_id / "windows" / str(packaging["windows_filename"])  # type: ignore[index]
    mac = DIST_ROOT / profile_id / "mac" / str(packaging["mac_filename"])  # type: ignore[index]
    mac_manifest_path = DIST_ROOT / profile_id / "mac/rom_y2.manifest.json"
    receipt_path = PIPELINE_ROOT / profile_id / "canonical-build.json"
    for path in (windows, mac, mac_manifest_path, receipt_path):
        if not path.is_file():
            raise FileNotFoundError(f"Recovery output is missing: {path}")

    stock_hash = str(profile["components"]["stock"]["sha256"]).lower()  # type: ignore[index]
    windows_hash = sha256_file(windows)
    if windows_hash != stock_hash:
        raise ValueError("Windows recovery output changed the official stock ZIP")
    expected_mac_hash = str(packaging["expected_mac_sha256"]).lower()  # type: ignore[index]
    mac_hash = sha256_file(mac)
    if mac_hash != expected_mac_hash:
        raise ValueError("Mac stock recovery ROM differs from its locked profile")

    for path in (windows, mac):
        with zipfile.ZipFile(path) as archive:
            bad = archive.testzip()
            if bad:
                raise ValueError(f"Recovery ZIP CRC failure in {path.name}: {bad}")

    mac_manifest = json.loads(mac_manifest_path.read_text(encoding="utf-8"))
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    if mac_manifest["firmware_source"]["sha256"] != stock_hash:
        raise ValueError("Mac recovery manifest is not linked to official stock")
    if Path(mac_manifest["firmware_source"]["path"]).resolve() != windows.resolve():
        raise ValueError("Mac recovery ROM was not built from the emitted Windows ZIP")
    if receipt["canonical_windows_source"]["sha256"] != stock_hash:
        raise ValueError("Canonical receipt is not linked to official stock")

    transformed = {item["member"]: item for item in mac_manifest["transformations"]}
    receipt_members = {
        item["name"]: item for item in receipt["canonical_windows_source"]["members"]
    }
    for name in ("system.img", "cache.img", "userdata.img"):
        if transformed[name]["source_sha256"] != receipt_members[name]["sha256"]:
            raise ValueError(f"Mac transformation provenance mismatch: {name}")

    return {
        "windows": {"path": str(windows), "bytes": windows.stat().st_size, "sha256": windows_hash},
        "mac": {"path": str(mac), "bytes": mac.stat().st_size, "sha256": mac_hash},
        "mac_manifest": str(mac_manifest_path),
        "canonical_receipt": str(receipt_path),
        "transformed_images": list(transformed.values()),
    }


def render_markdown(report: dict[str, object]) -> str:
    source = report["official_stock"]  # type: ignore[index]
    packages = report["packages"]  # type: ignore[index]
    lines = [
        "# Y2 Mac Stock Recovery Offline Verification",
        "",
        f"Verified: {report['verified_at']}",
        f"Status: **{report['status']}**",
        "",
        "## Locked Inputs",
        "",
        f"- Official stock ZIP: `{source['sha256']}`",  # type: ignore[index]
        f"- Windows recovery ZIP: `{packages['windows']['sha256']}`",  # type: ignore[index]
        f"- Mac recovery ROM: `{packages['mac']['sha256']}`",  # type: ignore[index]
        "- All 13 required flash files match the embedded manifest and both independent extracts.",
        "- ZIP CRC, partition fit, canonical receipt, and Windows-to-Mac provenance passed.",
        "",
        "## Expected Installed-Updater Write Order",
        "",
        "The official scatter selects 12 downloads. Installed InnioasisUpdater 1.1.7",
        "uses legacy Download Only semantics and moves preloader to the end:",
        "",
        "```text",
        "MBR, EBR1, UBOOT, BOOTIMG, RECOVERY, SEC_RO, LOGO, EBR2,",
        "ANDROID, CACHE, USRDATA, PRELOADER (EMMC_BOOT_1)",
        "```",
        "",
        "The exact live plan must still be captured from the physical-device session",
        "and compared with this list before approving a write.",
        "",
        "## Recovery Boundary",
        "",
        "The stock package does not contain device-unique NVRAM or PROTECT data.",
        "The updater preserves those partitions, but a complete readback must be made",
        "and hashed before experimental flashing. Hardware failure, failed eMMC, or a",
        "device that cannot enter MediaTek BROM cannot be solved by this package.",
        "",
        "No device was accessed by this offline verification.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default=DEFAULT_PROFILE)
    parser.add_argument("--output-dir", type=Path, default=REPORT_ROOT)
    args = parser.parse_args()
    profile, profile_path = load_profile(args.profile)
    source = validate_source(profile)
    packages = validate_built_packages(profile)
    report = {
        "schema_version": 1,
        "verified_at": dt.datetime.now().astimezone().isoformat(),
        "status": "offline-pass-physical-rollback-required",
        "profile_id": profile["id"],
        "profile_path": str(profile_path.relative_to(ROOT)),
        "official_stock": source,
        "packages": packages,
        "expected_live_write_order": [
            *[item[0] for item in EXPECTED_DOWNLOADS[1:]],
            EXPECTED_DOWNLOADS[0][0],
        ],
        "device_unique_readback_required": ["NVRAM", "PROTECT_F", "PROTECT_S"],
        "device_accessed": False,
    }
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "offline-verification.json"
    md_path = output_dir / "offline-verification.md"
    json_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")
    print(render_markdown(report), end="")
    print(f"JSON report: {json_path}")
    print(f"Markdown report: {md_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, KeyError, ValueError, zipfile.BadZipFile) as error:
        print(f"ERROR: {error}")
        raise SystemExit(2)
