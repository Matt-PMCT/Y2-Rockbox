#!/usr/bin/env python3
"""Build a deterministic, flat, local-only official Stock 3.2 restore ZIP."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
SOURCE = WORKSPACE / "MAC support/analysis/official-y2-fm-20260813/y2_v3.2.0_FM-20260813.zip"
SOURCE_SHA256 = "a9e04111fc8b87c54324e7bc111f1a75d0080de3ea07fa48c82ec30933d833c0"
OUTPUT = ROOT / "build-intermediates/y2-official-stock-v3.2.0-20260813-full-TEST.zip"
MANIFEST = ROOT / "config/y2-official-stock-v3.2.0-20260813-full-writer-manifest.json"
REPORT = ROOT / "build-intermediates/y2-official-stock-v3.2.0-20260813-full-build.json"
ZIP_TIMESTAMP = (2026, 8, 13, 13, 59, 0)
MEMBERS = (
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


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    if not SOURCE.is_file() or sha256_file(SOURCE) != SOURCE_SHA256:
        raise RuntimeError("official Stock 3.2 source archive is missing or drifted")
    with zipfile.ZipFile(SOURCE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("official Stock 3.2 source archive failed CRC")
        source_files = {}
        for info in archive.infolist():
            if info.is_dir():
                continue
            name = info.filename.rsplit("/", 1)[-1]
            if name in source_files:
                raise RuntimeError(f"duplicate official Stock 3.2 basename: {name}")
            source_files[name] = archive.read(info)
    missing = sorted(set(MEMBERS) - set(source_files))
    if missing:
        raise RuntimeError(f"official Stock 3.2 source members missing: {missing}")
    payloads = {name: source_files[name] for name in MEMBERS}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUTPUT, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as archive:
        for name in MEMBERS:
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, payloads[name])
    if zipfile.ZipFile(OUTPUT).testzip() is not None:
        raise RuntimeError("deterministic Stock 3.2 restore failed CRC")
    output_hash = sha256_file(OUTPUT)
    manifest = {
        "output": {"sha256": output_hash, "member_count": len(MEMBERS)},
        "members": [
            {"name": name, "size": len(payloads[name]), "sha256": sha256_bytes(payloads[name])}
            for name in MEMBERS
        ],
        "source": {
            "label": "official Y2 FM Stock 3.2.0 (2026-08-13)",
            "archive": str(SOURCE),
            "archive_sha256": SOURCE_SHA256,
        },
        "status": "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION",
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    report = {
        "output": str(OUTPUT),
        "bytes": OUTPUT.stat().st_size,
        "sha256": output_hash,
        "manifest": str(MANIFEST),
        "manifest_sha256": sha256_file(MANIFEST),
        "member_count": len(MEMBERS),
        "source_archive_sha256": SOURCE_SHA256,
        "device_accessed": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
