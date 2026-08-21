#!/usr/bin/env python3
"""Generate a hash-pinned writer for the untouched official Stock baseline."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-official-stock-baseline-writer-support.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("BETA 2 BOOT-FEEDBACK V3 OFFLINE PREFLIGHT PASSED.",
     "BETA 2 BLUETOOTH OFFICIAL STOCK BASELINE OFFLINE PREFLIGHT PASSED."),
    ("Beta 2 boot-feedback v3", "Beta 2 Bluetooth official Stock baseline"),
    ("Beta 2 Boot-feedback v3", "Beta 2 Bluetooth Official Stock Baseline"),
    ("Boot-feedback v3", "Bluetooth Official Stock Baseline"),
    ("ROOT / \"build-intermediates/beta2-01-boot-feedback-v3-focused-test.zip\"",
     "ROOT / \"local-inputs/recovery/y2-official-stock-v3.1.7-20260601-full.zip\""),
    ("PACKAGE=\"$PROJECT_ROOT/build-intermediates/beta2-01-boot-feedback-v3-focused-test.zip\"",
     "PACKAGE=\"$PROJECT_ROOT/local-inputs/recovery/y2-official-stock-v3.1.7-20260601-full.zip\""),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-bluetooth-official-stock-baseline-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_bluetooth_official_stock_baseline_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_bluetooth_official_stock_baseline_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Bluetooth Official Stock Baseline Guarded Flash.command"),
    ("boot-feedback v3", "Bluetooth official Stock baseline"),
    ("boot-feedback-v3", "bluetooth-official-stock-baseline"),
    ("boot_feedback_v3", "bluetooth_official_stock_baseline"),
    ("boot_v3", "bluetooth_official_stock_baseline"),
    ("boot-v3", "bluetooth-official-stock-baseline"),
    ("FLASH BOOT V3", "FLASH OFFICIAL STOCK BASELINE"),
    ("Boot V3", "Bluetooth Official Stock Baseline"),
    ("Boot v3", "Bluetooth Official Stock Baseline"),
    ("BootV3", "BluetoothOfficialStockBaseline"),
    ("Boot-v3", "Bluetooth-Official-Stock-Baseline"),
    ("BOOT V3", "BLUETOOTH OFFICIAL STOCK BASELINE"),
    ("BOOT-V3", "BLUETOOTH-OFFICIAL-STOCK-BASELINE"),
    ("Y2-BETA2-BOOT-V3", "Y2-BETA2-BLUETOOTH-OFFICIAL-STOCK-BASELINE"),
    ("beta2-01-boot-feedback-v3-focused-test",
     "y2-official-stock-v3.1.7-20260601-full"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "local-inputs/recovery/y2-official-stock-v3.1.7-20260601-full.zip",
    "y2-beta2-bluetooth-official-stock-baseline-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_official_stock_baseline_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_official_stock_baseline_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth Official Stock Baseline Guarded Flash.command",
    "FLASH OFFICIAL STOCK BASELINE",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"official Stock baseline writer anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
