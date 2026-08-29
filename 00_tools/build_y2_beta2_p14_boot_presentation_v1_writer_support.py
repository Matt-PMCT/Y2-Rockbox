#!/usr/bin/env python3
"""Generate the exact P14 Boot Presentation V1 guarded-writer package-member manifest."""

import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = (ROOT / "build-intermediates"
           / "beta2-p14-boot-presentation-v1-p12-base-test.zip")
MANIFEST = (ROOT / "config"
            / "y2-beta2-p14-boot-presentation-v1-guarded-writer-package-manifest.json")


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
            raise RuntimeError("P14 Boot Presentation V1 package failed CRC")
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
