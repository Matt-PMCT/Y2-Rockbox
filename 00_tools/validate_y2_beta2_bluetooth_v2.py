#!/usr/bin/env python3
"""Focused offline validation for Bluetooth V2 on accepted Wheel V3."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_bluetooth_v1.py"
GENERATED = ROOT / "build-intermediates/.generated-beta2-bluetooth-v2-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("Bluetooth V1", "Bluetooth V2"),
    ("bluetooth-v1", "bluetooth-v2"),
    ("Wheel V2", "Wheel V3"),
    ("wheel-vibration-v2", "wheel-vibration-v3"),
    ("wheel-v2", "wheel-v3"),
    ("1FB76BB4147EEE86F143B6FE689C9FBFEFDFEC2CE09AB26AB265B998EF407CC0",
     "760DD3CE198B78516468F96ED0BB9E76715D1CE747B205ED50C0D403D59417F1"),
    ("E96F8D29BC80DC0876794293A9384EF7530CF62FFB3FB38AFA7354F5A0413C76",
     "0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA"),
    ("ABFE9C2DFF7AF069C47430792EC314D63B5F6AF82432EF45EC7F35F5C5F25808",
     "2A941913B350B8C38502197CED34BEE1A7410DC6C8905745A03514B56C1F9DB6"),
    ('== "v1"', '== "v2"'),
    ("changed_from_wheel_v2", "changed_from_wheel_v3"),
    ('android:versionCode="106"', 'android:versionCode="107"'),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-v2",
    "beta2-06-wheel-vibration-v3-test.zip",
    "rockbox-y2-beta2-bluetooth-v2.apk",
    "changed_from_wheel_v3",
    'android:versionCode="107"',
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Bluetooth V2 validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
