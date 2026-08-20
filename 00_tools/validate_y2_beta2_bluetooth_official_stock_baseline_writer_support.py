#!/usr/bin/env python3
"""Offline safety gate for the untouched official Stock baseline writer."""

from __future__ import annotations

import hashlib
import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-official-stock-baseline-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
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
    ("beta2-01-boot-v3-writer-validation.json",
     "beta2-07-bluetooth-official-stock-baseline-validation.json"),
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
)
for old, new in replacements:
    text = text.replace(old, new)

targets = {
    "package": ROOT / "local-inputs/recovery/y2-official-stock-v3.1.7-20260601-full.zip",
    "manifest": ROOT / "config/y2-beta2-bluetooth-official-stock-baseline-guarded-writer-package-manifest.json",
    "binding": ROOT / "00_tools/run_y2_beta2_bluetooth_official_stock_baseline_guarded_writer_offline.py",
    "wrapper": ROOT.parent / "y2-rbox-toolchains/run_y2_beta2_bluetooth_official_stock_baseline_guarded_flash.py",
    "launcher": ROOT.parent / "y2-rbox-toolchains/Launch Y2 Beta2 Bluetooth Official Stock Baseline Guarded Flash.command",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        sha256(targets["package"]),
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        sha256(targets["manifest"]),
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        sha256(targets["binding"]),
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        sha256(targets["wrapper"]),
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        sha256(targets["launcher"]),
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("official Stock validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "local-inputs/recovery/y2-official-stock-v3.1.7-20260601-full.zip",
    "y2-beta2-bluetooth-official-stock-baseline-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_official_stock_baseline_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_official_stock_baseline_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth Official Stock Baseline Guarded Flash.command",
    "Type FLASH OFFICIAL STOCK BASELINE",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"official Stock validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
