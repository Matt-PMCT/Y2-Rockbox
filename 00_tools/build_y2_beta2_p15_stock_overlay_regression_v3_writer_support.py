#!/usr/bin/env python3
"""Generate the exact P15 V3 guarded-writer package manifest."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = (ROOT / "build-intermediates"
           / "beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip")
MANIFEST = (ROOT / "config"
            / "y2-beta2-p15-stock-overlay-regression-v3-guarded-writer-package-manifest.json")


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> None:
    with zipfile.ZipFile(PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("P15 V3 package failed CRC")
        members = [{
            "name": info.filename,
            "size": info.file_size,
            "sha256": hashlib.sha256(archive.read(info)).hexdigest(),
        } for info in archive.infolist()]
    payload = {
        "output": {"sha256": sha256_file(PACKAGE),
                   "member_count": len(members)},
        "members": members,
    }
    MANIFEST.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(MANIFEST),
                      "sha256": sha256_file(MANIFEST),
                      "members": len(members)}, indent=2))


if __name__ == "__main__":
    main()
