#!/usr/bin/env python3
"""Build the deterministic corresponding-source archive for Y2 V2.5."""

from __future__ import annotations

import argparse
import hashlib
import io
import subprocess
import tarfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
OUTPUT_NAME = "Y2-Rockbox-V2.5-Source.zip"
PREFIX = "Y2-Rockbox-V2.5-Source"
FIXED_DATE = (2026, 9, 29, 0, 0, 0)


def run(*command: str, cwd: Path) -> bytes:
    return subprocess.run(
        command,
        cwd=cwd,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def add_tar(archive: zipfile.ZipFile, data: bytes) -> int:
    count = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as source:
        for member in source.getmembers():
            if not member.isfile():
                continue
            extracted = source.extractfile(member)
            if extracted is None:
                continue
            info = zipfile.ZipInfo(member.name, FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = (member.mode & 0xFFFF) << 16
            archive.writestr(
                info,
                extracted.read(),
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=9,
            )
            count += 1
    return count


def add_text(archive: zipfile.ZipFile, name: str, text: str) -> None:
    info = zipfile.ZipInfo(name, FIXED_DATE)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    archive.writestr(
        info,
        text.encode("utf-8"),
        compress_type=zipfile.ZIP_DEFLATED,
        compresslevel=9,
    )


def build(output_dir: Path) -> dict[str, object]:
    if run("git", "status", "--porcelain", cwd=ROOT).strip():
        raise RuntimeError("parent repository must be clean")
    submodule = ROOT / "11_rockbox_android/rockbox-y1"
    if run("git", "status", "--porcelain", cwd=submodule).strip():
        raise RuntimeError("Rockbox submodule must be clean")

    parent = run("git", "rev-parse", "HEAD", cwd=ROOT).decode().strip()
    pointer = run(
        "git", "ls-tree", "HEAD", "11_rockbox_android/rockbox-y1", cwd=ROOT
    ).decode().split()[2]
    checked_out = run("git", "rev-parse", "HEAD", cwd=submodule).decode().strip()
    if checked_out != pointer:
        raise RuntimeError(f"submodule checkout {checked_out} != parent pointer {pointer}")

    parent_tar = run(
        "git", "archive", "--format=tar", f"--prefix={PREFIX}/", parent, cwd=ROOT
    )
    rockbox_tar = run(
        "git",
        "archive",
        "--format=tar",
        f"--prefix={PREFIX}/11_rockbox_android/rockbox-y1/",
        pointer,
        cwd=submodule,
    )

    if output_dir.exists() and any(output_dir.iterdir()):
        raise RuntimeError(f"refusing to overwrite non-empty output directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / OUTPUT_NAME
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        parent_files = add_tar(archive, parent_tar)
        rockbox_files = add_tar(archive, rockbox_tar)
        add_text(
            archive,
            f"{PREFIX}/SOURCE-COMMITS.txt",
            (
                "Rockbox Y2 V2.5 corresponding source\n"
                f"Parent repository: {parent}\n"
                f"Rockbox submodule: {pointer}\n"
                "Baseline: official Innioasis Y2 Stock 3.2FM\n"
                "Firmware asset: rom_y2.zip\n"
            ),
        )

    with zipfile.ZipFile(output) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("source archive failed CRC validation")
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise RuntimeError("source archive contains duplicate paths")
        required = {
            f"{PREFIX}/00_tools/build_y2_v25_public_full_rom.py",
            f"{PREFIX}/00_tools/build_y2_beta_v25_stock_320_dark_default_rc1.py",
            f"{PREFIX}/11_rockbox_android/rockbox-y1/android/AndroidManifest.xml",
            f"{PREFIX}/11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxService.java",
            f"{PREFIX}/11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2Marker.java",
            f"{PREFIX}/SOURCE-COMMITS.txt",
        }
        missing = sorted(required - set(names))
        if missing:
            raise RuntimeError(f"source archive missing required paths: {missing}")

    report = {
        "status": "PASS",
        "archive": str(output),
        "archive_bytes": output.stat().st_size,
        "archive_sha256": file_hash(output),
        "parent_commit": parent,
        "rockbox_commit": pointer,
        "parent_files": parent_files,
        "rockbox_files": rockbox_files,
        "member_count": parent_files + rockbox_files + 1,
        "device_accessed": False,
    }
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output-dir", type=Path, default=WORKSPACE / "TESTING/V2.5_SOURCE"
    )
    args = parser.parse_args()
    import json

    print(json.dumps(build(args.output_dir.resolve()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
