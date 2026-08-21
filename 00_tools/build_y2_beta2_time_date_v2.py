#!/usr/bin/env python3
"""Build the isolated Beta v1.2.0 time/date persistence V2 candidate."""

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
BASE = WORK / "beta2-05-time-date-v1-test.zip"
BASE_SHA256 = "AE3C8E343B511EDA6B695C0CB003E075B9AD2BC031DF626287D455C0DEAAC22B"
BASE_RAW = WORK / "beta2-05-time-date-v1-system" / "system.raw.img"
BASE_RAW_SHA256 = "88E09B118331365EB4F41557E278AA45B5D8006669A974F91FFE696E7203CCE8"
ANDROID_DIR = WORK / "rockbox-android-y2-beta2-time-date-v2"
APK = ANDROID_DIR / "rockbox-y2-beta2-time-date-v2.apk"
FULL = ANDROID_DIR / "rockbox-y2-beta2-time-date-v2-full.zip"
OUT_DIR = WORK / "beta2-05-time-date-v2-system"
OUT = WORK / "beta2-05-time-date-v2-test.zip"
OUT_SHA = WORK / "beta2-05-time-date-v2-test.zip.sha256.txt"
REPORT = WORK / "beta2-05-time-date-v2-build.json"
ZIP_TIMESTAMP = (2026, 8, 18, 14, 0, 0)
FS_TIMESTAMP = "1787032800"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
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


def run(command: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, text=True, **kwargs)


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
            raise RuntimeError("time/date V2 package failed CRC")


def debugfs(debugfs_path: str, raw: Path, request: str,
            *, cwd: Path | None = None) -> str:
    result = run(
        [debugfs_path, "-R", request, str(raw)], capture_output=True, cwd=cwd)
    return result.stdout + result.stderr


def build_system() -> dict[str, object]:
    if OUT_DIR.exists():
        if OUT_DIR.parent.resolve() != WORK.resolve():
            raise RuntimeError(f"unsafe time/date V2 output path: {OUT_DIR}")
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    raw = OUT_DIR / "system.raw.img"
    sparse_fill = OUT_DIR / "system.fill.img"
    sparse = OUT_DIR / "system.img"
    apk_copy = OUT_DIR / "Rockbox.v2.apk"
    libmisc = OUT_DIR / "libmisc.so"
    librockbox = OUT_DIR / "librockbox.so"
    system_context = OUT_DIR / "system-file.selinux"
    shutil.copyfile(BASE_RAW, raw)
    shutil.copyfile(APK, apk_copy)
    system_context.write_bytes(b"u:object_r:system_file:s0\0")

    with zipfile.ZipFile(APK) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("time/date V2 APK failed CRC")
        libmisc.write_bytes(archive.read("lib/armeabi/libmisc.so"))
        librockbox.write_bytes(archive.read("lib/armeabi/librockbox.so"))
    if libmisc.read_bytes() != FULL.read_bytes():
        raise RuntimeError("time/date V2 APK/full resources differ")

    debugfs_path = command_path(
        "debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck_path = command_path(
        "e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    img2simg_path = command_path("img2simg", "/opt/homebrew/bin/img2simg")
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP)

    def mutate(request: str) -> None:
        subprocess.run(
            [debugfs_path, "-w", "-R", request, str(raw)], check=True,
            text=True, capture_output=True, env=environment, cwd=OUT_DIR)

    for target, source, mode, set_context in (
        ("/app/Rockbox.apk", apk_copy.name, "0100644", False),
        ("/lib/libmisc.so", libmisc.name, "0100644", True),
        ("/lib/librockbox.so", librockbox.name, "0100644", True),
    ):
        mutate(f"rm {target}")
        mutate(f"write {source} {target}")
        mutate(f"sif {target} mode {mode}")
        if set_context:
            mutate(f"ea_set -f {system_context.name} {target} security.selinux")

    for target, source, dump_name in (
        ("/app/Rockbox.apk", apk_copy, "Rockbox.dump.apk"),
        ("/lib/libmisc.so", libmisc, "libmisc.dump.so"),
        ("/lib/librockbox.so", librockbox, "librockbox.dump.so"),
    ):
        dumped = OUT_DIR / dump_name
        debugfs(debugfs_path, raw, f"dump {target} {dump_name}", cwd=OUT_DIR)
        if dumped.read_bytes() != source.read_bytes():
            raise RuntimeError(f"embedded Time/Date V2 payload differs: {target}")
        stat = debugfs(debugfs_path, raw, f"stat {target}")
        if "Mode:  0644" not in stat:
            raise RuntimeError(f"embedded Time/Date V2 mode is wrong: {target}")

    for target in ("/lib/libmisc.so", "/lib/librockbox.so"):
        xattr = debugfs(debugfs_path, raw, f"ea_list {target}")
        if "system_file:s0" not in xattr:
            raise RuntimeError(f"embedded Time/Date V2 context is wrong: {target}")

    fsck = subprocess.run(
        [e2fsck_path, "-fn", str(raw)], text=True,
        capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (OUT_DIR / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("time/date V2 system filesystem validation failed")

    run([img2simg_path, str(raw), str(sparse_fill)])
    sparse_report = run([
        "python3", str(ROOT / "00_tools" / "y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], capture_output=True)
    (OUT_DIR / "sparse-rewrite.txt").write_text(
        sparse_report.stdout, encoding="utf-8")

    return {
        "system_img": sparse,
        "system_raw_sha256": sha256(raw),
        "system_sparse_sha256": sha256(sparse),
        "apk_sha256": sha256(apk_copy),
        "libmisc_sha256": sha256(libmisc),
        "librockbox_sha256": sha256(librockbox),
        "fsck": "passes 1-5",
    }


def main() -> None:
    for path, label in (
        (BASE, "Time/Date V1 package"),
        (BASE_RAW, "Time/Date V1 raw system"),
        (APK, "Time/Date V2 APK"),
        (FULL, "Time/Date V2 resources"),
    ):
        if not path.is_file():
            raise RuntimeError(f"missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256 or sha256(BASE_RAW) != BASE_RAW_SHA256:
        raise RuntimeError("Time/Date V1 baseline drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Time/Date V1 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    system_report = build_system()
    members["system.img"] = Path(system_report["system_img"]).read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected time/date V2 partition delta: {changed}")

    manifest = {
        "package": "beta2-05-time-date-v2-test",
        "release_gate": "Beta v1.2.0 item 5",
        "branch": "beta2/05-time-date-persistence",
        "iteration": "v2",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "clock write passed; UI continuation failed"},
        "v1_evidence": {
            "request": "20260818.002136",
            "before_wall_ms": 1640995693926,
            "after_wall_ms": 1787012496762,
            "broker_status": "ok",
            "physical_failure": "success splash remained frozen after clock jump",
        },
        "root_cause": (
            "Rockbox hosted tick and callback timers used CLOCK_REALTIME; the "
            "successful multi-year wall-clock jump stopped runtime tick progress"
        ),
        "changes": [
            "use CLOCK_MONOTONIC for the hosted Rockbox tick timer",
            "use CLOCK_MONOTONIC for hosted hardware-style timer callbacks",
            "retain the V1 verified RTC writer and root broker unchanged",
        ],
        "changed_from_time_date_v1": changed,
        "system": system_report,
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    system_report["system_img"] = str(system_report["system_img"])
    members["BETA2-05-TIME-DATE-V2-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 05 - TIME/DATE PERSISTENCE V2\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only system.img changes from Time/Date V1. V2 keeps elapsed-runtime "
        "timers monotonic so a successful wall-clock change cannot freeze "
        "Rockbox UI scheduling.\n"
    ).encode("utf-8")
    members["beta2-05-time-date-v2-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT), "changed_from_v1": changed,
        "librockbox_sha256": system_report["librockbox_sha256"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
