#!/usr/bin/env python3
"""Focused offline validation for a wheel-vibration candidate."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
ITERATION = os.environ.get("Y2_WHEEL_ITERATION", "v1")
if ITERATION not in ("v1", "v2"):
    raise RuntimeError(f"unsupported wheel iteration: {ITERATION}")
STEM = f"beta2-06-wheel-vibration-{ITERATION}"
BASE = WORK / "beta2-05-time-date-v2-test.zip"
PACKAGE = WORK / f"{STEM}-test.zip"
SYSTEM_DIR = WORK / f"{STEM}-system"
ANDROID_DIR = WORK / f"rockbox-android-y2-beta2-wheel-{ITERATION}"
SOURCE = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
          / "RockboxFramebuffer.java")
ACTIVITY = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
            / "RockboxActivity.java")
ANDROID_MANIFEST = (ROOT / "11_rockbox_android/rockbox-y1/android"
                    / "AndroidManifest.xml")
REPORT = WORK / f"{STEM}-focused-validation.json"
EXPECTED_BASE_SHA256 = "70F66416D5614DBAA23E78E31E388F901DC0C40B7A03AB38242BC82F379833EF"
EXPECTED_PACKAGE_SHA256 = os.environ.get(
    "Y2_WHEEL_EXPECTED_PACKAGE_SHA256",
    "5BCB95AF6701077DE49EB5C25DB9C0BA881B2974CBECD9830FE09D98E24EA353")
EXPECTED_APK_SHA256 = os.environ.get(
    "Y2_WHEEL_EXPECTED_APK_SHA256",
    "D96F80CEBBA34A4FA72271999C937348612CE2684F9A00568D3727974B16A4A1")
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

    check("pinned_accepted_base",
          BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
          file_digest(BASE) if BASE.is_file() else "missing")
    check("pinned_candidate",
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
    check("boot_userdata_and_other_partitions_exact",
          all(base[name] == candidate[name] for name in unchanged),
          {name: digest(candidate[name]) for name in unchanged})

    manifest = json.loads(candidate[f"{STEM}-test.json"])
    hashes_match = all(
        manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES)
    check("manifest_scope_and_hashes",
          manifest.get("branch") == "beta2/06-wheel-vibration-intensity"
          and manifest.get("iteration") == ITERATION
          and manifest.get("changed_from_time_date_v2") == ["system.img"]
          and hashes_match,
          {"branch": manifest.get("branch"), "hashes_match": hashes_match})

    source = SOURCE.read_text(encoding="utf-8")
    tokens = (
        "setHapticFeedbackEnabled(false)",
        "setSoundEffectsEnabled(false)",
        "RockboxWheel:key-down",
        "implicitHaptic=",
        "implicitSound=",
    )
    check("view_local_feedback_suppression_source",
          all(token in source for token in tokens),
          {token: token in source for token in tokens})
    check("explicit_vibrator_path_preserved",
          "if (total_ms > 0)" in source
          and "vibrator.vibrate(total_ms)" in source
          and "vibrator.cancel()" in source
          and "Math.min(baseDuration, duration_mapping.length - 1)" in source,
          "bounded explicit vibration plus true-off cancel")
    if ITERATION == "v2":
        activity = ACTIVITY.read_text(encoding="utf-8")
        android_manifest = ANDROID_MANIFEST.read_text(encoding="utf-8")
        policy_tokens = (
            "Settings.System.HAPTIC_FEEDBACK_ENABLED",
            'suppressVendorWheelHaptic("onResume")',
            'restoreVendorWheelHaptic("onPause")',
            "RockboxWheel:vendor-haptic suppress",
            "RockboxWheel:vendor-haptic restore",
        )
        check("vendor_inputreader_policy_source",
              all(token in activity for token in policy_tokens),
              {token: token in activity for token in policy_tokens})
        check("write_settings_permission_source",
              "android.permission.WRITE_SETTINGS" in android_manifest,
              "system-app permission requested")

    debugfs_path = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    simg2img_path = tool("simg2img", "/opt/homebrew/bin/simg2img")
    with tempfile.TemporaryDirectory(prefix="y2-wheel-v1-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run([simg2img_path, str(sparse), str(raw)], check=True,
                       capture_output=True, text=True)
        check("packaged_sparse_matches_validated_raw",
              file_digest(raw) == manifest["system"]["system_raw_sha256"],
              file_digest(raw))

        apk = temp / "Rockbox.apk"
        base_apk = temp / "Rockbox.base.apk"
        librockbox = temp / "librockbox.so"
        libmisc = temp / "libmisc.so"
        debugfs(debugfs_path, raw, "dump /app/Rockbox.apk Rockbox.apk", temp)
        debugfs(debugfs_path, raw, "dump /lib/librockbox.so librockbox.so", temp)
        debugfs(debugfs_path, raw, "dump /lib/libmisc.so libmisc.so", temp)
        base_raw = WORK / "beta2-05-time-date-v2-system/system.raw.img"
        debugfs(debugfs_path, base_raw,
                "dump /app/Rockbox.apk Rockbox.base.apk", temp)

        built_apk = ANDROID_DIR / f"rockbox-y2-beta2-wheel-{ITERATION}.apk"
        built_full = ANDROID_DIR / f"rockbox-y2-beta2-wheel-{ITERATION}-full.zip"
        check("embedded_apk_exact",
              apk.read_bytes() == built_apk.read_bytes()
              and file_digest(apk) == EXPECTED_APK_SHA256,
              file_digest(apk))

        with zipfile.ZipFile(base_apk) as old, zipfile.ZipFile(apk) as new:
            names = {name for name in set(old.namelist()) | set(new.namelist())
                     if not name.startswith("META-INF/")}
            apk_delta = sorted(name for name in names
                               if old.read(name) != new.read(name))
            dex = new.read("classes.dex")
            old_native = {name: old.read(name) for name in old.namelist()
                          if name.startswith("lib/armeabi/")}
            new_native = {name: new.read(name) for name in new.namelist()
                          if name.startswith("lib/armeabi/")}
            apk_crc = new.testzip()
        expected_apk_delta = (["AndroidManifest.xml", "classes.dex"]
                              if ITERATION == "v2" else ["classes.dex"])
        check("apk_delta_expected", apk_delta == expected_apk_delta, apk_delta)
        compiled_tokens = list(tokens[2:])
        if ITERATION == "v2":
            compiled_tokens.extend((
                "RockboxWheel:vendor-haptic suppress",
                "RockboxWheel:vendor-haptic restore",
            ))
        check("compiled_diagnostics_present",
              apk_crc is None
              and all(token.encode() in dex for token in compiled_tokens),
              {"apk_crc": apk_crc, "dex_sha256": digest(dex)})
        check("accepted_native_payloads_preserved",
              old_native == new_native
              and librockbox.read_bytes() == new_native["lib/armeabi/librockbox.so"]
              and libmisc.read_bytes() == new_native["lib/armeabi/libmisc.so"],
              {name: digest(data) for name, data in new_native.items()})
        base_full = (WORK / "rockbox-android-y2-beta2-time-date-v2"
                     / "rockbox-y2-beta2-time-date-v2-full.zip")
        check("accepted_resources_preserved",
              built_full.read_bytes() == base_full.read_bytes()
              and libmisc.read_bytes() == built_full.read_bytes(),
              file_digest(built_full))

        stat = debugfs(debugfs_path, raw, "stat /app/Rockbox.apk", temp)
        check("embedded_apk_mode", "Mode:  0644" in stat, stat.splitlines()[0:3])

    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    check("system_filesystem_clean",
          all(f"Pass {number}:" in fsck_text for number in range(1, 6))
          and not any(token in fsck_text.lower()
                      for token in ("unexpected inconsistency", "corrupt", "error")),
          fsck_text.strip().splitlines()[-1])

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": f"{STEM}-test",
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
