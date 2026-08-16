#!/usr/bin/env python3
"""Focused offline gate for the local-only Y2 V90 test candidate."""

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
    / "rockbox-android-y2-v90-time-seek-controls"
    / "rockbox-y2-v90-time-seek-controls.apk"
)
STABLE_APK = (
    ROOT / "12_build_outputs" / "rockbox-android-y2-v65"
    / "rockbox-y2-v65-android-unplug-reassert.apk"
)
SYSTEM_DIR = (
    ROOT / "build-intermediates"
    / "y2-rockbox-system-prototype-v90-time-seek-controls"
)
LOG_DIR = ROOT / "Progress logs" / "v90-offline-validation"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load(
    "v90_full_builder",
    ROOT / "00_tools" / "build_y2_v90_innioasis_updater_full.py",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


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

    manifest_source = (SOURCE / "android" / "AndroidManifest.xml").read_text()
    service = (
        SOURCE / "android" / "src" / "org" / "rockbox"
        / "RockboxService.java"
    ).read_text()
    marker = (
        SOURCE / "android" / "src" / "org" / "rockbox"
        / "Y2Marker.java"
    ).read_text()
    keymap = (SOURCE / "apps" / "keymaps" / "keymap-android.c").read_text()
    button = (
        SOURCE / "firmware" / "target" / "hosted" / "android"
        / "button-android.c"
    ).read_text()
    screens = (SOURCE / "apps" / "screens.c").read_text()
    framebuffer = (
        SOURCE / "android" / "src" / "org" / "rockbox"
        / "RockboxFramebuffer.java"
    ).read_text()
    external_apps = (
        SOURCE / "android" / "src" / "org" / "rockbox" / "Helper"
        / "ExternalAppsManager.java"
    ).read_text()
    external_bridge = (
        SOURCE / "firmware" / "target" / "hosted" / "android"
        / "external-apps-android.c"
    ).read_text()
    main_menu = (SOURCE / "apps" / "menus" / "main_menu.c").read_text()
    pictureflow_source = (
        SOURCE / "apps" / "plugins" / "pictureflow" / "pictureflow.c"
    ).read_text()

    check(
        "source_uses_restricted_android_clock_api",
        'android.permission.SET_TIME' in manifest_source
        and "AlarmManager" in service
        and "alarmManager.setTime(requestedMillis)" in service
        and "Shell.SU.run" not in service,
        "SET_TIME + AlarmManager with no restored root shell",
    )
    check(
        "source_has_time_result_and_sd_diagnostics",
        "RockboxTime:request" in service
        and "RockboxTime:result" in service
        and "Time and date saved" in screens
        and "Time/date not saved" in screens,
        "request/result marker plus truthful UI status",
    )
    check(
        "source_has_v90_distinct_marker",
        'BUILD_VERSION = "90-test-feature-suite"' in marker
        and "y2_rockbox_v90_time_seek_controls_marker.txt" in marker,
        "local test build cannot be confused with V88",
    )
    check(
        "source_has_seek_repeat_and_stop_mappings",
        "button &= ~BUTTON_REL;" in button
        and keymap.count("ACTION_WPS_STOPSEEK") >= 4
        and "BUTTON_DPAD_RIGHT|BUTTON_REPEAT" in keymap
        and "BUTTON_DPAD_LEFT|BUTTON_REPEAT" in keymap,
        "DPAD/media seek start and stop paths",
    )
    check(
        "source_has_pictureflow_center_hold_menu",
        "RockboxButton:center-long-press dispatched" in framebuffer
        and "buttonHandlerRepeat(CENTER_KEYCODE)" in framebuffer
        and "CONFIG_KEYPAD == ANDROID_PAD" in pictureflow_source
        and (
            "{PF_MENU,         BUTTON_DPAD_CENTER|BUTTON_REPEAT,"
            " BUTTON_NONE}"
        ) in pictureflow_source,
        "delayed Y2 centre hold maps only to PictureFlow PF_MENU",
    )
    check(
        "source_has_resolved_bluetooth_launcher",
        "android_bluetooth_settings_launch()" in main_menu
        and 'system("am start -a android.settings.BLUETOOTH_SETTINGS")'
        not in main_menu
        and "launchBluetoothSettings" in external_bridge
        and "BluetoothSettings:resolved route=" in external_apps
        and "BluetoothSettings:started route=" in external_apps
        and "BluetoothSettings:failed all routes" in external_apps
        and "Could not open Bluetooth settings" in main_menu,
        "JNI/Java resolved-intent path with fallbacks, diagnostics and UI failure",
    )

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        binary_manifest = archive.read("AndroidManifest.xml")
        rockbox_so = archive.read("lib/armeabi/librockbox.so")
        resources = archive.read("lib/armeabi/libmisc.so")
    required_dex = (
        b"y2_rockbox_v90_time_seek_controls_marker.txt",
        b"RockboxTime:request",
        b"RockboxTime:result",
        b"RockboxButton:repeat-start",
        b"RockboxButton:center-long-press dispatched",
        b"BluetoothSettings:request source=rockbox-settings-menu",
        b"BluetoothSettings:resolved route=",
        b"BluetoothSettings:started route=",
        b"BluetoothSettings:failed all routes",
    )
    check(
        "apk_crc_and_java_tokens",
        apk_bad is None and all(token in dex for token in required_dex),
        {"crc": apk_bad, "required_tokens": len(required_dex)},
    )
    check(
        "apk_requests_set_time",
        "android.permission.SET_TIME".encode("utf-16le") in binary_manifest,
        "binary Android manifest contains SET_TIME",
    )
    check(
        "apk_contains_native_time_feedback",
        b"Time and date saved" in rockbox_so
        and b"Time/date not saved" in rockbox_so
        and b"Could not open Bluetooth settings" in rockbox_so
        and b"am start -a android.settings.BLUETOOTH_SETTINGS"
        not in rockbox_so,
        sha256_bytes(rockbox_so),
    )
    with zipfile.ZipFile(io.BytesIO(resources)) as resource_zip:
        snazz = resource_zip.read(".rockbox/wps/SNAZZ3.wps")
        pictureflow = resource_zip.read(
            ".rockbox/rocks/demos/pictureflow.rock")
    check(
        "snazz3_has_no_touch_control_override",
        b"%T" not in snazz and b"seeking_icon.bmp" in snazz,
        "SNAZZ3 is visual and contains a seeking indicator",
    )
    with zipfile.ZipFile(STABLE_APK) as stable_archive:
        stable_resources = stable_archive.read("lib/armeabi/libmisc.so")
    with zipfile.ZipFile(io.BytesIO(stable_resources)) as stable_resource_zip:
        stable_pictureflow = stable_resource_zip.read(
            ".rockbox/rocks/demos/pictureflow.rock")
    check(
        "apk_contains_rebuilt_pictureflow_plugin",
        pictureflow != stable_pictureflow,
        {
            "stable_sha256": sha256_bytes(stable_pictureflow),
            "v90_sha256": sha256_bytes(pictureflow),
        },
    )

    old_native = native_payloads(STABLE_APK)
    new_native = native_payloads(APK)
    rockbox_library = "lib/armeabi/librockbox.so"
    changed_native = sorted(
        name for name in old_native
        if old_native[name] != new_native.get(name)
    )
    allowed_native_changes = {
        "lib/armeabi/libmisc.so",
        rockbox_library,
    }
    check(
        "only_core_and_resource_native_payloads_changed",
        rockbox_library in changed_native
        and set(changed_native).issubset(allowed_native_changes),
        changed_native,
    )

    check(
        "system_contains_exact_test_apk",
        (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
        sha256(APK),
    )
    e2fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    check(
        "system_filesystem_clean",
        all(f"Pass {number}:" in e2fsck_text for number in range(1, 6))
        and "UNEXPECTED INCONSISTENCY" not in e2fsck_text,
        e2fsck_text.strip().splitlines()[-1],
    )

    expected_names = {
        *builder.FIRMWARE_FILES,
        "V90-READ-ME-FIRST.txt",
        "y2-v90-time-seek-controls-innioasis-full.json",
    }
    with zipfile.ZipFile(builder.OUT) as archive:
        names = archive.namelist()
        package_bad = archive.testzip()
        data = {name: archive.read(name) for name in names}
    package_manifest = json.loads(
        data["y2-v90-time-seek-controls-innioasis-full.json"])
    check(
        "full_package_crc_unique_exact_members",
        package_bad is None
        and len(names) == len(set(names))
        and set(names) == expected_names,
        {"crc": package_bad, "members": len(names)},
    )
    with zipfile.ZipFile(builder.BASE) as archive:
        base_data = {
            name: archive.read(name)
            for name in builder.FIRMWARE_FILES
        }
    changed = [
        name for name in builder.FIRMWARE_FILES
        if data[name] != base_data[name]
    ]
    check(
        "only_system_partition_changed_from_accepted_v88",
        changed == ["system.img"],
        changed,
    )
    check(
        "package_system_is_exact_v90_system",
        data["system.img"] == builder.V90_SYSTEM.read_bytes(),
        sha256_bytes(data["system.img"]),
    )
    selected = builder.v88.v87.v86.v85.parse_selected(
        data["MT6582_Android_scatter.txt"])
    check(
        "full_stock_scatter_selects_all_12_images",
        selected == builder.EXPECTED_SELECTED
        and all(name in data for name in selected.values()),
        sorted(selected),
    )
    check(
        "manifest_binds_all_image_hashes",
        all(
            sha256_bytes(data[name])
            == package_manifest["image_sha256"][name]
            for name in builder.FIRMWARE_FILES
            if name != "MT6582_Android_scatter.txt"
        ),
        package_manifest["changed_from_v88"],
    )

    syntax_results = {}
    for script in (
        ROOT / "00_tools" / "build_rockbox_y2_v90_time_seek_controls_wsl.sh",
        ROOT / "00_tools" / "build_y2_rockbox_v90_system.sh",
    ):
        result = subprocess.run(
            ["wsl", "bash", "-n", "-"],
            input=script.read_bytes(), capture_output=True,
        )
        syntax_results[script.name] = {
            "exit": result.returncode,
            "stderr": result.stderr.decode(
                "utf-8", errors="replace").strip(),
        }
    check(
        "build_script_shell_syntax",
        all(item["exit"] == 0 for item in syntax_results.values()),
        syntax_results,
    )

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "candidate": "V90 local feature test",
        "status": "pass" if passed == total else "fail",
        "passed": passed,
        "total": total,
        "apk": {"path": str(APK), "sha256": sha256(APK)},
        "package": {
            "path": str(builder.OUT),
            "sha256": sha256(builder.OUT),
        },
        "checks": checks,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# V90 Offline Validation",
        "",
        f"Result: **{passed}/{total} checks passed**",
        "",
    ]
    for name, item in checks.items():
        lines.append(
            f"- [{'x' if item['passed'] else ' '}] `{name}`: "
            f"{item['detail']}"
        )
    (LOG_DIR / "validation.md").write_text(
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
