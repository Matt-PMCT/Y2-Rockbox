#!/usr/bin/env python3
"""Fail-closed offline validation for reset RC1."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc1.py"
SPEC = importlib.util.spec_from_file_location("reset_rc1_builder", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)

PACKAGE = BUILDER.OUT
EXPECTED_PACKAGE_SHA256 = "580f10547b86aa0baa334c5b6e76a799c75eb41800c2dd4d4d7350f2df1d01e4"
EXPECTED_SYSTEM_SPARSE_SHA256 = "6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098"
EXPECTED_SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
EXPECTED_SCATTER_SHA256 = "dc2f0769ed4697fe16846fab092a2d7fd91f6ea117957c9ec4b8ef5eca83e658"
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


def image_entries(image: bytes) -> tuple[dict, bytes, dict[str, dict]]:
    parts, mtk, entries = BUILDER.RC0.V2.BASE.parse_ramdisk(image)
    return parts, mtk, {entry["name"]: entry for entry in entries}


def main() -> None:
    checks: list[str] = []
    if file_hash(PACKAGE) != EXPECTED_PACKAGE_SHA256:
        raise RuntimeError("reset RC1 package identity drifted")
    if file_hash(BUILDER.BASE_PACKAGE) != BUILDER.BASE_PACKAGE_SHA256:
        raise RuntimeError("fully read-back RC0 base drifted")
    expected_order = [
        *BUILDER.RC0.V2.PACKAGE_MEMBERS, "UPDATE-MANIFEST.json", "SHA256SUMS.txt",
    ]
    with zipfile.ZipFile(PACKAGE) as candidate_archive, \
            zipfile.ZipFile(BUILDER.BASE_PACKAGE) as base_archive:
        if candidate_archive.testzip() is not None:
            raise RuntimeError("candidate ZIP CRC failed")
        if candidate_archive.namelist() != expected_order:
            raise RuntimeError("candidate member inventory/order drifted")
        candidate = {name: candidate_archive.read(name)
                     for name in candidate_archive.namelist()}
        base = {name: base_archive.read(name) for name in base_archive.namelist()}
    checks.append("pinned RC0/RC1 identities, ZIP CRC and deterministic inventory")

    sums = dict(line.split("  ", 1) for line in
                candidate["SHA256SUMS.txt"].decode("ascii").splitlines())
    if set(sums.values()) != set(BUILDER.RC0.V2.PACKAGE_MEMBERS):
        raise RuntimeError("internal checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    checks.append("internal SHA-256 manifest")

    payload_delta = sorted(name for name in BUILDER.RC0.V2.PACKAGE_MEMBERS
                           if candidate[name] != base[name])
    if payload_delta != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected RC0 delta: {payload_delta}")
    for name in ("MT6582_Android_scatter.txt", "lk.bin", "logo.bin", "system.img"):
        if candidate[name] != base[name]:
            raise RuntimeError(f"preserved payload drifted: {name}")
    if digest(candidate["system.img"]) != EXPECTED_SYSTEM_SPARSE_SHA256:
        raise RuntimeError("Stock 3.2 sparse system drifted")
    if digest(candidate["MT6582_Android_scatter.txt"]) != EXPECTED_SCATTER_SHA256:
        raise RuntimeError("scatter identity drifted")
    checks.append("RC0 LK/logo/Stock 3.2 system/scatter preserved exactly")

    scatter = candidate["MT6582_Android_scatter.txt"].decode("utf-8")
    enabled = []
    for block in re.split(r"(?m)^- partition_index:", scatter)[1:]:
        name = re.search(r"(?m)^\s*partition_name:\s*(\S+)\s*$", block)
        active = re.search(r"(?m)^\s*is_download:\s*(true|false)\s*$", block)
        if name and active and active.group(1) == "true":
            enabled.append(name.group(1).upper())
    if enabled != list(BUILDER.RC0.V2.WRITE_TARGETS):
        raise RuntimeError(f"write scope drifted: {enabled}")
    forbidden = {"MBR", "EBR1", "EBR2", "cache.img", "userdata.img",
                 "preloader_eastaeon82_wet_kk.bin", "secro.img"}
    if forbidden.intersection(candidate):
        raise RuntimeError("stateful/protected image entered candidate")
    checks.append("exact five-target state-preserving update scope")

    _, _, boot_map = image_entries(candidate["boot.img"])
    route = boot_map[BUILDER.ROUTE_SCRIPT]["data"]
    guard = boot_map[BUILDER.GUARD_SCRIPT]["data"]
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc1-syntax-") as temp_name:
        temp = Path(temp_name)
        for name, data in (("route.sh", route), ("guard.sh", guard)):
            path = temp / name
            path.write_bytes(data)
            subprocess.run(["/bin/sh", "-n", str(path)], check=True)

    required_route = (
        b"sys.boot_completed", b"pre_dispatch_rockbox_policy=unchanged",
        b'deferred_finish >> "$LOG" 2>&1 &',
        b'pm disable "$STOCK_BOOT"', b'am force-stop "$STOCK_PACKAGE"',
        b'pm disable "$STOCK_SD"', b'pm disable "$STOCK_PLAY"',
        b'pm disable "$STOCK_HOME"', b'pm disable "$STOCK_MAIN"',
    )
    if any(token not in route for token in required_route):
        raise RuntimeError("hidden-Stock cleanup contract incomplete")
    if (b"post_dispatch_stock_process=preserved" in route
            or route.count(b'am force-stop "$STOCK_PACKAGE"') != 1
            or route.count(b'deferred_finish >> "$LOG" 2>&1 &') != 1
            or b"kill -9" in route):
        raise RuntimeError("cleanup scope is not one-shot and narrow")
    if (b"GLOBAL_FAIL_OPEN_SECONDS" not in guard
            or b"global-monotonic-hard-bound" not in guard
            or b"rockbox-complete-final-title-direct-record" not in guard
            or any(token in guard for token in
                   (b"StateBarService", b"kill -9", b"settings-overlay", b"mCurrentFocus"))):
        raise RuntimeError("guard contract drifted")
    checks.append("shell syntax and one-shot accepted Beta V2 hidden-Stock cleanup")

    image_details = {}
    for name in ("boot.img", "recovery.img"):
        base_parts, base_mtk, base_map = image_entries(base[name])
        new_parts, new_mtk, new_map = image_entries(candidate[name])
        entry_delta = sorted(path for path in set(base_map) | set(new_map)
                             if path not in base_map or path not in new_map
                             or entry_contract(base_map[path]) != entry_contract(new_map[path]))
        if entry_delta != [BUILDER.ROUTE_SCRIPT, BUILDER.GUARD_SCRIPT]:
            raise RuntimeError(f"{name} ramdisk scope drifted: {entry_delta}")
        if (new_map[BUILDER.ROUTE_SCRIPT]["data"] != route
                or new_map[BUILDER.GUARD_SCRIPT]["data"] != guard):
            raise RuntimeError(f"{name} script bytes differ from boot image")
        if (new_parts["kernel"] != base_parts["kernel"]
                or new_parts["second"] != base_parts["second"]
                or new_parts["dt"] != base_parts["dt"]
                or new_mtk[:4] != base_mtk[:4] or new_mtk[8:] != base_mtk[8:]):
            raise RuntimeError(f"{name} non-ramdisk fields drifted")
        image_details[name] = {"sha256": digest(candidate[name]),
                               "entry_delta": entry_delta,
                               "kernel_unchanged": True}
    checks.append("boot/recovery exact two-script delta; kernels/wrappers preserved")

    manifest = json.loads(candidate["UPDATE-MANIFEST.json"])
    reset = manifest.get("reset_rc1", {})
    if (manifest.get("enabled_partitions") != list(BUILDER.RC0.V2.WRITE_TARGETS)
            or manifest.get("publication_authorized") is not False
            or manifest.get("whole_user_erase") is not False
            or manifest.get("format_all") is not False
            or manifest.get("automatic_retry") is not False
            or reset.get("hidden_stock_cleanup_after_title") is not True
            or reset.get("stock_route_reenables_components_before_launch") is not True
            or reset.get("continuous_process_kill_loop") is not False
            or reset.get("excluded_lineage") != "V9 through V21"):
        raise RuntimeError("manifest safety/RC1 contract drifted")
    checks.append("test-only lock and RC1 safety metadata")

    simg2img = BUILDER.RC0.V2.BASE.command("simg2img", "/opt/homebrew/bin/simg2img")
    e2fsck = BUILDER.RC0.V2.BASE.command(
        "e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc1-system-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run([simg2img, str(sparse), str(raw)], check=True)
        if file_hash(raw) != EXPECTED_SYSTEM_RAW_SHA256:
            raise RuntimeError("decoded Stock 3.2 identity drifted")
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                              capture_output=True)
        if fsck.returncode not in (0, 1) or "Pass 5" not in fsck.stdout:
            raise RuntimeError(f"Stock 3.2 filesystem check failed: {fsck.stdout}")
    checks.append("decoded Stock 3.2 identity and read-only filesystem check")

    report = {
        "status": "PASS", "package": str(PACKAGE),
        "sha256": file_hash(PACKAGE), "base_sha256": file_hash(BUILDER.BASE_PACKAGE),
        "checks": checks, "image_details": image_details,
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
