#!/usr/bin/env python3
"""Fail-closed offline validation of the Stock 3.2 broker-environment repair."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v4.py"
SPEC = importlib.util.spec_from_file_location("stage1_v4", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)
REPORT = BUILDER.WORK / "offline-validation.json"
EXPECTED_SYSTEM_SHA256 = "6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098"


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
    checks: list[str] = []
    guard = BUILDER.repaired_guard()
    with tempfile.NamedTemporaryFile(suffix=".sh") as script:
        script.write(guard)
        script.flush()
        subprocess.run(["/bin/sh", "-n", script.name], check=True)
    required = [
        b"stage1-v4-broker-classpath",
        b'BROKER_BOOTCLASSPATH="${Y2_TEST_BROKER_BOOTCLASSPATH:-',
        b'BOOTCLASSPATH="$BROKER_BOOTCLASSPATH" "$SYSTEM_SHELL" "$BROKER_HELPER" ready',
        b'BOOTCLASSPATH="$BROKER_BOOTCLASSPATH" "$SYSTEM_SHELL" "$BROKER_HELPER" poll',
    ]
    if any(token not in guard for token in required):
        raise RuntimeError("V4 guard repair contract is incomplete")
    if guard.count(b'BOOTCLASSPATH="$BROKER_BOOTCLASSPATH"') != 2:
        raise RuntimeError("V4 must bind exactly the ready and poll broker children")
    if BUILDER.STOCK_320_BOOTCLASSPATH.encode() not in guard:
        raise RuntimeError("exact Stock 3.2 boot classpath is absent")
    debugfs = Path("/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    system_raw = (
        ROOT / "build-intermediates/beta-v2.5-stock-3.2.0-baseline-v2/system/system.raw.img"
    )
    for device_path in BUILDER.STOCK_320_BOOTCLASSPATH.split(":"):
        image_path = device_path.removeprefix("/system")
        result = subprocess.run(
            [str(debugfs), "-R", f"stat {image_path}", str(system_raw)],
            capture_output=True, text=True,
        )
        if result.returncode != 0 or "File not found" in result.stderr:
            raise RuntimeError(f"Stock 3.2 classpath member is absent: {device_path}")
    checks.append(
        "shell syntax, exact ready/poll Stock 3.2 BOOTCLASSPATH binding, and all 20 jars present"
    )

    if file_hash(BUILDER.V3_PACKAGE) != BUILDER.V3_PACKAGE_SHA256:
        raise RuntimeError("frozen physical V3 base drifted")
    with zipfile.ZipFile(BUILDER.OUT) as candidate_archive, \
            zipfile.ZipFile(BUILDER.V3_PACKAGE) as base_archive:
        if candidate_archive.testzip() is not None:
            raise RuntimeError("candidate CRC failed")
        candidate = {name: candidate_archive.read(name)
                     for name in candidate_archive.namelist()}
        base = {name: base_archive.read(name) for name in base_archive.namelist()}
        if candidate_archive.namelist() != base_archive.namelist():
            raise RuntimeError("candidate inventory or order drifted")
    payloads = BUILDER.V3.V2.PACKAGE_MEMBERS
    delta = sorted(name for name in payloads if candidate[name] != base[name])
    if delta != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V4 payload delta: {delta}")
    for name in ("lk.bin", "logo.bin", "system.img", "MT6582_Android_scatter.txt"):
        if candidate[name] != base[name]:
            raise RuntimeError(f"preserved payload drifted: {name}")
    if digest(candidate["system.img"]) != EXPECTED_SYSTEM_SHA256:
        raise RuntimeError("accepted Beta V2 + Stock 3.2 system image drifted")
    checks.append("only boot/recovery changed; system, LK, logo and scatter remain exact V3")

    image_details = {}
    for name in ("boot.img", "recovery.img"):
        base_parts, base_mtk, base_entries = BUILDER.V3.ramdisk(base[name])
        new_parts, new_mtk, new_entries = BUILDER.V3.ramdisk(candidate[name])
        base_map = {entry["name"]: entry for entry in base_entries}
        new_map = {entry["name"]: entry for entry in new_entries}
        entry_delta = sorted(path for path in set(base_map) | set(new_map)
                             if path not in base_map or path not in new_map
                             or entry_contract(base_map[path]) != entry_contract(new_map[path]))
        if entry_delta != [BUILDER.GUARD_SCRIPT]:
            raise RuntimeError(f"{name} ramdisk scope drifted: {entry_delta}")
        if new_map[BUILDER.GUARD_SCRIPT]["data"] != guard:
            raise RuntimeError(f"{name} does not embed exact repaired guard")
        if (new_parts["kernel"] != base_parts["kernel"]
                or new_parts["second"] != base_parts["second"]
                or new_parts["dt"] != base_parts["dt"]
                or new_mtk[:4] != base_mtk[:4] or new_mtk[8:] != base_mtk[8:]):
            raise RuntimeError(f"{name} non-ramdisk fields drifted")
        image_details[name] = {"sha256": digest(candidate[name]),
                               "guard_sha256": digest(guard),
                               "entry_delta": entry_delta}
    checks.append("boot/recovery exact one-file ramdisk delta; kernels and wrappers preserved")

    sums = dict(line.split("  ", 1) for line in
                candidate["SHA256SUMS.txt"].decode("ascii").splitlines())
    if set(sums.values()) != set(payloads):
        raise RuntimeError("internal checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    manifest = json.loads(candidate["UPDATE-MANIFEST.json"])
    repair = manifest.get("broker_environment_repair", {})
    if (manifest.get("build_identity", {}).get("build_id") != BUILDER.BUILD_ID
            or manifest.get("publication_authorized") is not False
            or repair.get("bootclasspath") != BUILDER.STOCK_320_BOOTCLASSPATH
            or repair.get("guard_sha256") != digest(guard)
            or manifest.get("enabled_partitions") != list(BUILDER.V3.V2.WRITE_TARGETS)
            or manifest.get("whole_user_erase") is not False
            or manifest.get("format_all") is not False
            or manifest.get("automatic_retry") is not False):
        raise RuntimeError("manifest safety or repair contract drifted")
    checks.append("checksums, five-target state-preserving safety and publication lock")

    report = {
        "status": "PASS", "package": str(BUILDER.OUT),
        "sha256": file_hash(BUILDER.OUT),
        "base_package_sha256": file_hash(BUILDER.V3_PACKAGE),
        "writer_manifest_sha256": file_hash(BUILDER.WRITER_MANIFEST),
        "guard_sha256": digest(guard), "checks": checks,
        "image_details": image_details, "device_accessed": False,
        "physical_tested": False, "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
