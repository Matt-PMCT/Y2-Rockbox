#!/usr/bin/env python3
"""Generate the exact-package manifest consumed by the guarded P05 V1 binding."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "build-intermediates/y2-beta2-p05-volume-longpress-v1-innioasis-full.zip"
MANIFEST = ROOT / "config/y2-beta2-p05-volume-longpress-v1-guarded-writer-package-manifest.json"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    with zipfile.ZipFile(PACKAGE) as archive:
        bad = archive.testzip()
        if bad is not None:
            raise RuntimeError(f"P05 package CRC failed at {bad}")
        members = [
            {
                "name": item.filename,
                "size": item.file_size,
                "sha256": sha256_bytes(archive.read(item)),
            }
            for item in archive.infolist()
        ]
    payload = {
        "output": {"sha256": sha256(PACKAGE), "member_count": len(members)},
        "members": members,
    }
    MANIFEST.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "manifest": str(MANIFEST),
        "manifest_sha256": sha256(MANIFEST),
        "package_sha256": sha256(PACKAGE),
        "member_count": len(members),
    }, indent=2))


if __name__ == "__main__":
    main()
