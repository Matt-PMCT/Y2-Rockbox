#!/usr/bin/env python3
"""Build V6: keep the presentation guard outside framework class resets."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V5_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v5.py"
SPEC = importlib.util.spec_from_file_location("stage1_v5_frozen", V5_PATH)
V5 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V5)

BUILD_ID = "beta-v2.5-stock-3.2.0-baseline-v6"
V4_PACKAGE = V5.V4_PACKAGE
V4_PACKAGE_SHA256 = V5.V4_PACKAGE_SHA256
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
RC_PATHS = V5.RC_PATHS


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def patch_rc(data: bytes, path: str) -> bytes:
    text = data.decode("utf-8")
    service_before = (
        "service y2v40routeguard /system/bin/sh /sbin/y2v40routeguard.sh\n"
        "    class late_start\n"
        "    user root\n"
        "    group root shell log system sdcard_r sdcard_rw media_rw\n"
        "    oneshot\n"
        "    seclabel u:r:init_shell:s0\n"
    )
    service_before_disabled = service_before.replace(
        "    oneshot\n", "    disabled\n    oneshot\n", 1)
    service_after = (
        "service y2v40routeguard /system/bin/sh /sbin/y2v40routeguard.sh\n"
        "    class core\n"
        "    user root\n"
        "    group root shell log system sdcard_r sdcard_rw media_rw\n"
        "    disabled\n"
        "    oneshot\n"
        "    seclabel u:r:init_shell:s0\n"
    )
    matches = text.count(service_before) + text.count(service_before_disabled)
    if matches != 1:
        raise RuntimeError(f"{path}: presentation-guard service anchor drifted")
    if service_before_disabled in text:
        text = text.replace(service_before_disabled, service_after, 1)
    else:
        text = text.replace(service_before, service_after, 1)

    if text.count("    start y2v40routeguard\n") != 1:
        raise RuntimeError(f"{path}: expected one explicit post-fs-data start")
    if text.count("restart y2v40routeguard") != 0:
        raise RuntimeError(f"{path}: a restart hook survived")
    return text.encode("utf-8")


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = V5.V4.V3.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    reports = []
    for path in RC_PATHS[name]:
        if path not in entry_map:
            raise RuntimeError(f"{name}: missing {path}")
        before = entry_map[path]["data"]
        after = patch_rc(before, f"{name}:{path}")
        entry_map[path]["data"] = after
        reports.append({"path": path, "before_sha256": digest(before),
                        "after_sha256": digest(after)})
    cpio = V5.V4.V3.PATCHER.build_cpio_newc(entries)
    ramdisk_image = V5.V4.V3.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = V5.V4.V3.PATCHER.build_boot_image(parts, ramdisk_image)
    final_parts, final_mtk, final_entries = V5.V4.V3.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in RC_PATHS[name]:
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name}:{path}: reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"]
            or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"]
            or final_mtk[:4] != mtk_header[:4] or final_mtk[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {"before_sha256": digest(image), "after_sha256": digest(result),
                    "changed_ramdisk_payloads": list(RC_PATHS[name]), "entries": reports}


def main() -> None:
    if file_hash(V4_PACKAGE) != V4_PACKAGE_SHA256:
        raise RuntimeError("frozen physically exercised V4 package drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(V4_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V4 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name])

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": V4_PACKAGE_SHA256,
        "stage": "stock-3.2.0-first-clean-data-single-presentation-guard-no-rockbox-fm",
    })
    manifest["physical_status"] = "V5 clean-Stock first boot failed; V6 not tested"
    manifest["publication_authorized"] = False
    manifest["first_boot_guard_lifecycle_repair"] = {
        "observed": "V5 repeatedly buzzed and remained in the native animation after 90 seconds",
        "cause": "V5 framework restart hooks created new guard instances that reset the title gate closed",
        "correction": "disabled core-class guard started once at post-fs-data; no framework restart hooks",
        "changed_entries": image_reports,
    }
    manifest["isolation_contract"]["changed_from_stage1_v4"] = [
        "boot.img:factory_init.rc:single core-class disabled guard",
        "boot.img:init.rc:single core-class disabled guard",
        "recovery.img:init.rc:single core-class disabled guard",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(V5.V4.V3.V2.PACKAGE_MEMBERS)
    ).encode("ascii")
    changed = sorted(name for name in V5.V4.V3.V2.PACKAGE_MEMBERS if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V6 payload delta: {changed}")
    ordered = V5.V4.V3.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V5.V4.V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("V6 package CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [{"name": info.filename, "size": info.file_size,
                      "sha256": digest(archive.read(info))} for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY", "package": str(OUT),
        "bytes": OUT.stat().st_size, "sha256": file_hash(OUT),
        "base_package_sha256": V4_PACKAGE_SHA256,
        "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
        "changed_payloads": changed, "image_reports": image_reports,
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
