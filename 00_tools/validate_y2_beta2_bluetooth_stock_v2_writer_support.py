#!/usr/bin/env python3
"""Offline safety gate for the Stock Bluetooth V2 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_bluetooth_stock_v1_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-stock-v2-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("BLUETOOTH STOCK V1", "BLUETOOTH STOCK V2"),
    ("Bluetooth Stock V1", "Bluetooth Stock V2"),
    ("BluetoothStockV1", "BluetoothStockV2"),
    ("bluetooth-stock-v1", "bluetooth-stock-v2"),
    ("bluetooth_stock_v1", "bluetooth_stock_v2"),
    ("BLUETOOTH-STOCK-V1", "BLUETOOTH-STOCK-V2"),
    ("Bluetooth-Stock-V1", "Bluetooth-Stock-V2"),
    ("Stock Bluetooth V1", "Stock Bluetooth V2"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-stock-v2-test.zip",
    "y2-beta2-bluetooth-stock-v2-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_stock_v2_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_stock_v2_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth Stock V2 Guarded Flash.command",
    "Type FLASH BLUETOOTH STOCK V2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Stock Bluetooth V2 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
