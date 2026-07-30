#!/usr/bin/env python3
"""Build the local-only V92 Innioasis updater package."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_v90_innioasis_updater_full.py"

text = SOURCE.read_text(encoding="utf-8")
text = text.replace("time-seek-controls", "runtime-repair")
text = text.replace("time_seek_controls", "runtime_repair")
text = text.replace("v90", "v92").replace("V90", "V92")
text = text.replace(
    'BASE = WORK / "y2-v88-route-readback-repair-innioasis-full.zip"',
    'BASE = ROOT.parents[3] / "14_test_builds" / "FLASHABLE_BUILDS" '
    '/ "y2-v88-route-readback-repair-innioasis-full.zip"',
)
text = text.replace(
    '"Android SET_TIME plus AlarmManager, strict validation, "\n'
    '                "on-device result, and microSD diagnostics"',
    '"single post-editor save through Android SET_TIME/AlarmManager, "\n'
    '                "truthful result UI, readback, and microSD diagnostics"',
)
text = text.replace(
    '"pure held-DPAD repeat events plus stop-seek mappings for "\n'
    '                "DPAD and media previous/next"',
    '"complete D-pad press/repeat/release sequence plus distinct "\n'
    '                "short-skip and stop-seek prerequisites"',
)
text = text.replace(
    '            "manual_theme_install": (',
    '            "native_core_refresh": (\n'
    '                "exact APK librockbox installed in /system/lib, read back "\n'
    '                "byte-for-byte, plus a runtime native-core identity marker"\n'
    '            ),\n'
    '            "haptic_feedback": (\n'
    '                "valid default index, deterministic 0-220 ms durations, "\n'
    '                "immediate preview, persistence gate and diagnostics"\n'
    '            ),\n'
    '            "manual_theme_install": (',
)
text = text.replace(
    '            "MacClassic and SNAZZ3 controls match",',
    '            "MacClassic and SNAZZ3 controls match",\n'
    '            "V92 native-core identity marker is present",\n'
    '            "0 ms and 90 ms haptic settings differ and persist",',
)
text = text.replace(
    '"base and changes only system.img. V92 replaces V88\'s disabled time "',
    '"base and changes only system.img. V92 saves time once after the complete "',
)
text = text.replace(
    '"setter with Android\'s restricted system clock API, repairs held "',
    '"editor, emits a complete press/repeat/release seek sequence, and forces "',
)
text = text.replace(
    '"previous/next seek events, maps centre-hold to PictureFlow\'s own "',
    '"the exact APK native core into /system/lib. It also adds deterministic haptic "',
)
text = text.replace(
    '"menu, and replaces the silent Bluetooth shell launch with a "',
    '"previews and retains the PictureFlow menu repair plus resolved Bluetooth "',
)
text = text.replace(
    '"resolved Android intent plus Y2 fallbacks and diagnostics.\\n\\n"',
    '"launcher with Y2 fallbacks and diagnostics.\\n\\n"',
)
text = text.replace(
    "Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md",
    "Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md",
)
text = text.replace(
    "forces Android to refresh the native library",
    "installs and verifies the exact APK native core in /system/lib",
)
text = text.replace(
    '        "Expected Now Playing controls: centre opens the Rockbox main menu; "\n'
    '        "the wheel changes volume; short previous/next skips; held previous/"',
    '        "Expected Now Playing controls: centre toggles play/pause; the "\n'
    '        "dedicated Menu key opens the menu; the wheel changes volume; "\n'
    '        "short previous/next skips; held previous/"',
)
text = text.replace(
    '"center": "Rockbox main menu",',
    '"center": "Now Playing play/pause",\n'
    '      "menu": "Now Playing menu",',
)
text = text.replace(
    "Y2_V92_TIME_DATE_AND_SEEK_CONTROLS_TEST.md",
    "Y2_V92_RUNTIME_REPAIR_BUILD_AND_TEST.md",
)

exec(compile(text, str(SOURCE), "exec"), globals())
