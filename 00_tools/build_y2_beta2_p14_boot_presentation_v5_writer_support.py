#!/usr/bin/env python3
"""Generate an exact P14 V5-V8 guarded-writer package-member manifest."""

import hashlib
import json
import os
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VARIANT = os.environ.get("Y2_P14_WRITER_VARIANT", "v5")
if VARIANT not in ("v5", "v6", "v7", "v8"):
    raise RuntimeError(f"unsupported P14 writer variant: {VARIANT}")
PACKAGE = (ROOT / "build-intermediates"
           / f"beta2-p14-boot-presentation-{VARIANT}-p12-base-test.zip")
MANIFEST = (ROOT / "config"
            / f"y2-beta2-p14-boot-presentation-{VARIANT}-guarded-writer-package-manifest.json")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> None:
    with zipfile.ZipFile(PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError(f"P14 {VARIANT.upper()} package failed CRC")
        members = [{"name": item.filename, "size": item.file_size,
                    "sha256": digest(archive.read(item))}
                   for item in archive.infolist()]
    payload = {"output": {"sha256": file_digest(PACKAGE),
                           "member_count": len(members)},
               "members": members}
    MANIFEST.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(MANIFEST),
                      "sha256": file_digest(MANIFEST),
                      "members": len(members)}, indent=2))


if __name__ == "__main__":
    main()
