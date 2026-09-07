#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V1."""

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
WORKSPACE = ROOT.parents[1]
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v1"
PACKAGE = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
EXPECTED_PACKAGE_SHA256 = (
    "96A00E71DE75048F3781E1CA3561D93EE63F70F1C268CAD9A9DABCDCCAA2B4B4"
)
FM_RAW = (WORKSPACE / "MAC support/analysis/official-y2-fm-20260813/"
          "system-fm-3.2.0.raw.img")
FM_STOCK = (WORKSPACE / "MAC support/analysis/official-y2-fm-20260813/"
            "extracted/y2_v3.2.0_FM-20260813")
ACCEPTED_RAW = (WORKSPACE / "agent-worktrees/P18-mac-class-a/"
                "build-intermediates/beta-v2-mac-class-a/system/system.raw.img")
APK = (ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
       f"rockbox-y2-{BUILD_ID}.apk")
REPORT = ROOT / f"build-intermediates/{BUILD_ID}-offline-validation.json"
EXPECTED_MEMBERS = [
    "MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img",
    "logo.bin", "system.img", "UPDATE-MANIFEST.json", "SHA256SUMS.txt",
]
WRITE_TARGETS = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]

builder_spec = importlib.util.spec_from_file_location(
    "v25_builder", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v1.py")
builder = importlib.util.module_from_spec(builder_spec)
assert builder_spec.loader is not None
builder_spec.loader.exec_module(builder)


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def data_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def tree_manifest(root: Path) -> dict[str, tuple]:
    result = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        base_path = Path(base)
        for name in sorted(dirs + files):
            path = base_path / name
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            mode = stat.S_IMODE(info.st_mode)
            if path.is_symlink():
                result[relative] = ("symlink", mode, os.readlink(path))
            elif path.is_file():
                result[relative] = ("file", mode, file_hash(path))
            elif path.is_dir():
                result[relative] = ("directory", mode, "")
    return result


def dump(tool: str, raw: Path, target: str, output: Path) -> bytes:
    subprocess.run([tool, "-R", f"dump {target} {output.name}", str(raw)],
                   cwd=output.parent, check=True, capture_output=True, text=True)
    return output.read_bytes()


def validate() -> dict:
    checks = []
    if file_hash(PACKAGE) != EXPECTED_PACKAGE_SHA256:
        raise RuntimeError("candidate package identity drifted")
    with zipfile.ZipFile(PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("candidate package CRC failure")
        if archive.namelist() != EXPECTED_MEMBERS:
            raise RuntimeError(f"unexpected package inventory: {archive.namelist()}")
        members = {name: archive.read(name) for name in archive.namelist()}
    checks.append("package hash, CRC, inventory and order")
    sums = {}
    for line in members["SHA256SUMS.txt"].decode("ascii").splitlines():
        digest, name = line.split("  ", 1)
        sums[name] = digest.upper()
    if set(sums) != set(EXPECTED_MEMBERS[:6]):
        raise RuntimeError(f"unexpected internal checksum inventory: {sorted(sums)}")
    for name in EXPECTED_MEMBERS[:6]:
        if sums.get(name) != data_hash(members[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    checks.append("internal SHA256SUMS")
    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    if (manifest.get("schema") != 2
            or manifest.get("build_identity", {}).get("build_id") != BUILD_ID
            or set(manifest.get("enabled_partitions", {})) != set(WRITE_TARGETS)
            or manifest.get("publication_authorized") is not False
            or manifest.get("physical_status") != "not tested"):
        raise RuntimeError("manifest safety contract mismatch")
    checks.append("test-only manifest and publication lock")
    scatter = members["MT6582_Android_scatter.txt"].decode("utf-8")
    enabled = []
    for block in re.split(r"\n\s*\n", scatter):
        name = re.search(r"(?m)^\s*partition_name:\s*(\S+)\s*$", block)
        active = re.search(r"(?m)^\s*is_download:\s*(true|false)\s*$", block)
        if name and active and active.group(1) == "true":
            enabled.append(name.group(1).upper())
    if enabled != WRITE_TARGETS:
        raise RuntimeError(f"scatter write scope mismatch: {enabled}")
    if any(name in members for name in (
            "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2",
            "secro.img", "cache.img", "userdata.img")):
        raise RuntimeError("protected or stateful payload entered package")
    checks.append("five-target Download Only scope; protected payloads absent")
    if getattr(builder, "USE_ACCEPTED_BETA_V2_BOOT_PRESENTATION", False):
        with zipfile.ZipFile(builder.BETA_V2) as accepted_beta:
            expected_lk = accepted_beta.read("lk.bin")
            expected_logo = accepted_beta.read("logo.bin")
        presentation_label = "accepted Beta V2 LK and logo"
    else:
        expected_lk = (FM_STOCK / "lk.bin").read_bytes()
        expected_logo = (FM_STOCK / "logo.bin").read_bytes()
        presentation_label = "official FM Stock LK and logo"
    if members["lk.bin"] != expected_lk or members["logo.bin"] != expected_logo:
        raise RuntimeError("selected LK/logo presentation bytes drifted")
    checks.append(presentation_label)
    expected_boot, _ = builder.merge_beta_ramdisk(
        "boot.img", (builder.STOCK_317 / "boot.img").read_bytes(),
        builder.zipfile.ZipFile(builder.BETA_V2).read("boot.img"),
        (FM_STOCK / "boot.img").read_bytes())
    expected_recovery, _ = builder.merge_beta_ramdisk(
        "recovery.img", (builder.STOCK_317 / "recovery.img").read_bytes(),
        builder.zipfile.ZipFile(builder.BETA_V2).read("recovery.img"),
        (FM_STOCK / "recovery.img").read_bytes())
    if members["boot.img"] != expected_boot or members["recovery.img"] != expected_recovery:
        raise RuntimeError("boot/recovery three-way merge is not reproducible")
    checks.append("FM 3.2 kernels plus exact accepted Beta V2 ramdisk delta")
    simg2img = builder.command("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs = builder.command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = builder.command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-v25-validate-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(members["system.img"])
        subprocess.run([simg2img, str(sparse), str(raw)], check=True)
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], capture_output=True,
                              text=True)
        if fsck.returncode not in (0, 1) or "Pass 5" not in fsck.stdout:
            raise RuntimeError("candidate filesystem did not pass e2fsck")
        apk_bytes = dump(debugfs, raw, "/app/Rockbox.apk", temp / "Rockbox.apk")
        if apk_bytes != APK.read_bytes():
            raise RuntimeError("embedded Rockbox APK mismatch")
        with zipfile.ZipFile(temp / "Rockbox.apk") as apk_zip:
            dex = apk_zip.read("classes.dex")
        for token in (BUILD_ID.encode(), b"FMRadioBroker", b"fm_request",
                      b"FMMainActivity"):
            if token not in dex:
                raise RuntimeError(f"compiled FM token absent: {token!r}")
        for token in (b"Y2FMAudioBridge", b"switchAntenna", b"STREAM_FM",
                      b"com.mediatek.FMRadio"):
            if token in dex:
                raise RuntimeError(f"obsolete FM workaround present: {token!r}")
        broker = dump(debugfs, raw, "/etc/y2_boot_route_broker.sh",
                      temp / "broker.sh")
        subprocess.run(["bash", "-n", str(temp / "broker.sh")], check=True)
        for token in (b"FM_REQUEST_URI", b"FMMainActivity",
                      b"com.mediatek.fm.STOP_FM", b"process_fm_request"):
            if token not in broker:
                raise RuntimeError(f"system FM broker token absent: {token!r}")
        for token in (b"switchAntenna", b"STREAM_FM", b"mmkv",
                      b"Y2FMAudioBridge"):
            if token in broker:
                raise RuntimeError(f"obsolete broker workaround present: {token!r}")
        fm_tree = temp / "fm"
        v25_tree = temp / "v25"
        fm_tree.mkdir()
        v25_tree.mkdir()
        subprocess.run([debugfs, "-R", "rdump / fm", str(FM_RAW)], cwd=temp,
                       check=True, capture_output=True, text=True)
        subprocess.run([debugfs, "-R", "rdump / v25", str(raw)], cwd=temp,
                       check=True, capture_output=True, text=True)
        fm_manifest = tree_manifest(fm_tree)
        v25_manifest = tree_manifest(v25_tree)
        delta = sorted(
            name for name in set(fm_manifest) | set(v25_manifest)
            if fm_manifest.get(name) != v25_manifest.get(name)
        )
        expected_delta = sorted(path.lstrip("/") for path in builder.SYSTEM_OVERLAY)
        if delta != expected_delta:
            raise RuntimeError(f"unexpected FM system filesystem delta: {delta}")
    checks.append("filesystem passes and delta is exactly the declared Rockbox overlay")
    checks.append("signed Stock FM APK/launcher/audio HAL remain byte-exact")
    checks.append("clean FM broker syntax and compiled APK contract")
    report = {
        "status": "PASS_OFFLINE_READY_FOR_PHYSICAL_TEST",
        "package": str(PACKAGE),
        "package_sha256": EXPECTED_PACKAGE_SHA256,
        "checks": checks,
        "write_targets": WRITE_TARGETS,
        "physical_tested": False,
        "publication_authorized": False,
        "device_accessed": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
