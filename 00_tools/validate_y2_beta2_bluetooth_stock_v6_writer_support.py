#!/usr/bin/env python3
"""Offline safety gate for the Stock Bluetooth V6 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_bluetooth_stock_v5_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-stock-v6-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
for old, new in (
    ("BLUETOOTH STOCK V5", "BLUETOOTH STOCK V6"),
    ("Bluetooth Stock V5", "Bluetooth Stock V6"),
    ("BluetoothStockV5", "BluetoothStockV6"),
    ("bluetooth-stock-v5", "bluetooth-stock-v6"),
    ("bluetooth_stock_v5", "bluetooth_stock_v6"),
    ("BLUETOOTH-STOCK-V5", "BLUETOOTH-STOCK-V6"),
    ("Bluetooth-Stock-V5", "Bluetooth-Stock-V6"),
):
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-stock-v6-test.zip",
    "y2-beta2-bluetooth-stock-v6-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_stock_v6_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_stock_v6_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth Stock V6 Guarded Flash.command",
    "Type FLASH BLUETOOTH STOCK V6",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Stock Bluetooth V6 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
