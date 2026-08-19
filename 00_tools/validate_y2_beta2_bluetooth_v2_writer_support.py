#!/usr/bin/env python3
"""Offline safety gate for the Bluetooth V2 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_bluetooth_v1_writer_support.py"
GENERATED = ROOT / "build-intermediates/.generated-beta2-bluetooth-v2-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("Bluetooth V1", "Bluetooth V2"),
    ("BLUETOOTH V1", "BLUETOOTH V2"),
    ("BluetoothV1", "BluetoothV2"),
    ("Bluetooth-V1", "Bluetooth-V2"),
    ("bluetooth-v1", "bluetooth-v2"),
    ("bluetooth_v1", "bluetooth_v2"),
    ("BLUETOOTH-V1", "BLUETOOTH-V2"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-v2-test.zip",
    "y2-beta2-bluetooth-v2-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_v2_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_v2_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth V2 Guarded Flash.command",
    "Type FLASH BLUETOOTH V2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Bluetooth V2 validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
