#!/usr/bin/env python3
"""Offline safety gate for the Stock Bluetooth V5 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_bluetooth_stock_v1_writer_support.py"
GENERATED = ROOT / "build-intermediates/.generated-beta2-bluetooth-stock-v5-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
for old, new in (
    ("BLUETOOTH STOCK V1", "BLUETOOTH STOCK V5"),
    ("Bluetooth Stock V1", "Bluetooth Stock V5"),
    ("BluetoothStockV1", "BluetoothStockV5"),
    ("bluetooth-stock-v1", "bluetooth-stock-v5"),
    ("bluetooth_stock_v1", "bluetooth_stock_v5"),
    ("BLUETOOTH-STOCK-V1", "BLUETOOTH-STOCK-V5"),
    ("Bluetooth-Stock-V1", "Bluetooth-Stock-V5"),
    ("Stock Bluetooth V1", "Stock Bluetooth V5"),
):
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-stock-v5-test.zip",
    "y2-beta2-bluetooth-stock-v5-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_stock_v5_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_stock_v5_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth Stock V5 Guarded Flash.command",
    "Type FLASH BLUETOOTH STOCK V5",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Stock Bluetooth V5 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
