#!/usr/bin/env python3
"""Build V7: keep route dispatch alive across Stock 3.2 first-boot resets."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V6_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v6.py"
SPEC = importlib.util.spec_from_file_location("stage1_v6_frozen", V6_PATH)
V6 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V6)

BUILD_ID = "beta-v2.5-stock-3.2.0-baseline-v7"
V6_PACKAGE = V6.OUT
V6_PACKAGE_SHA256 = "cbb54ab24c5586ecd403bdefa91afb31aefb458c0085d8465da7741f7bd126ad"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
RC_SERVICES = {
    "boot.img": {
        "factory_init.rc": "y2v38setroute",
        "init.rc": "y2v36stockroute",
    },
    "recovery.img": {"init.rc": "y2v38rbroute"},
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def patch_rc(data: bytes, path: str, service: str) -> bytes:
    text = data.decode("utf-8")
    header = f"service {service} /system/bin/sh /sbin/y2v36route.sh"
    start = text.find(header)
    if start < 0 or text.find(header, start + 1) >= 0:
        raise RuntimeError(f"{path}: route-dispatch service anchor drifted")
    end = text.find("\n\n", start)
    if end < 0:
        raise RuntimeError(f"{path}: route-dispatch service block is unterminated")
    block = text[start:end]
    if block.count("    class late_start\n") != 1:
        raise RuntimeError(f"{path}: expected one late_start class")
    if block.count("    disabled\n") != 1 or block.count("    oneshot\n") != 1:
        raise RuntimeError(f"{path}: disabled oneshot contract drifted")
    replacement = block.replace("    class late_start\n", "    class core\n", 1)
    text = text[:start] + replacement + text[end:]
    return text.encode("utf-8")


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = V6.V5.V4.V3.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    reports = []
    for path, service in RC_SERVICES[name].items():
        if path not in entry_map:
            raise RuntimeError(f"{name}: missing {path}")
        before = entry_map[path]["data"]
        after = patch_rc(before, f"{name}:{path}", service)
        entry_map[path]["data"] = after
        reports.append({
            "path": path,
            "service": service,
            "before_sha256": digest(before),
            "after_sha256": digest(after),
        })
    cpio = V6.V5.V4.V3.PATCHER.build_cpio_newc(entries)
    ramdisk_image = V6.V5.V4.V3.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = V6.V5.V4.V3.PATCHER.build_boot_image(parts, ramdisk_image)
    final_parts, final_mtk, final_entries = V6.V5.V4.V3.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in RC_SERVICES[name]:
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name}:{path}: reconstruction mismatch")
    if (
        final_parts["kernel"] != parts["kernel"]
        or final_parts["second"] != parts["second"]
        or final_parts["dt"] != parts["dt"]
        or final_mtk[:4] != mtk_header[:4]
        or final_mtk[8:] != mtk_header[8:]
    ):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {
        "before_sha256": digest(image),
        "after_sha256": digest(result),
        "changed_ramdisk_payloads": list(RC_SERVICES[name]),
        "entries": reports,
    }


def main() -> None:
    if file_hash(V6_PACKAGE) != V6_PACKAGE_SHA256:
        raise RuntimeError("frozen, read-back V6 package drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(V6_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V6 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name])

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": V6_PACKAGE_SHA256,
        "stage": "stock-3.2.0-pristine-first-boot-reset-safe-route-and-presentation",
    })
    manifest["physical_status"] = (
        "V6 write/readback passed; pristine first boot failed because the "
        "late_start route dispatcher was reset before Rockbox dispatch; V7 not tested"
    )
    manifest["publication_authorized"] = False
    manifest["first_boot_route_lifecycle_repair"] = {
        "observed": (
            "V6 animation released at its hard bound, then exposed a black surface; "
            "Rockbox title/root and first-life haptic never appeared"
        ),
        "cause": (
            "Stock 3.2 pristine Package Manager reconciliation resets late_start, "
            "terminating the disabled oneshot route dispatcher"
        ),
        "correction": (
            "move each explicitly started route-dispatch service from late_start "
            "to core; retain disabled oneshot behavior and all route-script bytes"
        ),
        "changed_entries": image_reports,
    }
    manifest["isolation_contract"]["changed_from_stage1_v6"] = [
        "boot.img:factory_init.rc:y2v38setroute class core",
        "boot.img:init.rc:y2v36stockroute class core",
        "recovery.img:init.rc:y2v38rbroute class core",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n"
        for name in sorted(V6.V5.V4.V3.V2.PACKAGE_MEMBERS)
    ).encode("ascii")
    changed = sorted(
        name for name in V6.V5.V4.V3.V2.PACKAGE_MEMBERS
        if members[name] != original[name]
    )
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V7 payload delta: {changed}")
    ordered = V6.V5.V4.V3.V2.PACKAGE_MEMBERS + (
        "UPDATE-MANIFEST.json", "SHA256SUMS.txt",
    )
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(
                V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                compress_type=zipfile.ZIP_DEFLATED, compresslevel=9,
            )
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("V7 package CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [
            {"name": info.filename, "size": info.file_size,
             "sha256": digest(archive.read(info))}
            for info in archive.infolist()
        ]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY",
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": file_hash(OUT),
        "base_package_sha256": V6_PACKAGE_SHA256,
        "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
        "changed_payloads": changed,
        "image_reports": image_reports,
        "device_accessed": False,
        "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
