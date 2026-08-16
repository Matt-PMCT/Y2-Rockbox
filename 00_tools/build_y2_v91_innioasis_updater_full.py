#!/usr/bin/env python3
"""Build the local-only V91 Innioasis updater package."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_v90_innioasis_updater_full.py"

text = SOURCE.read_text(encoding="utf-8")
text = text.replace("time-seek-controls", "runtime-fixes")
text = text.replace("time_seek_controls", "runtime_fixes")
text = text.replace("v90", "v91").replace("V90", "V91")
text = text.replace(
    'BASE = WORK / "y2-v88-route-readback-repair-innioasis-full.zip"',
    'BASE = ROOT.parents[1] / "14_test_builds" / "test_builds" '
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
    '                "APK versionCode 91 plus a runtime native-core identity "\n'
    '                "marker to prove librockbox refresh"\n'
    '            ),\n'
    '            "haptic_feedback": (\n'
    '                "valid default index, deterministic 0-50 ms durations, "\n'
    '                "immediate preview, persistence gate and diagnostics"\n'
    '            ),\n'
    '            "manual_theme_install": (',
)
text = text.replace(
    '            "MacClassic and SNAZZ3 controls match",',
    '            "MacClassic and SNAZZ3 controls match",\n'
    '            "V91 native-core identity marker is present",\n'
    '            "0 ms and 50 ms haptic settings differ and persist",',
)
text = text.replace(
    '"base and changes only system.img. V91 replaces V88\'s disabled time "',
    '"base and changes only system.img. V91 saves time once after the complete "',
)
text = text.replace(
    '"setter with Android\'s restricted system clock API, repairs held "',
    '"editor, emits a complete press/repeat/release seek sequence, and forces "',
)
text = text.replace(
    '"previous/next seek events, maps centre-hold to PictureFlow\'s own "',
    '"Android to refresh the native library. It also adds deterministic haptic "',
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
    "Y2_V91_TIME_DATE_AND_SEEK_CONTROLS_TEST.md",
    "Y2_V91_RUNTIME_FIXES_BUILD_AND_TEST.md",
)

exec(compile(text, str(SOURCE), "exec"), globals())
