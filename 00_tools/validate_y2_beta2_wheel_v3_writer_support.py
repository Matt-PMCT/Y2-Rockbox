#!/usr/bin/env python3
"""Offline safety gate for wheel-vibration V3 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_wheel_v2_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-wheel-v3-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("wheel-vibration V2", "wheel-vibration V3"),
    ("wheel-vibration-v2", "wheel-vibration-v3"),
    ("wheel_vibration_v2", "wheel_vibration_v3"),
    ("wheel-v2", "wheel-v3"),
    ("wheel_v2", "wheel_v3"),
    ("Wheel V2", "Wheel V3"),
    ("WheelV2", "WheelV3"),
    ("Wheel-V2", "Wheel-V3"),
    ("WHEEL V2", "WHEEL V3"),
    ("WHEEL-V2", "WHEEL-V3"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-06-wheel-vibration-v3-test.zip",
    "y2-beta2-wheel-v3-guarded-writer-package-manifest.json",
    "run_y2_beta2_wheel_v3_guarded_writer_offline.py",
    "run_y2_beta2_wheel_v3_guarded_flash.py",
    "Launch Y2 Beta2 Wheel V3 Guarded Flash.command",
    "Type FLASH WHEEL V3",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"wheel V3 validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
