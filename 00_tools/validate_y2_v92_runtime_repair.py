#!/usr/bin/env python3
"""Focused offline validation for the local-only Y2 V92 candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "11_rockbox_android" / "rockbox-y1"
APK = (
    ROOT / "build-intermediates"
    / "rockbox-android-y2-v92-runtime-repair"
    / "rockbox-y2-v92-runtime-repair.apk"
)
STABLE_APK = (
    ROOT / "12_build_outputs" / "rockbox-android-y2-v65"
    / "rockbox-y2-v65-android-unplug-reassert.apk"
)
SYSTEM_DIR = (
    ROOT / "build-intermediates"
    / "y2-rockbox-system-prototype-v92-runtime-repair"
)
LOG_DIR = ROOT / "Progress logs" / "v92-offline-validation"


def load(path: Path):
    spec = importlib.util.spec_from_file_location("v92_builder", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load(ROOT / "00_tools" / "build_y2_v92_innioasis_updater_full.py")


def sha256(data_or_path) -> str:
    digest = hashlib.sha256()
    if isinstance(data_or_path, (bytes, bytearray)):
        digest.update(data_or_path)
    else:
        with Path(data_or_path).open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
    return digest.hexdigest().upper()


def apk_member(path: Path, name: str) -> bytes:
    with zipfile.ZipFile(path) as archive:
        return archive.read(name)


def native_payloads(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        return {
            name: archive.read(name)
            for name in archive.namelist()
            if name.startswith("lib/armeabi/") and name.endswith(".so")
        }


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    manifest = (SOURCE / "android" / "AndroidManifest.xml").read_text()
    marker = (
        SOURCE / "android/src/org/rockbox/Y2Marker.java").read_text()
    service = (
        SOURCE / "android/src/org/rockbox/RockboxService.java").read_text()
    framebuffer = (
        SOURCE / "android/src/org/rockbox/RockboxFramebuffer.java").read_text()
    external = (
        SOURCE / "android/src/org/rockbox/Helper/ExternalAppsManager.java"
    ).read_text()
    button = (
        SOURCE / "firmware/target/hosted/android/button-android.c").read_text()
    rtc = (SOURCE / "firmware/target/hosted/rtc.c").read_text()
    time_menu = (SOURCE / "apps/menus/time_menu.c").read_text()
    keymap = (SOURCE / "apps/keymaps/keymap-android.c").read_text()
    settings = (SOURCE / "apps/settings_list.c").read_text()
    main_menu = (SOURCE / "apps/menus/main_menu.c").read_text()
    system_builder = (
        ROOT / "00_tools/build_y2_rockbox_v92_system.sh").read_text()

    check(
        "source_has_v92_identity_and_version",
        'android:versionCode="92"' in manifest
        and 'android:versionName="1.0-v92"' in manifest
        and 'BUILD_VERSION = "92-runtime-repair"' in marker
        and "y2_rockbox_v92_runtime_repair_marker.txt" in marker
        and "NativeCore:ready build=92 versionCode=92" in service
        and "reportNativeCoreReady" in button,
        "versionCode 92 plus Java/native runtime identity",
    )
    check(
        "source_time_saves_once_through_service",
        "set_time(&tm)" in time_menu
        and "Time and date saved" in time_menu
        and "Time/date not saved" in time_menu
        and '"setSystemTime"' in rtc
        and "CallBooleanMethod" in rtc
        and "public boolean setSystemTime" in service
        and "alarmManager.setTime(requestedMillis)" in service
        and "RockboxTime:request" in service
        and "RockboxTime:result" in service,
        "single post-editor JNI save with permission/result/readback logging",
    )
    check(
        "source_seek_has_complete_sequence",
        "button_queue_post(base_button, 0)" in button
        and "button_queue_post(base_button | BUTTON_REL, 0)" in button
        and "button_queue_post(button | BUTTON_REPEAT, 0)" in button
        and "BUTTON_DPAD_RIGHT|BUTTON_REPEAT" in keymap
        and "BUTTON_DPAD_LEFT|BUTTON_REPEAT" in keymap
        and keymap.count("ACTION_WPS_STOPSEEK") >= 4
        and "BUTTON_DPAD_RIGHT }" in keymap
        and "BUTTON_DPAD_LEFT }" in keymap,
        "press/repeat/release plus separate short-skip and stop-seek mappings",
    )
    check(
        "source_centre_press_no_longer_opens_root_menu",
        "ACTION_WPS_PLAY,          BUTTON_DPAD_CENTER|BUTTON_REL" in keymap
        and "ACTION_WPS_MENU,          BUTTON_MENU|BUTTON_REL" in keymap
        and "ACTION_WPS_MENU,          BUTTON_DPAD_CENTER|BUTTON_REL"
        not in keymap,
        "centre toggles playback; the dedicated menu key owns the WPS menu",
    )
    haptic_durations = "0,25,40,55,70,90,115,140,170,195,220"
    check(
        "source_haptic_setting_is_previewed_bounded_and_distinct",
        "LANG_WHEEL_VIBRATIONS, 5" in settings
        and haptic_durations in settings
        and "android_haptic_setting_apply" in settings
        and "android_haptic_setting_apply" in button
        and "global_settings.wheel_vibration_intensity, 0" in button
        and "0, 25, 40, 55, 70, 90, 115, 140, 170, 195, 220"
        in framebuffer
        and "hasVibrator" in framebuffer
        and "HapticFeedback:request setting_index=" in framebuffer,
        "0 ms off plus clearly separated bounded previews and diagnostics",
    )
    check(
        "source_bluetooth_has_direct_and_fallback_routes",
        "android_bluetooth_settings_launch()" in main_menu
        and "Could not open Bluetooth settings" in main_menu
        and "Settings.ACTION_BLUETOOTH_SETTINGS" in external
        and "Settings.ACTION_WIRELESS_SETTINGS" in external
        and "Settings.ACTION_SETTINGS" in external
        and "BluetoothSettings:resolved route=" in external
        and "BluetoothSettings:started route=" in external
        and "BluetoothSettings:failed all routes" in external,
        "JNI launch with Bluetooth, vendor component, wireless and settings routes",
    )
    check(
        "system_builder_installs_and_reads_back_native_core",
        '"$OUT/librockbox.so"' in system_builder
        and "/lib/librockbox.so" in system_builder
        and "librockbox.dump.so" in system_builder
        and "cmp librockbox.so librockbox.dump.so" in system_builder,
        "V92 replaces the Android 4.4 system-loaded librockbox.so",
    )

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        binary_manifest = archive.read("AndroidManifest.xml")
        resources = archive.read("lib/armeabi/libmisc.so")
        rockbox_so = archive.read("lib/armeabi/librockbox.so")
    dex_tokens = (
        b"y2_rockbox_v92_runtime_repair_marker.txt",
        b"NativeCore:ready build=92 versionCode=92",
        b"RockboxTime:request",
        b"BluetoothSettings:request source=rockbox-settings-menu",
        b"BluetoothSettings:trying route=wireless-action",
        b"HapticFeedback:request setting_index=",
    )
    check(
        "apk_crc_and_v92_java_tokens",
        apk_bad is None and all(token in dex for token in dex_tokens),
        {"crc": apk_bad, "tokens": len(dex_tokens)},
    )
    check(
        "apk_manifest_has_set_time",
        "android.permission.SET_TIME".encode("utf-16le") in binary_manifest,
        "binary manifest contains restricted system-clock permission",
    )
    native_tokens = (
        b"reportNativeCoreReady",
        b"Time and date saved",
        b"Time/date not saved",
        b"Could not open Bluetooth settings",
    )
    check(
        "apk_has_v92_native_feature_tokens",
        all(token in rockbox_so for token in native_tokens),
        sha256(rockbox_so),
    )
    with zipfile.ZipFile(io.BytesIO(resources)) as resource_zip:
        pictureflow = resource_zip.read(
            ".rockbox/rocks/demos/pictureflow.rock")
    with zipfile.ZipFile(STABLE_APK) as stable:
        stable_resources = stable.read("lib/armeabi/libmisc.so")
    with zipfile.ZipFile(io.BytesIO(stable_resources)) as stable_zip:
        old_pictureflow = stable_zip.read(
            ".rockbox/rocks/demos/pictureflow.rock")
    check(
        "apk_keeps_pictureflow_menu_repair",
        pictureflow != old_pictureflow,
        {"v92": sha256(pictureflow), "stable": sha256(old_pictureflow)},
    )

    old_native = native_payloads(STABLE_APK)
    new_native = native_payloads(APK)
    changed_native = sorted(
        name for name in old_native if old_native[name] != new_native.get(name)
    )
    check(
        "only_core_and_resource_native_payloads_changed",
        "lib/armeabi/librockbox.so" in changed_native
        and set(changed_native).issubset({
            "lib/armeabi/librockbox.so", "lib/armeabi/libmisc.so"}),
        changed_native,
    )

    system_apk = SYSTEM_DIR / "Rockbox.dump.apk"
    system_misc = SYSTEM_DIR / "libmisc.dump.so"
    system_core = SYSTEM_DIR / "librockbox.dump.so"
    check(
        "system_contains_exact_v92_apk",
        system_apk.read_bytes() == APK.read_bytes(),
        sha256(APK),
    )
    check(
        "system_contains_exact_v92_resource_library",
        system_misc.read_bytes() == apk_member(
            APK, "lib/armeabi/libmisc.so"),
        sha256(system_misc),
    )
    check(
        "system_contains_exact_v92_native_core",
        system_core.read_bytes() == rockbox_so,
        {
            "system": sha256(system_core),
            "apk": sha256(rockbox_so),
        },
    )
    fsck = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    check(
        "system_filesystem_passes_read_only_check",
        all(f"Pass {number}:" in fsck for number in range(1, 6))
        and "UNEXPECTED INCONSISTENCY" not in fsck,
        fsck.strip().splitlines()[-1],
    )
    sparse = json.loads((SYSTEM_DIR / "sparse_analysis.txt").read_text())
    check(
        "system_sparse_image_has_no_fill_chunks",
        sparse.get("has_fill_chunks") is False
        and "0xcac2" not in sparse.get("chunk_counts", {}),
        sparse.get("chunk_counts"),
    )

    expected_names = {
        *builder.FIRMWARE_FILES,
        "V92-READ-ME-FIRST.txt",
        "y2-v92-runtime-repair-innioasis-full.json",
    }
    with zipfile.ZipFile(builder.OUT) as archive:
        package_bad = archive.testzip()
        names = archive.namelist()
        data = {name: archive.read(name) for name in names}
    check(
        "package_crc_and_exact_members",
        package_bad is None
        and len(names) == len(set(names))
        and set(names) == expected_names,
        {"crc": package_bad, "members": len(names)},
    )
    with zipfile.ZipFile(builder.BASE) as archive:
        base = {
            name: archive.read(name) for name in builder.FIRMWARE_FILES}
    changed = [
        name for name in builder.FIRMWARE_FILES if data[name] != base[name]]
    check(
        "only_system_changed_from_accepted_v88",
        changed == ["system.img"],
        changed,
    )
    check(
        "package_contains_exact_v92_system",
        data["system.img"] == builder.V92_SYSTEM.read_bytes(),
        sha256(data["system.img"]),
    )

    syntax = {}
    for script in (
        "prepare_y2_v92_local_baselines.sh",
        "build_rockbox_y2_v92_runtime_repair_wsl.sh",
        "build_y2_rockbox_v92_system.sh",
    ):
        path = ROOT / "00_tools" / script
        result = subprocess.run(
            ["wsl", "bash", "-n", "-"], input=path.read_bytes(),
            capture_output=True)
        syntax[script] = result.returncode
    check(
        "shell_build_scripts_parse",
        all(code == 0 for code in syntax.values()),
        syntax,
    )

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "candidate": "V92 local runtime repair",
        "status": "pass" if passed == total else "fail",
        "passed": passed,
        "total": total,
        "apk": {"path": str(APK), "sha256": sha256(APK)},
        "system": {
            "path": str(builder.V92_SYSTEM),
            "sha256": sha256(builder.V92_SYSTEM),
        },
        "package": {"path": str(builder.OUT), "sha256": sha256(builder.OUT)},
        "checks": checks,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# V92 Offline Validation",
        "",
        f"Result: **{passed}/{total} checks passed**",
        "",
    ]
    for name, item in checks.items():
        mark = "x" if item["passed"] else " "
        lines.append(f"- [{mark}] `{name}`: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "passed": passed,
        "total": total,
        "report": str(LOG_DIR / "validation.json"),
    }, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
