#!/usr/bin/env python3
"""Build V8-DIAGNOSTIC from frozen V7 with a final-framework launch gate."""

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

BUILD_ID = "beta-v2.5-stock-3.2.0-v8-diagnostic"
V7_PACKAGE = V7.OUT
V7_PACKAGE_SHA256 = "70b58cebee84c0c93badfad2a1be1e7ae7d7cfc3fe4d873a936d45503e4d2e34"
LOGGER_SOURCE = ROOT / "00_tools/y2_beta_v25_internal_diagnostic_logger.sh"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
PATCH_PATHS = {
    "boot.img": ("sbin/y2v36route.sh", "sbin/y2v54earlydiag.sh"),
    "recovery.img": ("sbin/y2v36route.sh", "sbin/y2v54earlydiag.sh"),
}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def patch_route(data: bytes, label: str) -> bytes:
    text = data.decode("ascii")
    build_before = 'BUILD="y2-beta2-p14-boot-presentation-v8-state-preserving-async-route"'
    build_after = 'BUILD="y2-beta-v2.5-v8-diagnostic-final-framework-route"'
    if text.count(build_before) != 1:
        raise RuntimeError(f"{label}: route build anchor drifted")
    text = text.replace(build_before, build_after, 1)

    anchor = 'export BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE\n\ncase "$ROUTE" in\n'
    gate = '''export BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE

# A pristine Stock 3.2 data image can restart Android after an early Activity
# launch. Do not commit the one-shot route until the final framework instance
# has published boot completion. This preserves the accepted fast path on
# ordinary boots while preventing a successful-but-doomed pre-restart launch.
FRAMEWORK_ATTEMPT=0
while [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ] \
        && [ "$FRAMEWORK_ATTEMPT" -lt 75 ]; do
    if [ $((FRAMEWORK_ATTEMPT % 5)) -eq 0 ]; then
        echo "framework_wait_attempt=$FRAMEWORK_ATTEMPT vold=$(getprop vold.decrypt 2>/dev/null) zygote=$(getprop init.svc.zygote 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
    fi
    FRAMEWORK_ATTEMPT=$((FRAMEWORK_ATTEMPT + 1))
    pause_one_second
done
if [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]; then
    echo "result=final-framework-timeout attempts=$FRAMEWORK_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi
echo "final_framework_ready_attempt=$FRAMEWORK_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"

case "$ROUTE" in
'''
    if text.count(anchor) != 1:
        raise RuntimeError(f"{label}: framework gate anchor drifted")
    text = text.replace(anchor, gate, 1)
    return text.encode("ascii")


def patch_image(name: str, image: bytes, logger: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = V7.V6.V5.V4.V3.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    reports = []
    for path in PATCH_PATHS[name]:
        before = entry_map[path]["data"]
        after = patch_route(before, f"{name}:{path}") if path.endswith("y2v36route.sh") else logger
        entry_map[path]["data"] = after
        entry_map[path]["mode"] = 0o100750
        reports.append({"path": path, "before_sha256": digest(before), "after_sha256": digest(after)})
    cpio = V7.V6.V5.V4.V3.PATCHER.build_cpio_newc(entries)
    ramdisk = V7.V6.V5.V4.V3.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = V7.V6.V5.V4.V3.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_mtk, final_entries = V7.V6.V5.V4.V3.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in PATCH_PATHS[name]:
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name}:{path}: reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"] or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"] or final_mtk[:4] != mtk_header[:4]
            or final_mtk[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {"before_sha256": digest(image), "after_sha256": digest(result), "entries": reports}


def main() -> None:
    if file_hash(V7_PACKAGE) != V7_PACKAGE_SHA256:
        raise RuntimeError("frozen, read-back V7 package drifted")
    logger = LOGGER_SOURCE.read_bytes()
    if not logger.startswith(b"#!/system/bin/sh\n") or b"RBOX_TEST_LOGS" not in logger:
        raise RuntimeError("internal diagnostic logger contract failed")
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
        members[name], image_reports[name] = patch_image(name, members[name], logger)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "DIAGNOSTIC PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["publication_authorized"] = False
    manifest["physical_status"] = "V7 clean-Stock first boot failed; V8 diagnostic not tested"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": V7_PACKAGE_SHA256,
        "stage": "diagnose-and-prevent-pre-final-framework-route-loss",
    })
    manifest["v7_failure_hypothesis"] = {
        "observation": "animation releases to black after about 55 seconds on pristine Stock 3.2 data",
        "mechanism": "early Activity dispatch succeeds, dispatcher exits, then clean-data framework restart destroys the Activity",
        "diagnostic_correction": "wait for final sys.boot_completed before package policy and Activity dispatch",
        "internal_log_directory": "/storage/sdcard0/RBOX_TEST_LOGS/<boot-id>",
        "changed_entries": image_reports,
    }
    manifest["isolation_contract"]["changed_from_stage1_v7"] = [
        "boot.img:sbin/y2v36route.sh",
        "boot.img:sbin/y2v54earlydiag.sh",
        "recovery.img:sbin/y2v36route.sh",
        "recovery.img:sbin/y2v54earlydiag.sh",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    package_members = V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(package_members)
    ).encode("ascii")
    changed = sorted(name for name in package_members if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V8 diagnostic payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("V8 diagnostic package CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [{"name": info.filename, "size": info.file_size,
                      "sha256": digest(archive.read(info))} for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "DIAGNOSTIC_ONLY_NOT_FOR_PUBLICATION",
        "package": str(OUT), "bytes": OUT.stat().st_size, "sha256": file_hash(OUT),
        "base_package_sha256": V7_PACKAGE_SHA256,
        "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
        "changed_payloads": changed, "image_reports": image_reports,
        "device_accessed": False, "physical_tested": False, "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
