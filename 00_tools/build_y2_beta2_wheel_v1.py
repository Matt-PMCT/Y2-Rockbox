#!/usr/bin/env python3
"""Build an isolated Beta v1.2.0 wheel-vibration candidate."""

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
ITERATION = os.environ.get("Y2_WHEEL_ITERATION", "v1")
if ITERATION not in ("v1", "v2", "v3"):
    raise RuntimeError(f"unsupported wheel iteration: {ITERATION}")
STEM = f"beta2-06-wheel-vibration-{ITERATION}"
if ITERATION == "v3":
    BASE = WORK / "beta2-06-wheel-vibration-v2-test.zip"
    BASE_SHA256 = "1FB76BB4147EEE86F143B6FE689C9FBFEFDFEC2CE09AB26AB265B998EF407CC0"
    BASE_RAW = WORK / "beta2-06-wheel-vibration-v2-system/system.raw.img"
    BASE_RAW_SHA256 = "17AC58131FB77400F71D76C3090ED667A27B7828645B02509D18944790E678E2"
    BASE_LABEL = "accepted Wheel V2"
else:
    BASE = WORK / "beta2-05-time-date-v2-test.zip"
    BASE_SHA256 = "70F66416D5614DBAA23E78E31E388F901DC0C40B7A03AB38242BC82F379833EF"
    BASE_RAW = WORK / "beta2-05-time-date-v2-system/system.raw.img"
    BASE_RAW_SHA256 = "D35A048F859C6916F56CE2C70A94F6811DF578B9E669F630873A69F3ED0CAB30"
    BASE_LABEL = "accepted Time/Date V2"
ANDROID_DIR = WORK / f"rockbox-android-y2-beta2-wheel-{ITERATION}"
APK = ANDROID_DIR / f"rockbox-y2-beta2-wheel-{ITERATION}.apk"
OUT_DIR = WORK / f"{STEM}-system"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
ZIP_TIMESTAMP = (2026, 8, 19, 4, 0, 0)
FS_TIMESTAMP = "1787104800"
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
            raise RuntimeError("wheel V1 package failed CRC")


def debugfs(path: str, raw: Path, request: str,
            *, cwd: Path | None = None) -> str:
    result = run([path, "-R", request, str(raw)], capture_output=True, cwd=cwd)
    return result.stdout + result.stderr


def build_system() -> dict[str, object]:
    if OUT_DIR.exists():
        if OUT_DIR.parent.resolve() != WORK.resolve():
            raise RuntimeError(f"unsafe wheel V1 output path: {OUT_DIR}")
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    raw = OUT_DIR / "system.raw.img"
    sparse_fill = OUT_DIR / "system.fill.img"
    sparse = OUT_DIR / "system.img"
    apk_copy = OUT_DIR / f"Rockbox.wheel-{ITERATION}.apk"
    shutil.copyfile(BASE_RAW, raw)
    shutil.copyfile(APK, apk_copy)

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

    mutate("rm /app/Rockbox.apk")
    mutate(f"write {apk_copy.name} /app/Rockbox.apk")
    mutate("sif /app/Rockbox.apk mode 0100644")

    dumped = OUT_DIR / "Rockbox.dump.apk"
    debugfs(debugfs_path, raw, f"dump /app/Rockbox.apk {dumped.name}", cwd=OUT_DIR)
    if dumped.read_bytes() != APK.read_bytes():
        raise RuntimeError("embedded wheel V1 APK differs")
    stat = debugfs(debugfs_path, raw, "stat /app/Rockbox.apk")
    if "Mode:  0644" not in stat:
        raise RuntimeError("embedded wheel V1 APK mode is wrong")

    fsck = subprocess.run(
        [e2fsck_path, "-fn", str(raw)], text=True,
        capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (OUT_DIR / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("wheel V1 system filesystem validation failed")

    run([img2simg_path, str(raw), str(sparse_fill)])
    sparse_report = run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], capture_output=True)
    (OUT_DIR / "sparse-rewrite.txt").write_text(
        sparse_report.stdout, encoding="utf-8")

    return {
        "system_img": sparse,
        "system_raw_sha256": sha256(raw),
        "system_sparse_sha256": sha256(sparse),
        "apk_sha256": sha256(APK),
        "fsck": "passes 1-5",
    }


def main() -> None:
    for path, label in ((BASE, f"{BASE_LABEL} package"),
                        (BASE_RAW, f"{BASE_LABEL} raw system"),
                        (APK, "wheel V1 APK")):
        if not path.is_file():
            raise RuntimeError(f"missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256 or sha256(BASE_RAW) != BASE_RAW_SHA256:
        raise RuntimeError(f"{BASE_LABEL} baseline drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Time/Date V2 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    system_report = build_system()
    members["system.img"] = Path(system_report["system_img"]).read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected wheel V1 partition delta: {changed}")

    manifest = {
        "package": f"{STEM}-test",
        "release_gate": "Beta v1.2.0 item 6",
        "branch": "beta2/06-wheel-vibration-intensity",
        "iteration": ITERATION,
        "status": "focused physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": (
                     "Wheel V2 core intensity behavior accepted but Stock "
                     "separation reopened" if ITERATION == "v3" else
                     "Time/Date V2 accepted on hardware")},
        "v99_evidence": (
            "0 ms explicit request and cancel succeeded, but wheel scrolling "
            "still produced feedback without a later Rockbox vibrator request"
        ),
        "root_cause": (
            "V2 held Stock's platform haptic choice only in Activity memory; "
            "a forced power-off can skip lifecycle restoration and leave the "
            "global vendor setting suppressed on the next Stock boot"
            if ITERATION == "v3" else
            "V1 hardware evidence proves the MediaTek InputReader starts a "
            "fixed 60 ms vibration before Rockbox receives each wheel key"
            if ITERATION == "v2" else
            "the focused Android framebuffer retained implicit View haptic "
            "and sound feedback in parallel with Rockbox's explicit vibrator"
        ),
        "changes": ([
            "persist Stock's independent haptic on/off value in SettingsProvider",
            "journal Rockbox suppression before changing the vendor global setting",
            "restore and verify Stock state before disarming the journal",
            "recover stale suppression on Stock and Boot Settings routes",
            "preserve Rockbox's independent bounded 0-220 ms intensity setting",
            "record capture, suppression, recovery, restore, and route diagnostics",
        ] if ITERATION == "v3" else [
            "disable the vendor InputReader haptic setting while Rockbox is foreground",
            "restore the previous vendor haptic value before Rockbox leaves foreground",
            "retain framebuffer suppression and the explicit bounded 0-220 ms path",
            "request and verify the system-app WRITE_SETTINGS permission",
            "record suppression, restoration, wheel, and explicit vibrator diagnostics",
        ] if ITERATION == "v2" else [
            "disable implicit haptic feedback on the Rockbox framebuffer only",
            "disable implicit selection sounds on the Rockbox framebuffer only",
            "retain Rockbox's explicit bounded 0-220 ms vibrator path",
            "record wheel key and implicit-feedback state in SD diagnostics",
        ]),
        ("changed_from_wheel_v2" if ITERATION == "v3"
         else "changed_from_time_date_v2"): changed,
        "system": system_report,
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    system_report["system_img"] = str(system_report["system_img"])
    readme_name = f"BETA2-06-WHEEL-VIBRATION-{ITERATION.upper()}-READ-ME-FIRST.txt"
    readme_scope = (
        "Rockbox owns its foreground feedback path while Stock retains an "
        "independent, crash-safe on/off setting.\n"
        if ITERATION == "v3" else
        "Rockbox now owns its foreground feedback path so 0 ms can be a "
        "true off state.\n"
    )
    members[readme_name] = (
        f"BETA v1.2.0 ITEM 06 - WHEEL VIBRATION INTENSITY {ITERATION.upper()}\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        f"Only system.img changes from {BASE_LABEL}. " + readme_scope
    ).encode("utf-8")
    members[f"{STEM}-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT), "changed_from_base": changed,
        "apk_sha256": system_report["apk_sha256"], "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
