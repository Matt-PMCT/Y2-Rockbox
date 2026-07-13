#!/usr/bin/env python3
"""
Inspect and rewrite Android sparse images for the Innioasis Y2 MT6582 path.

The stock Y2 system image uses RAW and DONT_CARE sparse chunks only. Some
newer img2simg builds emit FILL chunks, which round-trip correctly but may not
be accepted by the old SP Flash Tool/DA combination used by the Y2 updater.
This tool can rewrite FILL chunks into DONT_CARE chunks when the fill pattern
is zero, or expanded RAW chunks when it is non-zero.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
from pathlib import Path


SPARSE_MAGIC = 0xED26FF3A
CHUNK_RAW = 0xCAC1
CHUNK_FILL = 0xCAC2
CHUNK_DONT_CARE = 0xCAC3
CHUNK_CRC32 = 0xCAC4


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_header(f) -> dict[str, int]:
    data = f.read(28)
    if len(data) != 28:
        raise RuntimeError("File is too small for an Android sparse header")
    magic, major, minor, file_hdr_sz, chunk_hdr_sz, blk_sz, total_blks, total_chunks, checksum = struct.unpack(
        "<IHHHHIIII", data
    )
    if magic != SPARSE_MAGIC:
        raise RuntimeError(f"Not an Android sparse image: magic 0x{magic:08x}")
    if file_hdr_sz < 28 or chunk_hdr_sz < 12:
        raise RuntimeError(f"Unsupported sparse header sizes: file={file_hdr_sz} chunk={chunk_hdr_sz}")
    if file_hdr_sz > 28:
        f.read(file_hdr_sz - 28)
    return {
        "magic": magic,
        "major": major,
        "minor": minor,
        "file_hdr_sz": file_hdr_sz,
        "chunk_hdr_sz": chunk_hdr_sz,
        "blk_sz": blk_sz,
        "total_blks": total_blks,
        "total_chunks": total_chunks,
        "checksum": checksum,
    }


def analyze(path: Path) -> dict[str, object]:
    with path.open("rb") as f:
        header = read_header(f)
        counts: dict[str, int] = {}
        fill_patterns: dict[str, int] = {}
        raw_payload_bytes = 0
        raw_output_bytes = 0
        chunks = []
        for index in range(header["total_chunks"]):
            offset = f.tell()
            chunk_header = f.read(header["chunk_hdr_sz"])
            if len(chunk_header) != header["chunk_hdr_sz"]:
                raise RuntimeError(f"Unexpected EOF reading chunk {index}")
            chunk_type, reserved, chunk_sz, total_sz = struct.unpack("<HHII", chunk_header[:12])
            data_sz = total_sz - header["chunk_hdr_sz"]
            key = f"0x{chunk_type:04x}"
            counts[key] = counts.get(key, 0) + 1
            raw_output_bytes += chunk_sz * header["blk_sz"]
            if chunk_type == CHUNK_RAW:
                raw_payload_bytes += data_sz
                f.seek(data_sz, 1)
            elif chunk_type == CHUNK_FILL:
                fill = f.read(4)
                fill_patterns[fill.hex()] = fill_patterns.get(fill.hex(), 0) + chunk_sz
                if data_sz > 4:
                    f.seek(data_sz - 4, 1)
            elif chunk_type in {CHUNK_DONT_CARE, CHUNK_CRC32}:
                f.seek(data_sz, 1)
            else:
                raise RuntimeError(f"Unknown sparse chunk type 0x{chunk_type:04x} at chunk {index}")
            if index < 12:
                chunks.append(
                    {
                        "index": index,
                        "type": key,
                        "blocks": chunk_sz,
                        "total_size": total_sz,
                        "file_offset": offset,
                    }
                )
    return {
        "path": str(path),
        "size": path.stat().st_size,
        "sha256": sha256_file(path),
        "header": header,
        "raw_size": header["blk_sz"] * header["total_blks"],
        "chunk_counts": counts,
        "fill_patterns_block_totals": fill_patterns,
        "raw_payload_bytes": raw_payload_bytes,
        "raw_output_bytes": raw_output_bytes,
        "first_chunks": chunks,
        "has_fill_chunks": counts.get("0xcac2", 0) > 0,
    }


def write_repeated(out, pattern: bytes, total: int) -> None:
    unit = pattern * max(1, 1024 * 1024 // len(pattern))
    remaining = total
    while remaining:
        n = min(remaining, len(unit))
        out.write(unit[:n])
        remaining -= n


def rewrite_without_fill(src: Path, dst: Path) -> dict[str, object]:
    converted_zero_fill = 0
    converted_nonzero_fill = 0
    with src.open("rb") as f, dst.open("wb") as out:
        header = read_header(f)
        out.write(
            struct.pack(
                "<IHHHHIIII",
                SPARSE_MAGIC,
                header["major"],
                header["minor"],
                header["file_hdr_sz"],
                header["chunk_hdr_sz"],
                header["blk_sz"],
                header["total_blks"],
                header["total_chunks"],
                header["checksum"],
            )
        )
        if header["file_hdr_sz"] > 28:
            out.write(b"\x00" * (header["file_hdr_sz"] - 28))

        for index in range(header["total_chunks"]):
            chunk_header = f.read(header["chunk_hdr_sz"])
            if len(chunk_header) != header["chunk_hdr_sz"]:
                raise RuntimeError(f"Unexpected EOF reading chunk {index}")
            chunk_type, reserved, chunk_sz, total_sz = struct.unpack("<HHII", chunk_header[:12])
            data_sz = total_sz - header["chunk_hdr_sz"]
            extra_header = chunk_header[12:]

            if chunk_type == CHUNK_RAW:
                out.write(chunk_header)
                remaining = data_sz
                while remaining:
                    data = f.read(min(1024 * 1024, remaining))
                    if not data:
                        raise RuntimeError(f"Unexpected EOF reading RAW chunk {index}")
                    out.write(data)
                    remaining -= len(data)
            elif chunk_type == CHUNK_DONT_CARE:
                out.write(chunk_header)
            elif chunk_type == CHUNK_CRC32:
                out.write(chunk_header)
                out.write(f.read(data_sz))
            elif chunk_type == CHUNK_FILL:
                fill = f.read(4)
                if data_sz > 4:
                    f.seek(data_sz - 4, 1)
                if fill == b"\x00\x00\x00\x00":
                    converted_zero_fill += 1
                    out.write(struct.pack("<HHII", CHUNK_DONT_CARE, reserved, chunk_sz, header["chunk_hdr_sz"]))
                    out.write(extra_header)
                else:
                    converted_nonzero_fill += 1
                    expanded = chunk_sz * header["blk_sz"]
                    out.write(struct.pack("<HHII", CHUNK_RAW, reserved, chunk_sz, header["chunk_hdr_sz"] + expanded))
                    out.write(extra_header)
                    write_repeated(out, fill, expanded)
            else:
                raise RuntimeError(f"Unknown sparse chunk type 0x{chunk_type:04x} at chunk {index}")

    return {
        "source": analyze(src),
        "rewritten": analyze(dst),
        "converted_zero_fill_chunks_to_dont_care": converted_zero_fill,
        "converted_nonzero_fill_chunks_to_raw": converted_nonzero_fill,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect or rewrite Android sparse images for Y2 compatibility.")
    parser.add_argument("image", type=Path)
    parser.add_argument("--rewrite-no-fill", type=Path, help="Write a sparse image containing no FILL chunks.")
    parser.add_argument("--out-json", type=Path)
    args = parser.parse_args()

    if args.rewrite_no_fill:
        report = rewrite_without_fill(args.image, args.rewrite_no_fill)
    else:
        report = analyze(args.image)

    text = json.dumps(report, indent=2, sort_keys=True)
    print(text)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(text + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
