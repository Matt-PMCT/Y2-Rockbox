#!/usr/bin/env python3
"""Build P12 volume long-press V2 from the exact accepted P11 package."""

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
BASE = WORK / "beta2-p11-pictureflow-v8-integrity-test.zip"
BASE_SHA256 = "227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768"
APK_DIR = WORK / "rockbox-android-y2-beta2-p12-volume-longpress-v2"
APK = APK_DIR / "rockbox-y2-beta2-p12-volume-longpress-v2.apk"
FULL = APK_DIR / "rockbox-y2-beta2-p12-volume-longpress-v2-full.zip"
OUT_DIR = WORK / "beta2-p12-volume-longpress-v2-system"
STEM = "beta2-p12-volume-longpress-v2-p11-base"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
ZIP_TIMESTAMP = (2026, 8, 22, 8, 10, 0)
FS_TIMESTAMP = "1787314200"
ACCEPTED_MAIN = "656343839150aa9ac3b62dd4491a268ce388b872"
EXPECTED_SUBMODULE = "d1cbc96b13ab7d48942e17dd8b0cedc218b8be8e"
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
            raise RuntimeError("P12 package failed CRC")


def build_system(base_sparse: bytes) -> dict[str, object]:
    if OUT_DIR.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe P12 system output path: {OUT_DIR}")
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    sparse_base = OUT_DIR / "system.base.img"
    raw = OUT_DIR / "system.raw.img"
    sparse_fill = OUT_DIR / "system.fill.img"
    sparse = OUT_DIR / "system.img"
    apk_copy = OUT_DIR / "Rockbox.p12.apk"
    resource_copy = OUT_DIR / "libmisc.p12.so"
    sparse_base.write_bytes(base_sparse)
    shutil.copyfile(APK, apk_copy)
    shutil.copyfile(FULL, resource_copy)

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
        subprocess.run([debugfs, "-R", f"dump {target} {dumped.name}", str(raw)],
                       check=True, text=True, capture_output=True, cwd=OUT_DIR)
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
        raise RuntimeError("P12 system filesystem validation failed")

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
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("exact accepted P11 package is missing or drifted")
    if not APK.is_file() or not FULL.is_file():
        raise RuntimeError("fresh P12 Android payload is missing")
    if git("rev-parse", "main") != ACCEPTED_MAIN:
        raise RuntimeError("local main advanced; P12 candidate would be stale")
    if subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor",
                       "main", "HEAD"]).returncode != 0:
        raise RuntimeError("latest main is not an ancestor of P12")
    submodule = ROOT / "11_rockbox_android/rockbox-y1"
    if not git("rev-parse", "HEAD", cwd=submodule).startswith(EXPECTED_SUBMODULE):
        raise RuntimeError("P12 Rockbox source identity drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted P11 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    system_report = build_system(base_firmware["system.img"])
    members["system.img"] = Path(system_report["system_img"]).read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected delta from accepted P11: {changed}")

    manifest = {
        "package": f"{STEM}-test",
        "release": "Beta v1.2.0",
        "priority": "P12",
        "original_gate": 12,
        "branch": "beta2/12-volume-long-press-skip",
        "iteration": "v2-screen-off-hold-on-passed-p11",
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": git("rev-parse", "HEAD"),
        "accepted_main": ACCEPTED_MAIN,
        "rockbox_submodule_commit": git("rev-parse", "HEAD", cwd=submodule),
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "P11 accepted and merged"},
        "changed_from_p11": changed,
        "changes": [
            "setting under Playback Settings, default disabled",
            "disabled short and held volume buttons remain volume-only",
            "enabled short presses change volume exactly once",
            "enabled Volume Up hold emits exactly one Next action",
            "enabled Volume Down hold emits exactly one Previous action",
            "repeat and release events cannot duplicate or stick input",
            "screen-off Android volume repeats classify one bounded hold",
            "screen-off holds restore pre-hold volume and emit one skip",
            "accepted P11 runtime and exact P11 resource archive retained",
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
    members["BETA2-P12-VOLUME-LONGPRESS-V2-READ-ME-FIRST.txt"] = (
        "Y2 BETA v1.2.0 P12 - VOLUME LONG-PRESS TRACK SKIP V2\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only system.img differs from the physically accepted P11 package. "
        "The setting is off by default under Playback Settings.\n"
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
        "changed_from_p11": changed,
        "apk_sha256": system_report["apk_sha256"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
