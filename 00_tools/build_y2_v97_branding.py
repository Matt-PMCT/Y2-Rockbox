#!/usr/bin/env python3
"""Build V97's visually-off MTK pre-animation logo partition.

LK can only display a static logo before Android owns the framebuffer.  V97
keeps every charging/error asset byte-identical and replaces only the two
normal full-screen logo slots with black.  The visible display therefore
begins with Android's existing continuous SPYCE animation instead of a static
SPYCE frame.
"""

from __future__ import annotations

import argparse
import hashlib
import struct
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 480
HEIGHT = 360
MTK_LOGO_MAGIC = 0x58881688
MTK_HEADER_SIZE = 0x200
V88_PACKAGE = (
    ROOT / "local-inputs" / "firmware" / "released-v88"
    / "Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def unpack_logo(data: bytes) -> tuple[bytes, list[bytes]]:
    magic, outer_size = struct.unpack_from("<II", data, 0)
    if magic != MTK_LOGO_MAGIC or outer_size != len(data) - MTK_HEADER_SIZE:
        raise RuntimeError("Unexpected MTK logo outer header")
    count, pack_size = struct.unpack_from("<II", data, MTK_HEADER_SIZE)
    if count != 39 or pack_size != outer_size:
        raise RuntimeError("Unexpected MTK logo pack header")
    offsets = list(struct.unpack_from(
        f"<{count}I", data, MTK_HEADER_SIZE + 8))
    if offsets[0] != 8 + count * 4 or offsets != sorted(offsets):
        raise RuntimeError("Invalid MTK logo offsets")
    pack = data[MTK_HEADER_SIZE:MTK_HEADER_SIZE + pack_size]
    limits = offsets[1:] + [pack_size]
    images = [zlib.decompress(pack[start:end])
              for start, end in zip(offsets, limits)]
    return data[:MTK_HEADER_SIZE], images


def build_logo(base: bytes, output: Path) -> None:
    prefix, images = unpack_logo(base)
    black = bytes(WIDTH * HEIGHT * 2)
    images[0] = black
    images[38] = black
    compressed = [zlib.compress(image, 9) for image in images]
    header_size = 8 + len(compressed) * 4
    offsets = []
    cursor = header_size
    for blob in compressed:
        offsets.append(cursor)
        cursor += len(blob)
    pack = (struct.pack("<II", len(compressed), cursor)
            + struct.pack(f"<{len(offsets)}I", *offsets)
            + b"".join(compressed))
    prefix = bytearray(prefix)
    struct.pack_into("<II", prefix, 0, MTK_LOGO_MAGIC, len(pack))
    output.write_bytes(bytes(prefix) + pack)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(V88_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Accepted V88 package failed CRC")
        base = archive.read("logo.bin")

    base_path = args.out_dir / "logo.v88.bin"
    output = args.out_dir / "logo.bin"
    base_path.write_bytes(base)
    build_logo(base, output)

    _, original = unpack_logo(base)
    _, built = unpack_logo(output.read_bytes())
    expected = bytes(WIDTH * HEIGHT * 2)
    if built[0] != expected or built[38] != expected:
        raise RuntimeError("V97 normal logo slots are not black")
    if any(built[index] != original[index] for index in range(1, 38)):
        raise RuntimeError("V97 changed a charging/error logo slot")

    print(f"logo={output} sha256={sha256(output)}")
    print("changed_slots=0,38; preserved_slots=1-37")


if __name__ == "__main__":
    main()
