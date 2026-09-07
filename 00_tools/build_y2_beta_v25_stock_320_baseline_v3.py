#!/usr/bin/env python3
"""Build the focused Stock 3.2.0 first-boot presentation repair.

V3 starts from the physically written and fully read-back Stage 1 V2 package.
It changes only sbin/y2v40routeguard.sh inside boot.img and recovery.img.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V2_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v2.py"
SPEC = importlib.util.spec_from_file_location("stage1_v2", V2_PATH)
V2 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V2)

BUILD_ID = "beta-v2.5-stock-3.2.0-baseline-v3"
V2_PACKAGE = V2.OUT
V2_PACKAGE_SHA256 = "f3b64cafa50b14e6e63090974738ee8f66f0d060c1d9cb0fff2b4ee67a5cc1f5"
GUARD_SOURCE = ROOT / "00_tools/y2_beta_v25_stock_320_presentation_guard_v3.sh"
GUARD_SCRIPT = "sbin/y2v40routeguard.sh"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
IMAGE_WORK = WORK / "images"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
CPIO_MTIME = 1788768000
PATCHER = V2.BASE.BOOT_TOOLS


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def data_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def ramdisk(image: bytes):
    return V2.BASE.parse_ramdisk(image)


def patch_image(name: str, image: bytes, guard: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    if GUARD_SCRIPT not in entry_map:
        raise RuntimeError(f"{name} lacks accepted presentation guard")
    before_guard = entry_map[GUARD_SCRIPT]["data"]
    entry_map[GUARD_SCRIPT]["data"] = guard
    entry_map[GUARD_SCRIPT]["mode"] = 0o100750
    entry_map[GUARD_SCRIPT]["mtime"] = CPIO_MTIME
    cpio = PATCHER.build_cpio_newc(entries)
    ramdisk_image = PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = PATCHER.build_boot_image(parts, ramdisk_image)
    final_parts, _final_header, final_entries = ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    changed = sorted(
        entry for entry in set(entry_map) | set(final_map)
        if entry_map.get(entry) != final_map.get(entry)
    )
    if changed or final_map[GUARD_SCRIPT]["data"] != guard:
        raise RuntimeError(f"{name} ramdisk reconstruction mismatch: {changed}")
    if final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{name} kernel changed")
    return result, {
        "before_sha256": data_hash(image),
        "after_sha256": data_hash(result),
        "before_guard_sha256": data_hash(before_guard),
        "after_guard_sha256": data_hash(guard),
        "changed_ramdisk_payloads": [GUARD_SCRIPT],
        "kernel_unchanged": True,
    }


def main() -> None:
    if file_hash(V2_PACKAGE) != V2_PACKAGE_SHA256:
        raise RuntimeError("physically exercised Stage 1 V2 package drifted")
    if not GUARD_SOURCE.is_file():
        raise RuntimeError("V3 guard source is missing")
    guard = GUARD_SOURCE.read_bytes()
    if not guard.startswith(b"#!/system/bin/sh\n") or b"/system/bin/content" in guard:
        raise RuntimeError("V3 guard identity or no-content contract failed")
    if WORK.exists():
        shutil.rmtree(WORK)
    IMAGE_WORK.mkdir(parents=True)
    with zipfile.ZipFile(V2_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Stage 1 V2 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name], guard)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "parent_commit": git("rev-parse", "HEAD"),
        "stage": "1-stock-3.2.0-first-boot-presentation-repair-no-rockbox-fm",
    })
    manifest["isolation_contract"].update({
        "changed_from_stage1_v2": [
            "boot.img:sbin/y2v40routeguard.sh",
            "recovery.img:sbin/y2v40routeguard.sh",
        ],
        "unchanged_from_stage1_v2": [
            "lk.bin", "logo.bin", "system.img", "Rockbox.apk",
            "native Rockbox core", "Stock 3.2.0 filesystem foundation",
        ],
        "presentation_repair": (
            "validate the same protocol-v3, current-boot title-ready record "
            "directly; never launch the first-boot-sensitive Android content client"
        ),
        "sd_logging": "atomic temp-file replacement on mounted SD storage",
    })
    manifest["physical_status"] = "Stage 1 V2 wrote/read back; V3 not tested"
    manifest["publication_authorized"] = False
    manifest["presentation_guard"] = {
        "source": str(GUARD_SOURCE.relative_to(ROOT)),
        "sha256": data_hash(guard),
        "provider_process_launched": False,
        "record_contract": {
            "protocol_version": "3", "boot_id": "current kernel boot ID",
            "route": "rockbox", "title_ready": "1",
        },
        "foreground_fail_open_seconds": 45,
        "image_reports": image_reports,
    }
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": data_hash(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{data_hash(members[name])}  {name}\n" for name in sorted(V2.PACKAGE_MEMBERS)
    ).encode("ascii")

    changed_payloads = sorted(
        name for name in V2.PACKAGE_MEMBERS
        if members[name] != original[name]
    )
    if changed_payloads != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V3 payload delta: {changed_payloads}")
    if OUT.exists():
        OUT.unlink()
    ordered = V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("Stage 1 V3 package CRC failed")
    package_hash = file_hash(OUT)
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [
            {"name": info.filename, "size": info.file_size,
             "sha256": data_hash(archive.read(info))}
            for info in archive.infolist()
        ]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": package_hash, "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY",
        "package": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": package_hash,
        "base_package_sha256": V2_PACKAGE_SHA256,
        "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
        "changed_payloads": changed_payloads,
        "changed_ramdisk_payloads": [GUARD_SCRIPT],
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
