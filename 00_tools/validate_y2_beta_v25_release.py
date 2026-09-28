#!/usr/bin/env python3
"""Validate Beta V2.5 release wrappers against physically passed RC6."""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import zipfile
from pathlib import Path, PurePosixPath

import assemble_y2_beta_v25_release as build


KNOWN_BAD = {
    "b9f0a4459b3c3de0e9f5a6c99ec2f3246492ea065e43ff5996a5beb0777d026e",
    "22195ab5ef775585d73929c05b2fed28bb497c150705a91cc484a02308eb2a46",
    "2f9e8c2c5d6ec1c426b00fe9fe2eda25c9e5aac2a11a0d3f5c7dbd6b5cb2302f",
    "0b75b26955f95ac23b28ad37d6ce5f0e83165a2cd67fa5ca91ff075216c6f1ca",
    "6accb71daa7ece7ea25541401002f95eaf8a7ac48dd9e058134f4dab887f8d46",
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def check(results: list[tuple[str, bool]], name: str, condition: bool) -> None:
    results.append((name, bool(condition)))


def validate(output_dir: Path, twin_dir: Path | None) -> int:
    results: list[tuple[str, bool]] = []
    mac = output_dir / build.MAC_NAME
    windows = output_dir / build.WINDOWS_NAME
    check(results, "release-files-exist", mac.is_file() and windows.is_file())
    if not mac.is_file() or not windows.is_file():
        for name, ok in results:
            print(f"{'PASS' if ok else 'FAIL'} {name}")
        return 1
    release_hash = file_hash(mac)
    check(results, "platform-aliases-byte-identical", mac.read_bytes() == windows.read_bytes())
    check(results, "known-bad-denylist", release_hash not in KNOWN_BAD)
    if twin_dir is not None:
        check(results, "independent-rebuild-byte-identical", mac.read_bytes() == (twin_dir / build.MAC_NAME).read_bytes())

    with zipfile.ZipFile(build.SOURCE) as source, zipfile.ZipFile(mac) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        check(results, "zip-crc", archive.testzip() is None)
        check(results, "inventory-exact-flat-order", names == list(build.ORDER))
        check(results, "no-duplicate-paths", len(names) == len(set(names)))
        check(results, "no-case-collisions", len({name.casefold() for name in names}) == len(names))
        check(results, "no-traversal-or-nesting", all(
            len(PurePosixPath(name).parts) == 1 and name not in {".", ".."} for name in names
        ))
        check(results, "regular-files-only", all(((info.external_attr >> 16) & 0o170000) == 0o100000 for info in infos))
        check(results, "payloads-exactly-match-passed-rc6", all(
            archive.read(name) == source.read(name) for name in build.PAYLOADS
        ))
        check(results, "only-wrapper-metadata-differs", all(
            archive.read(name) == source.read(name) for name in build.PAYLOADS
        ) and any(archive.read(name) != source.read(name) for name in ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")))

        manifest = json.loads(archive.read("UPDATE-MANIFEST.json"))
        installer = manifest["installer_contract"]
        updater = manifest["updater_contract"]
        check(results, "release-labelled", manifest["status"] == "BETA V2.5 RELEASE - GUARDED CLASS A UPDATE ONLY")
        check(results, "release-wrapper-authorized", manifest["publication_authorized"] is True)
        check(results, "class-a-no-format-clean-erase", installer["class"] == "state-preserving update-only"
              and installer["format_all_permitted"] is False
              and installer["erase_omitted_partitions_permitted"] is False
              and installer["clean_omitted_partitions_permitted"] is False
              and installer["whole_user_erase_permitted"] is False)
        check(results, "manual-picker-compatible-names", updater["compatible_filenames"] == [build.MAC_NAME, build.WINDOWS_NAME])
        check(results, "rom-y2-forbidden", updater["community_rom_y2_name_permitted"] is False)
        check(results, "physical-evidence-bound", manifest["physical_evidence"]["qualification_archive_sha256"] == build.SOURCE_SHA256)
        check(results, "enabled-five-targets", set(manifest["enabled_partitions"]) == {"UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"})
        check(results, "android-sparse-format", struct.unpack("<I", archive.read("system.img")[:4])[0] == 0xED26FF3A)
        check(results, "android-boot-images", archive.read("boot.img")[:8] == b"ANDROID!" and archive.read("recovery.img")[:8] == b"ANDROID!")

        checksum_lines = archive.read("SHA256SUMS.txt").decode("ascii").splitlines()
        expected = [f"{digest(archive.read(name))}  {name}" for name in build.PAYLOADS]
        check(results, "payload-checksums-complete", checksum_lines == expected)

        scatter = archive.read("MT6582_Android_scatter.txt").decode("utf-8", "strict")
        enabled = []
        current = None
        for line in scatter.splitlines():
            stripped = line.strip()
            if stripped.startswith("partition_name:"):
                current = stripped.split(":", 1)[1].strip()
            elif stripped.startswith("is_download:") and stripped.endswith("true") and current:
                enabled.append(current)
        check(results, "scatter-five-targets-only", enabled == ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"])

    passed = sum(ok for _, ok in results)
    for name, ok in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    print(f"RESULT {passed}/{len(results)}")
    print(f"SHA256 {release_hash}")
    return 0 if passed == len(results) else 1


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--twin-dir", type=Path)
    args = parser.parse_args()
    raise SystemExit(validate(args.output_dir.resolve(), args.twin_dir.resolve() if args.twin_dir else None))


if __name__ == "__main__":
    main()
