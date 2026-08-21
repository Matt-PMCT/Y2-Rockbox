#!/usr/bin/env python3
"""Focused offline validation for Beta 2 item 4 v2."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-01-boot-feedback-v6-recovery-test.zip"
PACKAGE = WORK / "beta2-04-overlay-v2-test.zip"
APK = (WORK / "rockbox-android-y2-v99-runtime-completion"
       / "rockbox-y2-v99-runtime-completion.apk")
SYSTEM_DIR = WORK / "y2-rockbox-system-prototype-v99-runtime-completion"
SYSTEM = SYSTEM_DIR / "system.img"
SOURCE = ROOT / "11_rockbox_android" / "rockbox-y1"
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


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    activity = (SOURCE / "android/src/org/rockbox/RockboxActivity.java").read_text()
    manifest_source = (SOURCE / "android/AndroidManifest.xml").read_text()
    check("focused_source_scope",
          "Y2_FULLSCREEN_UI_FLAGS" in activity
          and 'applyFullscreenUi("onResume")' in activity
          and 'applyFullscreenUi("window-focus")' in activity
          and "ColorDrawable(Color.BLACK)" in activity
          and "verifiedMountedReturn" in activity
          and "live mounted storage overrides" in activity
          and 'android:theme="@android:style/Theme.Black.NoTitleBar.Fullscreen"'
              in manifest_source,
          "black fullscreen ownership plus live-mounted USB-return recovery")

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
    dex_tokens = (
        b"beta2-04-overlay-v2", b"fullscreen surface owner reason=",
        b"window-focus", b"verifiedMountedReturn=",
        b"live mounted storage overrides stale cross-process return event",
    )
    missing = [token.decode() for token in dex_tokens if token not in dex]
    check("apk_identity_and_bytecode", apk_bad is None and not missing,
          {"crc": apk_bad, "missing": missing, "sha256": sha256(APK)})

    aapt = subprocess.run([
        "docker", "run", "--rm", "--platform", "linux/amd64",
        "-v", f"{ROOT}:/workspace/y2-rbox", "y2-legacy-android:20260804",
        "/opt/android/android-sdk/build-tools/19.1.0/aapt", "dump", "xmltree",
        "/workspace/y2-rbox/build-intermediates/rockbox-android-y2-v99-runtime-completion/rockbox-y2-v99-runtime-completion.apk",
        "AndroidManifest.xml",
    ], capture_output=True, text=True, timeout=60)
    check("apk_fullscreen_manifest",
          aapt.returncode == 0
          and 'android:name(0x01010003)=".RockboxActivity"' in aapt.stdout
          and "android:theme(0x01010000)=@0x103000a" in aapt.stdout,
          {"returncode": aapt.returncode})

    system_checks = [
        (SYSTEM_DIR / "Rockbox.v99.apk").read_bytes() == APK.read_bytes(),
        (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
    ]
    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    sparse = subprocess.run([
        sys.executable, str(ROOT / "00_tools/y2_sparse_compat.py"), str(SYSTEM)
    ], capture_output=True, text=True, timeout=60)
    sparse_json = json.loads(sparse.stdout) if sparse.returncode == 0 else {}
    check("system_exact_readback_and_filesystem",
          all(system_checks)
          and "filesystem error" not in fsck_text.lower()
          and sparse.returncode == 0
          and sparse_json.get("has_fill_chunks") is False,
          {"exact_apk_readbacks": system_checks, "system_sha256": sha256(SYSTEM),
           "sparse": sparse_json})

    with zipfile.ZipFile(BASE) as base_archive, zipfile.ZipFile(PACKAGE) as package:
        base = {name: base_archive.read(name) for name in FIRMWARE_FILES}
        current = {name: package.read(name) for name in FIRMWARE_FILES}
        package_bad = package.testzip()
        package_manifest = json.loads(package.read("beta2-04-overlay-v2-test.json"))
    changed = [name for name in FIRMWARE_FILES if base[name] != current[name]]
    hashes_match = all(package_manifest["image_sha256"].get(name)
                       == sha256_bytes(current[name]) for name in FIRMWARE_FILES)
    check("package_scope_and_integrity",
          package_bad is None and changed == ["system.img"] and hashes_match
          and current["system.img"] == SYSTEM.read_bytes(),
          {"crc": package_bad, "changed_from_v6": changed,
           "hashes_match": hashes_match, "package_sha256": sha256(PACKAGE)})

    preserved = [name for name in FIRMWARE_FILES if name != "system.img"
                 and base[name] == current[name]]
    check("accepted_boot_storage_and_userdata_preserved",
          len(preserved) == len(FIRMWARE_FILES) - 1
          and all(name in preserved for name in (
              "boot.img", "recovery.img", "lk.bin", "userdata.img", "cache.img")),
          preserved)

    passed = sum(1 for result in results if result["passed"])
    report = {"candidate": "beta2-04-overlay-v2-test",
              "passed": passed, "total": len(results), "checks": results,
              "device_action": "none"}
    (WORK / "beta2-04-overlay-v2-focused-validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
