#!/usr/bin/env python3
"""Fail-closed offline validation of the V6 single-guard lifecycle repair."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v6.py"
SPEC = importlib.util.spec_from_file_location("stage1_v6", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)
REPORT = BUILDER.WORK / "offline-validation.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def entry_contract(entry: dict) -> tuple:
    return tuple(entry.get(key) for key in (
        "mode", "uid", "gid", "nlink", "mtime", "data", "devmajor",
        "devminor", "rdevmajor", "rdevminor",
    ))


def main() -> None:
    if file_hash(BUILDER.V4_PACKAGE) != BUILDER.V4_PACKAGE_SHA256:
        raise RuntimeError("frozen V4 base drifted")
    with zipfile.ZipFile(BUILDER.OUT) as candidate_archive, \
            zipfile.ZipFile(BUILDER.V4_PACKAGE) as base_archive:
        if candidate_archive.testzip() is not None:
            raise RuntimeError("candidate CRC failed")
        if candidate_archive.namelist() != base_archive.namelist():
            raise RuntimeError("candidate inventory or order drifted")
        candidate = {name: candidate_archive.read(name) for name in candidate_archive.namelist()}
        base = {name: base_archive.read(name) for name in base_archive.namelist()}
    payloads = BUILDER.V5.V4.V3.V2.PACKAGE_MEMBERS
    delta = sorted(name for name in payloads if candidate[name] != base[name])
    if delta != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V6 payload delta: {delta}")

    image_details = {}
    guard_path = BUILDER.V5.V4.GUARD_SCRIPT
    for name in ("boot.img", "recovery.img"):
        base_parts, base_mtk, base_entries = BUILDER.V5.V4.V3.ramdisk(base[name])
        new_parts, new_mtk, new_entries = BUILDER.V5.V4.V3.ramdisk(candidate[name])
        base_map = {entry["name"]: entry for entry in base_entries}
        new_map = {entry["name"]: entry for entry in new_entries}
        entry_delta = sorted(path for path in set(base_map) | set(new_map)
                             if path not in base_map or path not in new_map
                             or entry_contract(base_map[path]) != entry_contract(new_map[path]))
        if entry_delta != sorted(BUILDER.RC_PATHS[name]):
            raise RuntimeError(f"{name} ramdisk scope drifted: {entry_delta}")
        for path in BUILDER.RC_PATHS[name]:
            expected = BUILDER.patch_rc(base_map[path]["data"], f"{name}:{path}")
            if new_map[path]["data"] != expected:
                raise RuntimeError(f"{name}:{path}: delta is not exact")
            text = expected.decode("utf-8")
            service = text[text.index("service y2v40routeguard"):]
            next_service = service.find("\nservice ", 1)
            if next_service >= 0:
                service = service[:next_service]
            required = ("    class core\n", "    disabled\n", "    oneshot\n")
            if not all(item in service for item in required):
                raise RuntimeError(f"{name}:{path}: core/disabled/oneshot contract failed")
            if "class late_start" in service or "restart y2v40routeguard" in text:
                raise RuntimeError(f"{name}:{path}: reset-prone lifecycle survived")
            if text.count("    start y2v40routeguard\n") != 1:
                raise RuntimeError(f"{name}:{path}: post-fs-data start is not singular")
            if "class_reset core" in text or "class_stop core" in text:
                raise RuntimeError(f"{name}:{path}: selected route resets the core class")
        if new_map[guard_path]["data"] != base_map[guard_path]["data"]:
            raise RuntimeError(f"{name}: presentation guard bytes drifted")
        if (new_parts["kernel"] != base_parts["kernel"]
                or new_parts["second"] != base_parts["second"]
                or new_parts["dt"] != base_parts["dt"]
                or new_mtk[:4] != base_mtk[:4] or new_mtk[8:] != base_mtk[8:]):
            raise RuntimeError(f"{name}: non-ramdisk fields drifted")
        image_details[name] = {"sha256": digest(candidate[name]), "entry_delta": entry_delta,
                               "guard_sha256": digest(new_map[guard_path]["data"])}

    sums = dict(line.split("  ", 1) for line in candidate["SHA256SUMS.txt"].decode().splitlines())
    if set(sums.values()) != set(payloads):
        raise RuntimeError("internal checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    manifest = json.loads(candidate["UPDATE-MANIFEST.json"])
    repair = manifest.get("first_boot_guard_lifecycle_repair", {})
    if (manifest.get("build_identity", {}).get("build_id") != BUILDER.BUILD_ID
            or manifest.get("publication_authorized") is not False
            or "started once" not in repair.get("correction", "")
            or manifest.get("enabled_partitions") != list(BUILDER.V5.V4.V3.V2.WRITE_TARGETS)
            or manifest.get("whole_user_erase") is not False
            or manifest.get("format_all") is not False
            or manifest.get("automatic_retry") is not False):
        raise RuntimeError("manifest safety or lifecycle contract drifted")
    report = {
        "status": "PASS", "package": str(BUILDER.OUT), "sha256": file_hash(BUILDER.OUT),
        "base_package_sha256": file_hash(BUILDER.V4_PACKAGE),
        "writer_manifest_sha256": file_hash(BUILDER.WRITER_MANIFEST),
        "checks": [
            "only boot/recovery payloads differ from physically exercised V4",
            "single core-class disabled guard starts once after post-fs-data",
            "no guard restart hook or selected-route core-class reset survives",
            "guard bytes, kernels, wrappers, checksums and five-target safety contract pass",
        ],
        "image_details": image_details, "device_accessed": False,
        "physical_test": False, "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
