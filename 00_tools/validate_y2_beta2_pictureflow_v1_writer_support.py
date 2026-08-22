#!/usr/bin/env python3
"""Offline safety gate for the PictureFlow V1 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools/validate_y2_beta2_bluetooth_v1_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-pictureflow-v1-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("Bluetooth V1", "PictureFlow V1"),
    ("BLUETOOTH V1", "PICTUREFLOW V1"),
    ("BluetoothV1", "PictureFlowV1"),
    ("Bluetooth-V1", "PictureFlow-V1"),
    ("bluetooth-v1", "pictureflow-v1"),
    ("bluetooth_v1", "pictureflow_v1"),
    ("BLUETOOTH-V1", "PICTUREFLOW-V1"),
    ("beta2-07-pictureflow-v1-test", "beta2-08-pictureflow-v1-test"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-08-pictureflow-v1-test.zip",
    "y2-beta2-pictureflow-v1-guarded-writer-package-manifest.json",
    "run_y2_beta2_pictureflow_v1_guarded_writer_offline.py",
    "run_y2_beta2_pictureflow_v1_guarded_flash.py",
    "Launch Y2 Beta2 PictureFlow V1 Guarded Flash.command",
    "Type FLASH PICTUREFLOW V1",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"PictureFlow V1 validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
