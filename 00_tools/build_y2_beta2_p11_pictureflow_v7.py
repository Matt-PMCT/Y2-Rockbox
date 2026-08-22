#!/usr/bin/env python3
"""Build P11 PictureFlow V7 from the exact accepted Integrity V3 package."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-integrity-v3-test.zip"
BASE_SHA256 = "0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C"
BASELINE_LOCK = ROOT / "config/y2-beta2-current-accepted-baseline.json"
APK_DIR = WORK / "rockbox-android-y2-beta2-pictureflow-v7"
APK = APK_DIR / "rockbox-y2-beta2-pictureflow-v7.apk"
FULL = APK_DIR / "rockbox-y2-beta2-pictureflow-v7-full.zip"
OUT_DIR = WORK / "beta2-p11-pictureflow-v7-system"
STEM = "beta2-p11-pictureflow-v7-integrity"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
ZIP_TIMESTAMP = (2026, 8, 22, 2, 0, 0)
FS_TIMESTAMP = "1787306400"
ACCEPTED_MAIN = "496810fb3d1c7392ab2eb10fc85f221ba08fb7f6"
ACCEPTED_IMPLEMENTATION = "66175e47de63d2ed047629e3ddc92976bb17a1eb"
ACCEPTED_SUBMODULE = "fc7e0796b52a850b0672b15185dfed9980375c85"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def command_path(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidate = Path(fallback)
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError(f"required command is unavailable: {name}")


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("P11 PictureFlow V7 package failed CRC")


def build_system(base_sparse: bytes) -> dict[str, object]:
    if OUT_DIR.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe P11 system output path: {OUT_DIR}")
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    sparse_base = OUT_DIR / "system.base.img"
    raw = OUT_DIR / "system.raw.img"
    sparse_fill = OUT_DIR / "system.fill.img"
    sparse = OUT_DIR / "system.img"
    apk_copy = OUT_DIR / "Rockbox.pictureflow-v7.apk"
    resource_copy = OUT_DIR / "libmisc.pictureflow-v7.so"
    sparse_base.write_bytes(base_sparse)
    shutil.copyfile(APK, apk_copy)
    resource_copy.write_bytes(FULL.read_bytes())

    simg2img = command_path("simg2img", "/opt/homebrew/bin/simg2img")
    img2simg = command_path("img2simg", "/opt/homebrew/bin/img2simg")
    debugfs = command_path("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command_path("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    subprocess.run([simg2img, str(sparse_base), str(raw)], check=True,
                   text=True, capture_output=True)
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP)

    for request in (
            "rm /app/Rockbox.apk",
            f"write {apk_copy.name} /app/Rockbox.apk",
            "sif /app/Rockbox.apk mode 0100644",
            "rm /lib/libmisc.so",
            f"write {resource_copy.name} /lib/libmisc.so",
            "sif /lib/libmisc.so mode 0100644"):
        subprocess.run([debugfs, "-w", "-R", request, str(raw)], check=True,
                       text=True, capture_output=True, cwd=OUT_DIR,
                       env=environment)

    for target, source, dumped_name in (
            ("/app/Rockbox.apk", APK, "Rockbox.dump.apk"),
            ("/lib/libmisc.so", FULL, "libmisc.dump.so")):
        dumped = OUT_DIR / dumped_name
        subprocess.run([debugfs, "-R", f"dump {target} {dumped.name}",
                        str(raw)], check=True, text=True, capture_output=True,
                       cwd=OUT_DIR)
        if dumped.read_bytes() != source.read_bytes():
            raise RuntimeError(f"embedded payload differs at {target}")
        stat = subprocess.run([debugfs, "-R", f"stat {target}", str(raw)],
                              check=True, text=True, capture_output=True)
        if "Mode:  0644" not in stat.stdout + stat.stderr:
            raise RuntimeError(f"embedded payload mode is wrong at {target}")

    fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                          capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (OUT_DIR / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("P11 system filesystem validation failed")

    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True,
                   text=True, capture_output=True)
    sparse_report = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], check=True, text=True, capture_output=True)
    (OUT_DIR / "sparse-rewrite.txt").write_text(
        sparse_report.stdout, encoding="utf-8")
    return {
        "system_img": sparse,
        "system_raw_sha256": sha256(raw),
        "system_sparse_sha256": sha256(sparse),
        "apk_sha256": sha256(APK),
        "resources_sha256": sha256(FULL),
        "fsck": "passes 1-5",
    }


def main() -> None:
    lock = json.loads(BASELINE_LOCK.read_text(encoding="utf-8"))
    if (lock["package"]["sha256"].upper() != BASE_SHA256
            or lock["implementation_commit"] != ACCEPTED_IMPLEMENTATION
            or lock["rockbox_android_submodule_commit"] != ACCEPTED_SUBMODULE):
        raise RuntimeError("accepted baseline lock drifted")
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("exact accepted Integrity V3 package is missing or drifted")
    if not APK.is_file() or not FULL.is_file():
        raise RuntimeError("fresh P11 Android payload is missing")
    if git("rev-parse", "main") != ACCEPTED_MAIN:
        raise RuntimeError("local main advanced; P11 candidate would be stale")
    if subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor",
                       "main", "HEAD"]).returncode != 0:
        raise RuntimeError("latest main is not an ancestor of P11")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Integrity V3 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    system_report = build_system(base_firmware["system.img"])
    members["system.img"] = Path(system_report["system_img"]).read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected delta from Integrity V3: {changed}")

    submodule = ROOT / "11_rockbox_android/rockbox-y1"
    manifest = {
        "package": f"{STEM}-test",
        "release": "Beta v1.2.0",
        "priority": "P11",
        "original_gate": 8,
        "branch": "beta2/08-pictureflow-cache-artwork",
        "iteration": "v7-seven-cover-resident-window-and-spyce-placeholder",
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": git("rev-parse", "HEAD"),
        "accepted_main": ACCEPTED_MAIN,
        "pictureflow_submodule_commit": git("rev-parse", "HEAD", cwd=submodule),
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "Integrity V3 accepted on hardware"},
        "changed_from_integrity_v3": changed,
        "changes": [
            "PFRAW v8 magic, exact payload length and CRC32 validation",
            "real-cover on-demand recovery without caching transient placeholders",
            "protected seven-cover window: current album plus three per side",
            "Android plugin memory raised from 512 KiB to 4 MiB",
            "full-frame serialization against background buflib eviction",
            "bounded PictureFlow cache diagnostics and corrupt-cache recovery",
            "192x192 SPYCE missing-art cover replaces the plain black slide",
            "deterministic black fallback remains if the SPYCE bitmap cannot decode",
            "resource marker 28 forces the V7 plugin and both companion bitmaps",
            "resource presence guard repairs a missing empty-slide or splash bitmap",
            "resource extraction excludes user configuration and cache state",
            "accepted Now Playing Centre-hold context mapping from current main",
        ],
        "system": {key: (str(value) if isinstance(value, Path) else value)
                   for key, value in system_report.items()},
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }
    members[f"{STEM}-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    members["BETA2-P11-PICTUREFLOW-V7-READ-ME-FIRST.txt"] = (
        "Y2 BETA v1.2.0 P11 - PICTUREFLOW V7 ON INTEGRITY V3\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only system.img differs from the physically accepted Integrity V3 "
        "package. V7 requires and refreshes all PictureFlow runtime resources, "
        "keeps the current cover plus three covers on each side resident, and "
        "uses the 192x192 SPYCE missing-art cover only for albums without art. "
        "Allow cache version 8 to rebuild, then test slow and fast scrolling, "
        "revisit stability, rebuild, reopen and "
        "cold restart.\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT), "base_sha256": BASE_SHA256,
        "changed_from_integrity_v3": changed,
        "apk_sha256": system_report["apk_sha256"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
