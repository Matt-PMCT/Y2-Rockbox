#!/usr/bin/env python3
"""Offline validation for integrated P12 volume long-press V2."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
STEM = "beta2-p12-volume-longpress-v2-p11-base"
PACKAGE = WORK / f"{STEM}-test.zip"
BASE = WORK / "beta2-p11-pictureflow-v8-integrity-test.zip"
APK = (WORK / "rockbox-android-y2-beta2-p12-volume-longpress-v2"
       / "rockbox-y2-beta2-p12-volume-longpress-v2.apk")
FULL = (WORK / "rockbox-android-y2-beta2-p12-volume-longpress-v2"
        / "rockbox-y2-beta2-p12-volume-longpress-v2-full.zip")
REPORT = WORK / f"{STEM}-focused-validation.json"
EXPECTED_MAIN = "656343839150aa9ac3b62dd4491a268ce388b872"
EXPECTED_SUBMODULE = "d1cbc96b13ab7d48942e17dd8b0cedc218b8be8e"
EXPECTED_BASE = "227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768"
EXPECTED_RESOURCES = "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"
MANIFEST_NAME = f"{STEM}-test.json"
README_NAME = "BETA2-P12-VOLUME-LONGPRESS-V2-READ-ME-FIRST.txt"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def tool(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    if Path(fallback).is_file():
        return fallback
    raise RuntimeError(f"missing validation tool: {name}")


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    required = (PACKAGE, BASE, APK, FULL)
    missing = [str(path) for path in required if not path.is_file()]
    check("required_artifacts", not missing, missing or "all present")
    if missing:
        raise SystemExit("P12 artifacts are missing")

    branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT,
                            check=True, capture_output=True, text=True).stdout.strip()
    main_head = subprocess.run(["git", "rev-parse", "main"], cwd=ROOT,
                               check=True, capture_output=True, text=True).stdout.strip()
    submodule = ROOT / "11_rockbox_android/rockbox-y1"
    sub_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=submodule,
                              check=True, capture_output=True, text=True).stdout.strip()
    ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", "main", "HEAD"],
                              cwd=ROOT).returncode == 0
    check("source_baseline",
          branch == "beta2/12-volume-long-press-skip"
          and main_head == EXPECTED_MAIN and sub_head == EXPECTED_SUBMODULE
          and ancestor,
          {"branch": branch, "main": main_head, "submodule": sub_head,
           "main_is_ancestor": ancestor})

    focused = subprocess.run(
        ["python3", str(ROOT / "00_tools/validate_beta2_p05_volume_longpress.py")],
        capture_output=True, text=True, timeout=60)
    check("volume_state_machine_75_cases",
          focused.returncode == 0 and "P05 offline gate: 6/6 passed" in focused.stdout,
          focused.stdout.strip() or focused.stderr.strip())

    sleep_focused = subprocess.run(
        ["python3", str(ROOT / "00_tools/validate_beta2_p12_sleep_volume_longpress.py")],
        capture_output=True, text=True, timeout=90)
    check("screen_off_classifier_22_cases",
          sleep_focused.returncode == 0
          and "P12 sleep-volume gate: 6/6 passed" in sleep_focused.stdout,
          sleep_focused.stdout.strip() or sleep_focused.stderr.strip())

    check("accepted_inputs",
          file_digest(BASE) == EXPECTED_BASE and file_digest(FULL) == EXPECTED_RESOURCES,
          {"base": file_digest(BASE), "resources": file_digest(FULL)})

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        names = set(archive.namelist())
        embedded_resources = archive.read("lib/armeabi/libmisc.so")
        librockbox = archive.read("lib/armeabi/librockbox.so")
        dex = archive.read("classes.dex")
    native_tokens = (b"volume_longpress_handle", b"volume_longpress_reset",
                     b"Volume Long-Press Track Skip")
    check("apk_identity_and_native_payload",
          apk_bad is None and {"classes.dex", "lib/armeabi/libmisc.so",
                               "lib/armeabi/librockbox.so"}.issubset(names)
          and embedded_resources == FULL.read_bytes()
          and librockbox.startswith(b"\x7fELF")
          and all(token in librockbox for token in native_tokens)
          and b"beta2-p12-volume-longpress-v2" in dex
          and b"SleepVolumeLongPress:dispatch" in dex
          and b"SleepVolumeLongPress:suppressed held repeat" in dex,
          {"crc": apk_bad, "apk": file_digest(APK),
           "librockbox": digest(librockbox),
           "accepted_resources_embedded": embedded_resources == FULL.read_bytes()})

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise SystemExit("accepted P11 package CRC failed")
        base_names = set(archive.namelist())
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}
    with zipfile.ZipFile(PACKAGE) as archive:
        package_bad = archive.testzip()
        package_names = set(archive.namelist())
        firmware = {name: archive.read(name) for name in FIRMWARE_FILES}
        manifest = json.loads(archive.read(MANIFEST_NAME))
    changed = [name for name in FIRMWARE_FILES
               if firmware[name] != base_firmware[name]]
    check("package_scope_and_manifest",
          package_bad is None and changed == ["system.img"]
          and package_names == base_names | {MANIFEST_NAME, README_NAME}
          and manifest["priority"] == "P12"
          and manifest["branch"] == "beta2/12-volume-long-press-skip"
          and manifest["base"]["sha256"] == EXPECTED_BASE
          and manifest["accepted_main"] == EXPECTED_MAIN
          and manifest["rockbox_submodule_commit"] == EXPECTED_SUBMODULE,
          {"crc": package_bad, "changed_from_p11": changed,
           "package": file_digest(PACKAGE)})
    check("manifest_image_hashes",
          all(manifest["image_sha256"][name] == digest(firmware[name])
              for name in FIRMWARE_FILES),
          "all firmware members match recorded SHA-256")

    with tempfile.TemporaryDirectory(prefix="p12-validate-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        dumped_apk = temp / "Rockbox.apk"
        dumped_misc = temp / "libmisc.so"
        sparse.write_bytes(firmware["system.img"])
        simg2img = tool("simg2img", "/opt/homebrew/bin/simg2img")
        debugfs = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
        e2fsck = tool("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
        subprocess.run([simg2img, str(sparse), str(raw)], check=True,
                       capture_output=True, text=True)
        subprocess.run([debugfs, "-R", f"dump /app/Rockbox.apk {dumped_apk}",
                        str(raw)], check=True, capture_output=True, text=True)
        subprocess.run([debugfs, "-R", f"dump /lib/libmisc.so {dumped_misc}",
                        str(raw)], check=True, capture_output=True, text=True)
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], capture_output=True,
                              text=True)
        sparse_report = subprocess.run(
            ["python3", str(ROOT / "00_tools/y2_sparse_compat.py"), str(sparse)],
            check=True, capture_output=True, text=True)
        sparse_json = json.loads(sparse_report.stdout)
        check("system_readback_filesystem_and_sparse",
              dumped_apk.read_bytes() == APK.read_bytes()
              and dumped_misc.read_bytes() == FULL.read_bytes()
              and fsck.returncode in (0, 1)
              and "filesystem error" not in (fsck.stdout + fsck.stderr).lower()
              and sparse_json.get("has_fill_chunks") is False,
              {"apk_readback": dumped_apk.read_bytes() == APK.read_bytes(),
               "resource_readback": dumped_misc.read_bytes() == FULL.read_bytes(),
               "fsck_returncode": fsck.returncode,
               "has_fill_chunks": sparse_json.get("has_fill_chunks")})

    recorded = WORK / f"{STEM}-test.zip.sha256.txt"
    check("recorded_package_hash",
          recorded.is_file() and recorded.read_text(encoding="ascii").strip()
          == f"{file_digest(PACKAGE)} *{PACKAGE.name}",
          recorded.read_text(encoding="ascii").strip() if recorded.is_file() else "missing")

    passed = sum(item["passed"] for item in checks)
    report = {
        "candidate": STEM,
        "status": "ready-for-physical-test" if passed == len(checks) else "fail",
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "package_sha256": file_digest(PACKAGE),
        "apk_sha256": file_digest(APK),
        "resources_sha256": file_digest(FULL),
        "checks": checks,
        "physical_execution_started": False,
        "device_accessed": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "status", "passed", "total", "package_sha256", "apk_sha256",
        "resources_sha256", "physical_execution_started", "device_accessed")},
        indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
