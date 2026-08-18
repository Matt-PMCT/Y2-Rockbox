#!/usr/bin/env python3
"""Focused offline validation for Beta v1.2.0 time/date persistence V2."""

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
BASE = WORK / "beta2-05-time-date-v1-test.zip"
PACKAGE = WORK / "beta2-05-time-date-v2-test.zip"
SYSTEM_DIR = WORK / "beta2-05-time-date-v2-system"
ANDROID_DIR = WORK / "rockbox-android-y2-beta2-time-date-v2"
SOURCE = ROOT / "11_rockbox_android/rockbox-y1/firmware/target/hosted/kernel-unix.c"
BROKER = ROOT / "00_tools/y2_v99_system_broker.sh"
SETTER_SOURCE = ROOT / "00_tools/y2_beta2_time_date_v1_clock_setter.c"
REPORT = WORK / "beta2-05-time-date-v2-focused-validation.json"
EXPECTED_BASE_SHA256 = "AE3C8E343B511EDA6B695C0CB003E075B9AD2BC031DF626287D455C0DEAAC22B"
EXPECTED_PACKAGE_SHA256 = "70F66416D5614DBAA23E78E31E388F901DC0C40B7A03AB38242BC82F379833EF"
EXPECTED_LIBROCKBOX_SHA256 = "4D1D5DFAF0962CF95F124EED9E53F96ECD551487A31789B0B0D277A52F40D284"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def tool(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidate = Path(fallback)
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError(f"missing validation tool: {name}")


def debugfs(path: str, raw: Path, request: str, cwd: Path) -> str:
    result = subprocess.run(
        [path, "-R", request, str(raw)], cwd=cwd,
        check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check("pinned_time_date_v1_base",
          BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
          file_digest(BASE) if BASE.is_file() else "missing")
    check("pinned_v2_package",
          PACKAGE.is_file() and file_digest(PACKAGE) == EXPECTED_PACKAGE_SHA256,
          file_digest(PACKAGE) if PACKAGE.is_file() else "missing")

    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(PACKAGE) as candidate_zip:
        check("zip_crc",
              base_zip.testzip() is None and candidate_zip.testzip() is None,
              "base and candidate CRC clean")
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name)
                     for name in candidate_zip.namelist()}

    changed = [name for name in FIRMWARE_FILES
               if base[name] != candidate[name]]
    check("partition_delta_system_only", changed == ["system.img"], changed)
    unchanged = [name for name in FIRMWARE_FILES if name != "system.img"]
    check("boot_recovery_and_other_partitions_exact",
          all(base[name] == candidate[name] for name in unchanged),
          {name: digest(candidate[name]) for name in unchanged})

    manifest = json.loads(candidate["beta2-05-time-date-v2-test.json"])
    hashes_match = all(
        manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES)
    check("manifest_scope_and_hashes",
          manifest.get("branch") == "beta2/05-time-date-persistence"
          and manifest.get("iteration") == "v2"
          and manifest.get("changed_from_time_date_v1") == ["system.img"]
          and hashes_match,
          {"branch": manifest.get("branch"), "hashes_match": hashes_match})

    source = SOURCE.read_text(encoding="utf-8")
    check("runtime_timers_are_monotonic",
          source.count("timer_create(CLOCK_MONOTONIC") == 2
          and "timer_create(CLOCK_REALTIME" not in source,
          {"monotonic": source.count("timer_create(CLOCK_MONOTONIC"),
           "realtime": source.count("timer_create(CLOCK_REALTIME")})

    debugfs_path = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    simg2img_path = tool("simg2img", "/opt/homebrew/bin/simg2img")
    with tempfile.TemporaryDirectory(prefix="y2-time-date-v2-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run([simg2img_path, str(sparse), str(raw)], check=True,
                       capture_output=True, text=True)
        check("packaged_sparse_matches_validated_raw",
              file_digest(raw) == manifest["system"]["system_raw_sha256"],
              file_digest(raw))

        paths = {
            "apk": ("/app/Rockbox.apk", "Rockbox.apk"),
            "libmisc": ("/lib/libmisc.so", "libmisc.so"),
            "librockbox": ("/lib/librockbox.so", "librockbox.so"),
            "broker": ("/etc/y2_boot_route_broker.sh", "broker.sh"),
            "setter": ("/bin/y2_clock_set", "y2_clock_set"),
        }
        dumped: dict[str, Path] = {}
        for key, (device_path, name) in paths.items():
            dumped[key] = temp / name
            debugfs(debugfs_path, raw, f"dump {device_path} {name}", temp)

        built_apk = ANDROID_DIR / "rockbox-y2-beta2-time-date-v2.apk"
        built_full = ANDROID_DIR / "rockbox-y2-beta2-time-date-v2-full.zip"
        check("embedded_apk_exact",
              dumped["apk"].read_bytes() == built_apk.read_bytes(),
              file_digest(dumped["apk"]))
        check("embedded_librockbox_exact",
              file_digest(dumped["librockbox"]) == EXPECTED_LIBROCKBOX_SHA256,
              file_digest(dumped["librockbox"]))
        check("embedded_resources_exact",
              dumped["libmisc"].read_bytes() == built_full.read_bytes(),
              file_digest(dumped["libmisc"]))
        check("v1_broker_preserved",
              dumped["broker"].read_bytes() == BROKER.read_bytes(),
              file_digest(dumped["broker"]))

        with zipfile.ZipFile(dumped["apk"]) as apk:
            apk_native = {
                name: apk.read(name) for name in apk.namelist()
                if name.startswith("lib/armeabi/") and name.endswith(".so")}
            apk_crc = apk.testzip()
        check("system_native_matches_apk",
              apk_crc is None
              and dumped["librockbox"].read_bytes()
                  == apk_native["lib/armeabi/librockbox.so"]
              and dumped["libmisc"].read_bytes()
                  == apk_native["lib/armeabi/libmisc.so"],
              {"apk_crc": apk_crc,
               "librockbox": digest(apk_native["lib/armeabi/librockbox.so"])})

        v1_raw = WORK / "beta2-05-time-date-v1-system/system.raw.img"
        v1_apk = temp / "Rockbox.v1.apk"
        debugfs(debugfs_path, v1_raw, f"dump /app/Rockbox.apk {v1_apk.name}", temp)
        with zipfile.ZipFile(v1_apk) as old, zipfile.ZipFile(dumped["apk"]) as new:
            names = {
                name for name in (set(old.namelist()) | set(new.namelist()))
                if not name.startswith("META-INF/")
            }
            apk_delta = sorted(
                name for name in names
                if old.read(name) != new.read(name))
        check("apk_delta_librockbox_only",
              apk_delta == ["lib/armeabi/librockbox.so"], apk_delta)

        for target in ("/lib/libmisc.so", "/lib/librockbox.so"):
            stat = debugfs(debugfs_path, raw, f"stat {target}", temp)
            xattr = debugfs(debugfs_path, raw, f"ea_list {target}", temp)
            check(f"mode_and_context_{Path(target).name}",
                  "Mode:  0644" in stat and "system_file:s0" in xattr,
                  {"mode": "0644" in stat, "context": "system_file:s0" in xattr})

    setter_source = SETTER_SOURCE.read_text(encoding="utf-8")
    check("verified_v1_clock_writer_source_preserved",
          all(token in setter_source for token in (
              "ANDROID_ALARM_SET_RTC", "settimeofday", "RTC_SET_TIME",
              "MAX_READBACK_DRIFT_SECONDS")),
          "verified RTC write/readback path retained")

    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    check("system_filesystem_clean",
          all(f"Pass {number}:" in fsck_text for number in range(1, 6))
          and not any(token in fsck_text.lower()
                      for token in ("unexpected inconsistency", "corrupt", "error")),
          fsck_text.strip().splitlines()[-1])

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": "beta2-05-time-date-v2-test",
        "passed": passed, "total": len(results),
        "all_passed": passed == len(results),
        "package_sha256": file_digest(PACKAGE),
        "checks": results, "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
