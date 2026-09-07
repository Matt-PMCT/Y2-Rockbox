#!/usr/bin/env python3
"""Fail-closed offline validation for the isolated V2 + Stock 3.2.0 stage."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v2.py"
SPEC = importlib.util.spec_from_file_location("stage1_builder", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)

PACKAGE = BUILDER.OUT
REPORT = BUILDER.WORK / "offline-validation.json"
EXPECTED_PACKAGE_SHA256 = (
    "f3b64cafa50b14e6e63090974738ee8f66f0d060c1d9cb0fff2b4ee67a5cc1f5"
)
EXPECTED_MEMBERS = [
    *BUILDER.PACKAGE_MEMBERS, "UPDATE-MANIFEST.json", "SHA256SUMS.txt",
]


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def data_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def tree_manifest(root: Path) -> dict[str, tuple[str, int, str]]:
    result: dict[str, tuple[str, int, str]] = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        base_path = Path(base)
        for name in sorted(dirs + files):
            path = base_path / name
            relative = path.relative_to(root).as_posix()
            mode = stat.S_IMODE(path.lstat().st_mode)
            if path.is_symlink():
                result[relative] = ("symlink", mode, os.readlink(path))
            elif path.is_file():
                result[relative] = ("file", mode, file_hash(path))
            else:
                result[relative] = ("directory", mode, "")
    return result


def main() -> None:
    checks: list[str] = []
    if EXPECTED_PACKAGE_SHA256 == "TO_BE_PINNED":
        raise RuntimeError("validator package hash has not been pinned")
    if file_hash(PACKAGE) != EXPECTED_PACKAGE_SHA256:
        raise RuntimeError("candidate package identity drifted")
    with zipfile.ZipFile(PACKAGE) as archive:
        if archive.testzip() is not None or archive.namelist() != EXPECTED_MEMBERS:
            raise RuntimeError("package CRC, inventory, or order mismatch")
        members = {name: archive.read(name) for name in archive.namelist()}
    checks.append("pinned package hash, CRC, inventory and order")

    sums = {}
    for line in members["SHA256SUMS.txt"].decode("ascii").splitlines():
        digest, name = line.split("  ", 1)
        sums[name] = digest
    if set(sums) != set(BUILDER.PACKAGE_MEMBERS):
        raise RuntimeError("internal checksum inventory mismatch")
    for name in BUILDER.PACKAGE_MEMBERS:
        if sums[name] != data_hash(members[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    checks.append("internal payload checksums")

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    gate = manifest.get("safety_gate_acknowledgement", {})
    if (
        manifest.get("schema") != 2
        or manifest.get("build_identity", {}).get("build_id") != BUILDER.BUILD_ID
        or manifest.get("build_identity", {}).get("rockbox_commit") != BUILDER.EXPECTED_ROCKBOX
        or manifest.get("enabled_partitions") != list(BUILDER.WRITE_TARGETS)
        or manifest.get("physical_status") != "not tested"
        or manifest.get("publication_authorized") is not False
        or gate.get("commit") != BUILDER.SAFETY_GATE_COMMIT
        or gate.get("sha256") != BUILDER.SAFETY_GATE_SHA256
    ):
        raise RuntimeError("manifest or safety-gate contract mismatch")
    checks.append("test-only manifest, safety gate and publication lock")

    scatter = members["MT6582_Android_scatter.txt"].decode("utf-8")
    enabled = []
    for block in re.split(r"\n\s*\n", scatter):
        name = re.search(r"(?m)^\s*partition_name:\s*(\S+)\s*$", block)
        active = re.search(r"(?m)^\s*is_download:\s*(true|false)\s*$", block)
        if name and active and active.group(1) == "true":
            enabled.append(name.group(1).upper())
    if enabled != list(BUILDER.WRITE_TARGETS):
        raise RuntimeError(f"scatter write scope mismatch: {enabled}")
    forbidden = {
        "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2",
        "secro.img", "cache.img", "userdata.img",
    }
    if forbidden.intersection(members):
        raise RuntimeError("protected/stateful payload entered package")
    checks.append("five-target state-preserving scope; protected payloads absent")

    with zipfile.ZipFile(BUILDER.BETA_V2) as accepted:
        for name in ("lk.bin", "boot.img", "recovery.img", "logo.bin"):
            if members[name] != accepted.read(name):
                raise RuntimeError(f"accepted Beta V2 component drifted: {name}")
    checks.append("LK, boot, recovery and logo are byte-exact accepted Beta V2")

    simg2img = BUILDER.BASE.command("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs = BUILDER.BASE.command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = BUILDER.BASE.command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-v25-stage1-validate-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(members["system.img"])
        subprocess.run([simg2img, str(sparse), str(raw)], check=True)
        if file_hash(raw) != manifest["image_contract"]["system_decoded_sha256"]:
            raise RuntimeError("decoded system hash mismatch")
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                              capture_output=True)
        if fsck.returncode not in (0, 1) or "Pass 5" not in fsck.stdout:
            raise RuntimeError("candidate filesystem validation failed")

        apk = temp / "Rockbox.apk"
        subprocess.run([debugfs, "-R", f"dump /app/Rockbox.apk {apk}", str(raw)],
                       check=True, capture_output=True, text=True)
        if file_hash(apk) != BUILDER.ACCEPTED_APK_SHA256:
            raise RuntimeError("embedded accepted Beta V2 APK drifted")
        with zipfile.ZipFile(apk) as archive:
            dex = archive.read("classes.dex")
        for token in (b"FMRadioBroker", b"fm_request", b"com.mediatek.fm.STOP_FM"):
            if token in dex:
                raise RuntimeError(f"new FM integration leaked into Stage 1: {token!r}")

        accepted_tree = temp / "accepted"
        candidate_tree = temp / "candidate"
        accepted_tree.mkdir()
        candidate_tree.mkdir()
        subprocess.run([debugfs, "-R", "rdump / accepted", str(BUILDER.FM_RAW)],
                       cwd=temp, check=True, capture_output=True, text=True)
        subprocess.run([debugfs, "-R", "rdump / candidate", str(raw)],
                       cwd=temp, check=True, capture_output=True, text=True)
        stock = tree_manifest(accepted_tree)
        candidate = tree_manifest(candidate_tree)
        delta = sorted(
            name for name in set(stock) | set(candidate)
            if stock.get(name) != candidate.get(name)
        )
        expected_delta = sorted(path.lstrip("/") for path in BUILDER.SYSTEM_OVERLAY)
        if delta != expected_delta:
            raise RuntimeError(f"unexpected Stock 3.2.0 filesystem delta: {delta}")
    checks.append("filesystem healthy; Stock 3.2.0 differs only by accepted V2 overlay")
    checks.append("accepted V2 APK/logger retained; new V2.5 FM integration absent")

    report = {
        "status": "PASS_OFFLINE_READY_FOR_GUARDED_PHYSICAL_TEST",
        "package": str(PACKAGE),
        "package_sha256": EXPECTED_PACKAGE_SHA256,
        "checks": checks,
        "write_targets": list(BUILDER.WRITE_TARGETS),
        "sd_log_export": "accepted y2_p14_v8_presentation_latest.txt exporter",
        "device_accessed": False,
        "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
