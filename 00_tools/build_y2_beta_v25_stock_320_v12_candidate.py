#!/usr/bin/env python3
"""Build V12 from frozen V7 with the real boot-completion bridge restored."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V7_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v7.py"
SPEC = importlib.util.spec_from_file_location("stage1_v7_frozen", V7_PATH)
V7 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V7)

BUILD_ID = "beta-v2.5-stock-3.2.0-v12-real-boot-completion"
V7_PACKAGE = V7.OUT
V7_PACKAGE_SHA256 = "70b58cebee84c0c93badfad2a1be1e7ae7d7cfc3fe4d873a936d45503e4d2e34"
ROUTE_SOURCE = ROOT / "00_tools/y2_beta_v25_v12_route_supervisor.sh"
GUARD_SOURCE = ROOT / "00_tools/y2_beta_v25_v12_presentation_guard.sh"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
PATCH_PATHS = {
    "sbin/y2v36route.sh": ROUTE_SOURCE,
    "sbin/y2v40routeguard.sh": GUARD_SOURCE,
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = V7.V6.V5.V4.V3.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    reports = []
    for path, source in PATCH_PATHS.items():
        before = entry_map[path]["data"]
        after = source.read_bytes()
        if not after.startswith(b"#!/system/bin/sh\n"):
            raise RuntimeError(f"{path}: invalid shell payload")
        entry_map[path]["data"] = after
        entry_map[path]["mode"] = 0o100750
        reports.append({"path": path, "before_sha256": digest(before),
                        "after_sha256": digest(after)})
    cpio = V7.V6.V5.V4.V3.PATCHER.build_cpio_newc(entries)
    ramdisk = V7.V6.V5.V4.V3.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = V7.V6.V5.V4.V3.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_mtk, final_entries = V7.V6.V5.V4.V3.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in PATCH_PATHS:
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name}:{path}: reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"]
            or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"]
            or final_mtk[:4] != mtk_header[:4]
            or final_mtk[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {"before_sha256": digest(image),
                    "after_sha256": digest(result), "entries": reports}


def main() -> None:
    if file_hash(V7_PACKAGE) != V7_PACKAGE_SHA256:
        raise RuntimeError("frozen, read-back V7 package drifted")
    for script in (ROUTE_SOURCE, GUARD_SOURCE):
        if not script.is_file():
            raise RuntimeError(f"missing V12 source: {script}")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(V7_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V7 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name])

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["publication_authorized"] = False
    manifest["physical_status"] = (
        "V11 reached Rockbox root in 25 seconds but failed presentation, "
        "screen-timeout and USB because Android never completed boot; V12 not tested"
    )
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": V7_PACKAGE_SHA256,
        "stage": "real-boot-completion-bridge-with-authenticated-immediate-title",
    })
    manifest["v12_boot_completion_correction"] = {
        "v11_evidence": (
            "V11 released presentation at uptime 19.45, then disabled five Stock "
            "components and force-stopped Stock at uptime 27.31-32.04; live state "
            "remained sys.boot_completed empty, mBootCompleted=false and USB LUN empty"
        ),
        "correction": (
            "never disable or force-stop Stock on Rockbox/settings routes; observe real "
            "sys.boot_completed=1 for five seconds and reassert the authenticated route "
            "at most once, and only if its destination lost foreground"
        ),
        "v11_userdata_repair": (
            "when the exact V11 isolation marker exists, re-enable only its five Stock "
            "components before route dispatch and remove the marker"
        ),
        "presentation": (
            "release immediately after a twice-validated protocol-v3 current-boot title "
            "record; native Rockbox retains the accepted 2.5-second title hold"
        ),
        "usb_policy": "no USB patch; retest the accepted USB path after real boot completion",
        "internal_logs": [
            "/data/local/tmp/Y2_V81_DEBUG/v25-v12-route-<boot-id>.txt",
            "/data/local/tmp/Y2_V81_DEBUG/v25-v12-presentation-<boot-id>.txt",
        ],
        "changed_entries": image_reports,
    }
    manifest["isolation_contract"]["changed_from_stage1_v7"] = [
        "boot.img:sbin/y2v36route.sh",
        "boot.img:sbin/y2v40routeguard.sh",
        "recovery.img:sbin/y2v36route.sh",
        "recovery.img:sbin/y2v40routeguard.sh",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode()
    package_members = V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(package_members)
    ).encode("ascii")
    changed = sorted(name for name in package_members if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V12 payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("V12 package CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [{"name": info.filename, "size": info.file_size,
                      "sha256": digest(archive.read(info))}
                     for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "TEST_ONLY_NOT_FOR_PUBLICATION",
        "package": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": file_hash(OUT), "base_package_sha256": V7_PACKAGE_SHA256,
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
