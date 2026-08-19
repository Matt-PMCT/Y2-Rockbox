#!/usr/bin/env python3
"""Offline safety gate for wheel-vibration V2 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_wheel_v1_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-wheel-v2-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("wheel-vibration V1", "wheel-vibration V2"),
    ("wheel-vibration-v1", "wheel-vibration-v2"),
    ("wheel_vibration_v1", "wheel_vibration_v2"),
    ("wheel-v1", "wheel-v2"),
    ("wheel_v1", "wheel_v2"),
    ("Wheel V1", "Wheel V2"),
    ("WheelV1", "WheelV2"),
    ("Wheel-V1", "Wheel-V2"),
    ("WHEEL V1", "WHEEL V2"),
    ("WHEEL-V1", "WHEEL-V2"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-06-wheel-vibration-v2-test.zip",
    "y2-beta2-wheel-v2-guarded-writer-package-manifest.json",
    "run_y2_beta2_wheel_v2_guarded_writer_offline.py",
    "run_y2_beta2_wheel_v2_guarded_flash.py",
    "Launch Y2 Beta2 Wheel V2 Guarded Flash.command",
    "Type FLASH WHEEL V2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"wheel V2 validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
