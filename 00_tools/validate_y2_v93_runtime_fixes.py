#!/usr/bin/env python3
"""Focused offline validation for the local-only Y2 V93 candidate."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOT = ROOT / "11_rockbox_android" / "rockbox-y1"

required_source_tokens = {
    SOURCE_ROOT / "firmware/target/hosted/android/system-android.c": (
        "AttachCurrentThread",
        "NewGlobalRef(env, this)",
        "NewGlobalRef(env, local_class)",
    ),
    SOURCE_ROOT / "firmware/target/hosted/rtc.c": (
        '"native-entry"',
        '"native-jni-failure"',
        "getJavaEnvironment()",
    ),
    SOURCE_ROOT / "android/src/org/rockbox/RockboxPCM.java": (
        "BluetoothProfile.A2DP",
        "setBluetoothA2dpOn(true)",
        "BluetoothAudio:route before",
        "BluetoothAudio:route after",
    ),
    SOURCE_ROOT / "android/src/org/rockbox/RockboxActivity.java": (
        'refreshBluetoothRoute("activity-resume")',
    ),
    SOURCE_ROOT / "firmware/target/hosted/android/button-android.c": (
        "global_settings.wheel_vibration_intensity = setting_index",
        "getJavaEnvironment(), RockboxService_class, setting_index, -1",
    ),
    SOURCE_ROOT / "android/src/org/rockbox/RockboxFramebuffer.java": (
        '"setting-preview"',
        'source=" + source',
    ),
}

for path, tokens in required_source_tokens.items():
    content = path.read_text(encoding="utf-8")
    missing = [token for token in tokens if token not in content]
    if missing:
        raise SystemExit(f"V93 source preflight failed for {path}: {missing}")

source = ROOT / "00_tools" / "validate_y2_v92_runtime_repair.py"
text = source.read_text(encoding="utf-8")
text = text.replace("runtime_repair", "runtime_fixes")
text = text.replace("runtime-repair", "runtime-fixes")
text = text.replace("v92", "v93").replace("V92", "V93")
text = text.replace('versionCode="92"', 'versionCode="93"')
text = text.replace(
    'BUILD_VERSION = "92-runtime-fixes"',
    'BUILD_VERSION = "93-runtime-fixes"',
)
text = text.replace(
    "NativeCore:ready build=92 versionCode=92",
    "NativeCore:ready build=93 versionCode=93",
)
text = text.replace(
    "versionCode 92 plus Java/native runtime identity",
    "versionCode 93 plus Java/native runtime identity",
)
text = text.replace(
    "HapticFeedback:request setting_index=",
    "HapticFeedback:request source=",
)
text = text.replace(
    'ROOT / "00_tools/build_y2_rockbox_v93_system.sh"',
    'ROOT / "00_tools/build_y2_rockbox_v92_system.sh"',
)
text = text.replace(
    '"prepare_y2_v93_local_baselines.sh",',
    '"prepare_y2_v92_local_baselines.sh",',
)
text = text.replace(
    '"source_bluetooth_has_direct_and_fallback_routes",',
    '"source_bluetooth_settings_and_a2dp_route_repair",',
)
text = text.replace(
    'and "BluetoothSettings:failed all routes" in external,',
    'and "BluetoothSettings:failed all routes" in external\n'
    '        and "BluetoothProfile.A2DP" in '
    '(SOURCE / "android/src/org/rockbox/RockboxPCM.java").read_text()\n'
    '        and "setBluetoothA2dpOn(true)" in '
    '(SOURCE / "android/src/org/rockbox/RockboxPCM.java").read_text(),',
)
text = text.replace(
    '"JNI launch with Bluetooth, vendor component, wireless and settings routes",',
    '"settings launcher plus A2DP state detection and media-route refresh",',
)
text = text.replace(
    '"apk_manifest_has_set_time",',
    '"apk_manifest_has_time_and_audio_route_permissions",',
)
text = text.replace(
    '"android.permission.SET_TIME".encode("utf-16le") in binary_manifest,',
    'all(permission.encode("utf-16le") in binary_manifest for permission in (\n'
    '            "android.permission.SET_TIME",\n'
    '            "android.permission.BLUETOOTH",\n'
    '            "android.permission.MODIFY_AUDIO_SETTINGS",\n'
    '        )),',
)
text = text.replace(
    '"binary manifest contains restricted system-clock permission",',
    '"binary manifest contains clock, Bluetooth and audio-route permissions",',
)

exec(compile(text, str(source), "exec"), globals())
