#!/usr/bin/env python3
"""Build V5: restart the presentation guard after first-boot framework resets."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V4_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v4.py"
SPEC = importlib.util.spec_from_file_location("stage1_v4_frozen", V4_PATH)
V4 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V4)

BUILD_ID = "beta-v2.5-stock-3.2.0-baseline-v5"
V4_PACKAGE = V4.OUT
V4_PACKAGE_SHA256 = "5a2b40a90df7b9888d2abfdd4854ea8c561b174d7471e2f46a65fbad7ab4ff10"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
SERVICE = "y2v40routeguard"
RC_PATHS = {"boot.img": ("factory_init.rc", "init.rc"), "recovery.img": ("init.rc",)}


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
    anchors = {
        "on property:vold.decrypt=trigger_restart_min_framework\n"
        "    write /sys/power/state on\n"
        "    write /sys/class/leds/lcd-backlight/brightness  120\n"
        "    start msensord\n"
        "    class_start main\n":
        "on property:vold.decrypt=trigger_restart_min_framework\n"
        "    write /sys/power/state on\n"
        "    write /sys/class/leds/lcd-backlight/brightness  120\n"
        "    start msensord\n"
        "    class_start main\n"
        "    restart y2v40routeguard\n",
        "on property:vold.decrypt=trigger_restart_framework\n"
        "    write /sys/power/state on\n"
        "    write /sys/class/leds/lcd-backlight/brightness  120 \n"
        "    start msensord\n"
        "    start permission_check\n"
        "    class_start main\n"
        "    class_start late_start\n":
        "on property:vold.decrypt=trigger_restart_framework\n"
        "    write /sys/power/state on\n"
        "    write /sys/class/leds/lcd-backlight/brightness  120 \n"
        "    start msensord\n"
        "    start permission_check\n"
        "    class_start main\n"
        "    class_start late_start\n"
        "    restart y2v40routeguard\n",
    }
    for anchor, replacement in anchors.items():
        if text.count(anchor) != 1:
            raise RuntimeError(f"{path}: exact framework-restart anchor drifted")
        text = text.replace(anchor, replacement, 1)
    return text.encode("utf-8")


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = V4.V3.ramdisk(image)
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
    cpio = V4.V3.PATCHER.build_cpio_newc(entries)
    ramdisk_image = V4.V3.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = V4.V3.PATCHER.build_boot_image(parts, ramdisk_image)
    final_parts, final_mtk, final_entries = V4.V3.ramdisk(result)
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
        "stage": "stock-3.2.0-first-clean-data-boot-late-start-reset-repair-no-rockbox-fm",
    })
    manifest["physical_status"] = "V4 readback passed; clean-data first boot exposed presentation-guard termination; V5 not tested"
    manifest["publication_authorized"] = False
    manifest["first_boot_guard_lifecycle_repair"] = {
        "observed": "Rockbox root ready underneath native boot animation on first boot after clean Stock 3.2",
        "cause": "late_start class reset terminates and disables the oneshot route guard during first-boot package reconciliation",
        "correction": "explicitly restart y2v40routeguard after both framework restart triggers; class, post-fs-data start and oneshot retained",
        "changed_entries": image_reports,
    }
    manifest["isolation_contract"]["changed_from_stage1_v4"] = [
        "boot.img:factory_init.rc:restart y2v40routeguard after both framework restart triggers",
        "boot.img:init.rc:restart y2v40routeguard after both framework restart triggers",
        "recovery.img:init.rc:restart y2v40routeguard after both framework restart triggers",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(V4.V3.V2.PACKAGE_MEMBERS)
    ).encode("ascii")
    changed = sorted(name for name in V4.V3.V2.PACKAGE_MEMBERS if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V5 payload delta: {changed}")
    ordered = V4.V3.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V4.V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("V5 package CRC failed")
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
