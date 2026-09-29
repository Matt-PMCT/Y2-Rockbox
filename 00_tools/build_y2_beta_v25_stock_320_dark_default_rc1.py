#!/usr/bin/env python3
"""Build the RC6-qualified V2.5 payload with a dark clean-install default."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
BUILD_ID = "beta-v2.5-stock-3.2.0-dark-default-rc1"
BASE = WORKSPACE / "V2.5/archive/pre-dark-default-e704/Y2-v2.5-MAC.zip"
BASE_SHA256 = "e704f01b6fc9c6a7f6fcb555308a6c889affee9d1e0b0c8cc01277af2c75e3c4"
APK = ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/rockbox-y2-{BUILD_ID}.apk"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
REPORT = WORK / "build-report.json"
FS_TIMESTAMP = "1787814000"
PAYLOAD_MEMBERS = ("MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img", "logo.bin", "system.img")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def command(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    path = Path(fallback)
    if path.is_file():
        return str(path)
    raise RuntimeError(f"missing command: {name}")


def run(args: list[str], *, cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True, check=True)


def debugfs_mutate(debugfs: str, raw: Path, request: str, env: dict[str, str]) -> None:
    run([debugfs, "-w", "-R", request, str(raw)], cwd=WORK, env=env)


def debugfs_dump(debugfs: str, raw: Path, source: str, destination: Path) -> None:
    run([debugfs, "-R", f"dump {source} {destination.name}", str(raw)], cwd=WORK)


def patch_system(source_sparse: bytes) -> tuple[bytes, dict[str, object]]:
    base_sparse = WORK / "system.v18.img"
    raw = WORK / "system.raw.img"
    sparse_fill = WORK / "system.fill.img"
    sparse = WORK / "system.img"
    base_sparse.write_bytes(source_sparse)
    simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
    img2simg = command("img2simg", "/opt/homebrew/bin/img2simg")
    debugfs = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    run([simg2img, str(base_sparse), str(raw)], cwd=WORK)
    before_raw_sha = file_hash(raw)
    with zipfile.ZipFile(APK) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("dark-default APK CRC failed")
        native = archive.read("lib/armeabi/librockbox.so")
    apk_copy = WORK / "Rockbox.dark-default-rc1.apk"
    native_copy = WORK / "librockbox.dark-default-rc1.so"
    apk_copy.write_bytes(APK.read_bytes())
    native_copy.write_bytes(native)
    system_context = WORK / "system-file.selinux"
    system_context.write_bytes(b"u:object_r:system_file:s0\0")
    env = dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP)
    replacements = (
        ("/app/Rockbox.apk", apk_copy, "0644"),
        ("/lib/librockbox.so", native_copy, "0644"),
    )
    readbacks: dict[str, str] = {}
    for target, source, mode in replacements:
        debugfs_mutate(debugfs, raw, f"rm {target}", env)
        debugfs_mutate(debugfs, raw, f"write {source.name} {target}", env)
        debugfs_mutate(debugfs, raw, f"sif {target} mode 010{mode}", env)
        debugfs_mutate(debugfs, raw, f"ea_set -f {system_context.name} {target} security.selinux", env)
        dumped = WORK / (target.strip("/").replace("/", "-") + ".readback")
        debugfs_dump(debugfs, raw, target, dumped)
        if dumped.read_bytes() != source.read_bytes():
            raise RuntimeError(f"dark-default system readback differs: {target}")
        stat = run([debugfs, "-R", f"stat {target}", str(raw)], cwd=WORK).stdout
        xattr = run([debugfs, "-R", f"ea_list {target}", str(raw)], cwd=WORK).stdout
        if f"Mode:  {mode}" not in stat or "u:object_r:system_file:s0" not in xattr:
            raise RuntimeError(f"dark-default mode/context differs: {target}")
        readbacks[target] = file_hash(dumped)
    check = subprocess.run([e2fsck, "-fn", str(raw)], cwd=WORK, env=env, text=True, capture_output=True)
    check_text = check.stdout + check.stderr
    (WORK / "e2fsck.txt").write_text(check_text)
    if check.returncode not in (0, 1) or any(word in check_text.lower() for word in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("dark-default system filesystem validation failed")
    run([img2simg, str(raw), str(sparse_fill)], cwd=WORK)
    rewrite = run(["python3", str(ROOT / "00_tools/y2_sparse_compat.py"), str(sparse_fill), "--rewrite-no-fill", str(sparse)], cwd=WORK)
    (WORK / "sparse-rewrite.txt").write_text(rewrite.stdout)
    report = {
        "base_sparse_sha256": digest(source_sparse),
        "base_raw_sha256": before_raw_sha,
        "output_sparse_sha256": file_hash(sparse),
        "output_raw_sha256": file_hash(raw),
        "output_raw_bytes": raw.stat().st_size,
        "apk_sha256": file_hash(APK),
        "native_sha256": digest(native),
        "payload_readback_sha256": readbacks,
        "changed_files": ["/app/Rockbox.apk", "/lib/librockbox.so"],
        "fsck": "read-only passes 1-5",
    }
    return sparse.read_bytes(), report


def main() -> None:
    if file_hash(BASE) != BASE_SHA256:
        raise RuntimeError("frozen qualified package drifted")
    if not APK.is_file():
        raise RuntimeError("fresh dark-default Android payload missing")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("qualified package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
        infos = {info.filename: info for info in archive.infolist()}
    original = dict(members)
    members["system.img"], system = patch_system(members["system.img"])
    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "QUALIFICATION CANDIDATE - NOT FOR PUBLICATION"
    manifest["publication_authorized"] = False
    manifest["physical_evidence"]["status"] = "pending dark-default focused retest"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": BASE_SHA256,
        "stage": "dark-default-focused-retest",
    })
    manifest["dark_default_rc1"] = {
        "reason": "make clean-install presentation identical on macOS and Windows",
        "repair": "RockboxService missing-config default selects MacClassic-Dark and its black backdrop",
        "config_version_changed": False,
        "existing_user_config_overwritten": False,
        "boot_route_changed": False,
        "partition_layout_changed": False,
        "changed_system_files": system["changed_files"],
        "source_delta": {
            "android/src/org/rockbox/RockboxService.java": {
                "clean_install_theme": "MacClassic-Dark",
                "backdrop": "MacClassic480-Dark.bmp",
                "colors": "white on black",
            },
            "android/AndroidManifest.xml": {"version_code": 137, "version_name": f"1.0-{BUILD_ID}"},
            "android/src/org/rockbox/Y2Marker.java": {"build_version": BUILD_ID},
        },
    }
    manifest["image_contract"] = {
        "system_decoded_sha256": system["output_raw_sha256"],
        "system_decoded_size": system["output_raw_bytes"],
        "system_format": "Android sparse without FILL chunks",
        "system_sparse_sha256": system["output_sparse_sha256"],
    }
    manifest["qualified_base_delta"] = {
        "changed_partitions": ["ANDROID"],
        "changed_system_files": ["/app/Rockbox.apk", "/lib/librockbox.so"],
        "unchanged_partitions": ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO"],
    }
    for name in PAYLOAD_MEMBERS:
        manifest["files"][name] = {"size": len(members[name]), "sha256": digest(members[name])}
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(f"{digest(members[name])}  {name}\n" for name in sorted(PAYLOAD_MEMBERS)).encode("ascii")
    changed = sorted(name for name in PAYLOAD_MEMBERS if members[name] != original[name])
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected dark-default payload delta: {changed}")
    ordered = PAYLOAD_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            old = infos[name]
            info = zipfile.ZipInfo(name, old.date_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = old.external_attr
            info.internal_attr = old.internal_attr
            info.create_system = old.create_system
            archive.writestr(info, members[name], compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("dark-default package CRC failed")
        inventory = [{"name": info.filename, "size": info.file_size, "sha256": digest(archive.read(info))} for info in archive.infolist()]
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    WRITER_MANIFEST.write_text(json.dumps({"output": {"sha256": file_hash(OUT), "member_count": len(inventory)}, "members": inventory}, indent=2, sort_keys=True) + "\n")
    report = {
        "status": "TEST_ONLY_NOT_FOR_PUBLICATION",
        "package": str(OUT), "bytes": OUT.stat().st_size, "sha256": file_hash(OUT),
        "base_package_sha256": BASE_SHA256, "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST), "changed_payloads": changed,
        "system": system, "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
