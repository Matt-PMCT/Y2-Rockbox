#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for Bluetooth V1."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_wheel_v1_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-v1-writer-support.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("wheel-vibration V1", "Bluetooth V1"),
    ("Wheel-Vibration V1", "Bluetooth V1"),
    ("WHEEL V1", "BLUETOOTH V1"),
    ("Wheel V1", "Bluetooth V1"),
    ("WheelV1", "BluetoothV1"),
    ("wheel-vibration-v1", "bluetooth-v1"),
    ("wheel_vibration_v1", "bluetooth_v1"),
    ("wheel-v1", "bluetooth-v1"),
    ("wheel_v1", "bluetooth_v1"),
    ("WHEEL-V1", "BLUETOOTH-V1"),
    ("Wheel-V1", "Bluetooth-V1"),
    ("beta2-06-bluetooth-v1-test", "beta2-07-bluetooth-v1-test"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-v1-test.zip",
    "y2-beta2-bluetooth-v1-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_v1_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_v1_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth V1 Guarded Flash.command",
    "FLASH BLUETOOTH V1",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Bluetooth V1 writer anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
