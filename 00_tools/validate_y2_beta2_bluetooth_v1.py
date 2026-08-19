#!/usr/bin/env python3
"""Focused offline validation for the Beta 2 Bluetooth V1 candidate."""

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
STEM = "beta2-07-bluetooth-v1"
BASE = WORK / "beta2-06-wheel-vibration-v2-test.zip"
PACKAGE = WORK / f"{STEM}-test.zip"
SYSTEM_DIR = WORK / f"{STEM}-system"
BASE_RAW = WORK / "beta2-06-wheel-vibration-v2-system/system.raw.img"
ANDROID_DIR = WORK / "rockbox-android-y2-beta2-bluetooth-v1"
SOURCE_ROOT = ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
ANDROID_MANIFEST = ROOT / "11_rockbox_android/rockbox-y1/android/AndroidManifest.xml"
REPORT = WORK / f"{STEM}-focused-validation.json"
EXPECTED_BASE_SHA256 = "1FB76BB4147EEE86F143B6FE689C9FBFEFDFEC2CE09AB26AB265B998EF407CC0"
EXPECTED_PACKAGE_SHA256 = "E96F8D29BC80DC0876794293A9384EF7530CF62FFB3FB38AFA7354F5A0413C76"
EXPECTED_APK_SHA256 = "ABFE9C2DFF7AF069C47430792EC314D63B5F6AF82432EF45EC7F35F5C5F25808"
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

    package_manifest = json.loads(candidate[f"{STEM}-test.json"])
    hashes_match = all(
        package_manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES)
    check("manifest_scope_and_hashes",
          package_manifest.get("branch") == "beta2/07-bluetooth"
          and package_manifest.get("iteration") == "v1"
          and package_manifest.get("changed_from_wheel_v2") == ["system.img"]
          and hashes_match,
          {"branch": package_manifest.get("branch"),
           "hashes_match": hashes_match})

    external_apps = (SOURCE_ROOT / "Helper/ExternalAppsManager.java").read_text(
        encoding="utf-8")
    service = (SOURCE_ROOT / "RockboxService.java").read_text(encoding="utf-8")
    pcm = (SOURCE_ROOT / "RockboxPCM.java").read_text(encoding="utf-8")
    media = (SOURCE_ROOT / "Helper/MediaButtonReceiver.java").read_text(
        encoding="utf-8")
    marker = (SOURCE_ROOT / "Y2Marker.java").read_text(encoding="utf-8")
    android_manifest = ANDROID_MANIFEST.read_text(encoding="utf-8")
    bluetooth_method = external_apps.split(
        "public boolean launchBluetoothSettings()", 1)[1].split(
        "public boolean launchFMRadio()", 1)[0]

    settings_tokens = (
        "prepareBluetoothIntent(intent)",
        "context.startActivity(intent)",
        "BluetoothSettings:reject unresolved route=",
        "BluetoothSettings:started route=",
    )
    check("foreground_settings_launch_source",
          all(token in bluetooth_method for token in settings_tokens)
          and "launchAfterInputRelease" not in bluetooth_method,
          {token: token in bluetooth_method for token in settings_tokens}
          | {"delayed_launch_absent":
             "launchAfterInputRelease" not in bluetooth_method})
    check("activity_context_and_safe_fallback_source",
          "Activity activity = getActivity()" in service
          and "new ExternalAppsManager(launchContext)" in service
          and "BluetoothSettings:launch context=" in service
          and "context instanceof Activity" in external_apps,
          "foreground Activity preferred; NEW_TASK retained for service fallback")

    route_tokens = (
        "android.bluetooth.a2dp.profile.action.CONNECTION_STATE_CHANGED",
        "android.bluetooth.a2dp.action.CONNECTION_STATE_CHANGED",
        "android.bluetooth.a2dp.action.SINK_STATE_CHANGED",
        "BluetoothAdapter.ACTION_STATE_CHANGED",
        "BluetoothAudio:wired fallback applied",
        "lastA2dpConnected",
    )
    check("a2dp_and_wired_fallback_source",
          all(token in pcm for token in route_tokens),
          {token: token in pcm for token in route_tokens})
    media_tokens = (
        "BluetoothMedia:key action=",
        "BluetoothMedia:key-up handled=",
        "RockboxFramebuffer.buttonHandler",
        "key == null",
    )
    check("bluetooth_media_controls_source",
          all(token in media for token in media_tokens),
          {token: token in media for token in media_tokens})
    check("build_identity_source",
          "beta2-07-bluetooth-v1" in marker
          and 'android:versionCode="106"' in android_manifest
          and 'android:versionName="1.0-beta2-07-bluetooth-v1"' in android_manifest,
          "Bluetooth V1 marker and manifest identity")

    debugfs_path = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    simg2img_path = tool("simg2img", "/opt/homebrew/bin/simg2img")
    with tempfile.TemporaryDirectory(prefix="y2-bluetooth-v1-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run([simg2img_path, str(sparse), str(raw)], check=True,
                       capture_output=True, text=True)
        check("packaged_sparse_matches_validated_raw",
              file_digest(raw) == package_manifest["system"]["system_raw_sha256"],
              file_digest(raw))

        apk = temp / "Rockbox.apk"
        base_apk = temp / "Rockbox.base.apk"
        librockbox = temp / "librockbox.so"
        libmisc = temp / "libmisc.so"
        debugfs(debugfs_path, raw, "dump /app/Rockbox.apk Rockbox.apk", temp)
        debugfs(debugfs_path, raw, "dump /lib/librockbox.so librockbox.so", temp)
        debugfs(debugfs_path, raw, "dump /lib/libmisc.so libmisc.so", temp)
        debugfs(debugfs_path, BASE_RAW,
                "dump /app/Rockbox.apk Rockbox.base.apk", temp)

        built_apk = ANDROID_DIR / "rockbox-y2-beta2-bluetooth-v1.apk"
        built_full = ANDROID_DIR / "rockbox-y2-beta2-bluetooth-v1-full.zip"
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
        check("apk_delta_expected",
              apk_delta == ["AndroidManifest.xml", "classes.dex"], apk_delta)
        compiled_tokens = (
            b"beta2-07-bluetooth-v1",
            b"BluetoothSettings:launch context=",
            b"BluetoothSettings:reject unresolved route=",
            b"BluetoothSettings:started route=",
            b"BluetoothAudio:wired fallback applied",
            b"BluetoothMedia:key-up handled=",
        )
        check("compiled_diagnostics_present",
              apk_crc is None and all(token in dex for token in compiled_tokens),
              {"apk_crc": apk_crc, "dex_sha256": digest(dex)})
        check("accepted_native_payloads_preserved",
              old_native == new_native
              and librockbox.read_bytes() == new_native["lib/armeabi/librockbox.so"]
              and libmisc.read_bytes() == new_native["lib/armeabi/libmisc.so"],
              {name: digest(data) for name, data in new_native.items()})
        base_full = (WORK / "rockbox-android-y2-beta2-wheel-v2"
                     / "rockbox-y2-beta2-wheel-v2-full.zip")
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
