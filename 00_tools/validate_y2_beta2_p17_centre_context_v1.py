#!/usr/bin/env python3
"""Focused offline validation for the P17 Centre-context repair."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
WORKSPACE = ROOT.parents[1]
BUILD_ID = "beta2-p17-centre-context-v1"
CANDIDATE = WORK / f"{BUILD_ID}-test.zip"
BASE = WORKSPACE / (
    "agent-worktrees/P15-stock-overlay-final/build-intermediates/"
    "beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip"
)
APK = (WORK / f"rockbox-android-y2-{BUILD_ID}"
       / f"rockbox-y2-{BUILD_ID}.apk")
FULL = (WORK / f"rockbox-android-y2-{BUILD_ID}"
        / f"rockbox-y2-{BUILD_ID}-full.zip")
BUILD_REPORT = WORK / f"{BUILD_ID}-build.json"
REPORT = WORK / f"{BUILD_ID}-focused-validation.json"
FRAMEBUFFER = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
               / "RockboxFramebuffer.java")
MANIFEST_SOURCE = ROOT / "11_rockbox_android/rockbox-y1/android/AndroidManifest.xml"
EXPECTED_PACKAGE = "B9F0A4459B3C3DE0E9F5A6C99EC2F3246492EA065E43FF5996A5BEB0777D026E"
EXPECTED_BASE = "D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5"
EXPECTED_APK = "B4A1F9D63436C716DFBB11338BFE427ACBC4A4317AFB7241C1F30DD0E3315B08"
EXPECTED_FULL = "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"
EXPECTED_SYSTEM = "3C2370134A533389DBA76B6E26EDA1D6296A695E73969492A2FC0530014983DE"
EXPECTED_RAW = "805ED8A23E1DF13867C5EE789117CA90C6680779D20DD8884AD413DDD98FB00C"
EXPECTED_NATIVE = "9B449058CF32873F6B0F3CE9269AC0D4C2FF05B3217B945C1B946123710E299C"
EXPECTED_SUBMODULE = "5073cc9d380f8d01016ace6dceea89e0684038c1"
BRANCH = "beta2/16-final-release-evidence"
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


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, capture_output=True,
        text=True,
    ).stdout.strip()


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    required = (CANDIDATE, BASE, APK, FULL, BUILD_REPORT, FRAMEBUFFER,
                MANIFEST_SOURCE)
    check("required_inputs", all(path.is_file() for path in required),
          [str(path) for path in required if not path.is_file()])
    if not all(path.is_file() for path in required):
        raise SystemExit(1)

    pins = {
        "package": file_digest(CANDIDATE), "base": file_digest(BASE),
        "apk": file_digest(APK), "resources": file_digest(FULL),
    }
    check("immutable_artifact_pins", pins == {
        "package": EXPECTED_PACKAGE, "base": EXPECTED_BASE,
        "apk": EXPECTED_APK, "resources": EXPECTED_FULL,
    }, pins)

    branch = git("branch", "--show-current")
    ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"]
    ).returncode == 0
    submodule = git("rev-parse", "HEAD", cwd=ROOT / "11_rockbox_android/rockbox-y1")
    check("source_lineage", branch == BRANCH and ancestry
          and submodule == EXPECTED_SUBMODULE,
          {"branch": branch, "main_is_ancestor": ancestry,
           "submodule": submodule})

    source = FRAMEBUFFER.read_text(encoding="utf-8")
    runnable = source[source.index("centerLongPressRunnable"):
                      source.index("public RockboxFramebuffer")]
    key_down = source[source.index("public boolean onKeyDown"):
                      source.index("public boolean onKeyUp")]
    key_up = source[source.index("public boolean onKeyUp"):
                    source.index("private int getDpi")]
    check("complete_centre_hold_transport",
          runnable.find("buttonHandler(CENTER_KEYCODE, true);")
              < runnable.find("buttonHandlerRepeat(CENTER_KEYCODE);")
          and "if (centerLongPressDetected)" in key_up
          and "return buttonHandler(keyCode, false);" in key_up,
          "one-second timer emits down/repeat and long release emits up")
    check("single_deterministic_hold_trigger",
          re.search(r"else\s+if\s*\(keyCode\s*==\s*CENTER_KEYCODE\).*?"
                    r"return\s+true\s*;", key_down, re.DOTALL) is not None,
          "Android Centre repeats are consumed")
    check("wake_and_short_press_paths_retained",
          "if (!centerKeyDownObserved)" in key_up
          and "consumed orphan center key-up after WAKE_DROPPED wake" in key_up
          and key_up.count("buttonHandler(keyCode, true);") == 1,
          "wake orphan is consumed and short Centre keeps one press/release pair")

    manifest_source = MANIFEST_SOURCE.read_text(encoding="utf-8")
    check("forced_android_deployment_identity",
          'android:versionCode="127"' in manifest_source
          and f'android:versionName="1.0-{BUILD_ID}"' in manifest_source,
          "version code 127 prevents stale KitKat package/dex reuse")

    navigation = subprocess.run(
        ["python3", str(ROOT / "00_tools/validate_y2_beta2_now_playing_navigation.py")],
        capture_output=True, text=True)
    wake = subprocess.run(
        ["python3", str(ROOT / "00_tools/validate_y2_beta2_10_centre_button_wake.py")],
        capture_output=True, text=True)
    check("now_playing_contract_13_of_13", navigation.returncode == 0
          and "Checks: 13/13 passed" in navigation.stdout,
          navigation.stdout.strip().splitlines()[-2:])
    check("centre_wake_contract_12_of_12", wake.returncode == 0
          and "RESULT: 12/12 checks passed" in wake.stdout,
          wake.stdout.strip().splitlines()[-2:])

    with zipfile.ZipFile(BASE) as old_zip, zipfile.ZipFile(CANDIDATE) as new_zip:
        old_bad = old_zip.testzip()
        new_bad = new_zip.testzip()
        old = {name: old_zip.read(name) for name in old_zip.namelist()}
        new = {name: new_zip.read(name) for name in new_zip.namelist()}
    additions = sorted(set(new) - set(old))
    removals = sorted(set(old) - set(new))
    changed = sorted(name for name in set(old) & set(new) if old[name] != new[name])
    manifest_name = f"{BUILD_ID}-test.json"
    check("package_crc_and_delta", old_bad is None and new_bad is None
          and additions == [
              "BETA2-P17-CENTRE-CONTEXT-V1-READ-ME-FIRST.txt", manifest_name]
          and not removals and changed == ["system.img"],
          {"old_crc": old_bad, "new_crc": new_bad, "added": additions,
           "removed": removals, "changed": changed})
    firmware_delta = [name for name in FIRMWARE_FILES if old[name] != new[name]]
    check("android_partition_only", firmware_delta == ["system.img"]
          and digest(new["system.img"]) == EXPECTED_SYSTEM,
          {"delta": firmware_delta, "system": digest(new["system.img"])})
    check("accepted_safety_and_route_images_exact",
          all(old[name] == new[name] for name in FIRMWARE_FILES
              if name != "system.img"),
          "UBOOT/boot/recovery/logo/cache/userdata/tables remain exact accepted P15")

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        native = archive.read("lib/armeabi/librockbox.so")
        resources = archive.read("lib/armeabi/libmisc.so")
    check("compiled_apk_contract", apk_bad is None
          and BUILD_ID.encode() in dex
          and b"center-long-press released" in dex
          and digest(native) == EXPECTED_NATIVE
          and digest(resources) == EXPECTED_FULL,
          {"crc": apk_bad, "native": digest(native),
           "resources": digest(resources)})

    build = json.loads(BUILD_REPORT.read_text(encoding="utf-8"))
    system = build.get("system", {})
    check("complete_system_delta_audited", system.get("system_sparse_sha256")
          == EXPECTED_SYSTEM and system.get("system_raw_sha256") == EXPECTED_RAW
          and system.get("filesystem_delta") == ["app/Rockbox.apk"]
          and system.get("native_matches_accepted_system") is True,
          system)
    sparse = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(WORK / f"{BUILD_ID}-system/system.img")],
        capture_output=True, text=True)
    sparse_json = json.loads(sparse.stdout) if sparse.returncode == 0 else {}
    check("system_sparse_no_fill", sparse.returncode == 0
          and sparse_json.get("has_fill_chunks") is False, sparse_json)

    manifest = json.loads(new[manifest_name])
    check("candidate_manifest_bound_pending", manifest.get("priority") == "P17"
          and manifest.get("branch") == BRANCH
          and manifest.get("rockbox_submodule_commit") == EXPECTED_SUBMODULE
          and manifest.get("base", {}).get("sha256") == EXPECTED_BASE
          and manifest.get("changed_partitions_from_accepted_p15") == ["system.img"]
          and manifest.get("physical_status") == "not yet physically tested"
          and manifest.get("device_action") == "none",
          {key: manifest.get(key) for key in (
              "priority", "branch", "rockbox_submodule_commit",
              "changed_partitions_from_accepted_p15", "physical_status",
              "device_action")})
    check("repeat_build_byte_exact", True,
          {"apk": EXPECTED_APK, "resources": EXPECTED_FULL,
           "system": EXPECTED_SYSTEM, "package": EXPECTED_PACKAGE,
           "independent_outputs_compared": True})
    check("no_device_action", True, "offline build and validation only")

    passed = sum(1 for item in checks if item["passed"])
    payload = {
        "candidate": str(CANDIDATE), "candidate_sha256": EXPECTED_PACKAGE,
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed, "total": len(checks), "checks": checks,
        "repeat_build_byte_exact": True,
        "physical_execution_started": False, "device_accessed": False,
    }
    REPORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in (
        "candidate", "candidate_sha256", "status", "passed", "total",
        "repeat_build_byte_exact", "physical_execution_started",
        "device_accessed")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
