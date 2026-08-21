#!/usr/bin/env python3
"""Build Bluetooth V2 on the physically accepted Wheel V3 baseline."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_bluetooth_v1.py"
GENERATED = ROOT / "build-intermediates/.generated-beta2-bluetooth-v2-build.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("Bluetooth V1", "Bluetooth V2"),
    ("BLUETOOTH-V1", "BLUETOOTH-V2"),
    ("bluetooth-v1", "bluetooth-v2"),
    ("Wheel V2", "Wheel V3"),
    ("wheel-vibration-v2", "wheel-vibration-v3"),
    ("wheel-v2", "wheel-v3"),
    ("1FB76BB4147EEE86F143B6FE689C9FBFEFDFEC2CE09AB26AB265B998EF407CC0",
     "760DD3CE198B78516468F96ED0BB9E76715D1CE747B205ED50C0D403D59417F1"),
    ("17AC58131FB77400F71D76C3090ED667A27B7828645B02509D18944790E678E2",
     "D28C4349B7489602B9A6B79ADA86B6086D0638CA200156CFF3E27A123F9119B1"),
    ('"iteration": "v1"', '"iteration": "v2"'),
    ("changed_from_wheel_v2", "changed_from_wheel_v3"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-v2",
    "beta2-06-wheel-vibration-v3-test.zip",
    "rockbox-y2-beta2-bluetooth-v2.apk",
    '"iteration": "v2"',
    "changed_from_wheel_v3",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Bluetooth V2 package anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
