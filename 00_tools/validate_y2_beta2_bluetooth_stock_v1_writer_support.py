#!/usr/bin/env python3
"""Offline safety gate for the Stock Bluetooth V1 writer and launcher."""

from __future__ import annotations

import hashlib
import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-stock-v1-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-07-bluetooth-stock-v1-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-bluetooth-stock-v1-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_bluetooth_stock_v1_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_bluetooth_stock_v1_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Bluetooth Stock V1 Guarded Flash.command"),
    ("beta2-01-boot-v3-writer-validation.json",
     "beta2-07-bluetooth-stock-v1-writer-validation.json"),
    ("boot-feedback v3", "Bluetooth Stock V1"),
    ("boot-feedback-v3", "bluetooth-stock-v1"),
    ("boot_feedback_v3", "bluetooth_stock_v1"),
    ("boot_v3", "bluetooth_stock_v1"),
    ("boot-v3", "bluetooth-stock-v1"),
    ("Boot V3", "Bluetooth Stock V1"),
    ("Boot v3", "Bluetooth Stock V1"),
    ("BootV3", "BluetoothStockV1"),
    ("Boot-v3", "Bluetooth-Stock-V1"),
    ("BOOT V3", "BLUETOOTH STOCK V1"),
    ("BOOT-V3", "BLUETOOTH-STOCK-V1"),
    ("FLASH BOOT V3", "FLASH BLUETOOTH STOCK V1"),
)
for old, new in replacements:
    text = text.replace(old, new)

targets = {
    "package": ROOT / "build-intermediates/beta2-07-bluetooth-stock-v1-test.zip",
    "manifest": ROOT / "config/y2-beta2-bluetooth-stock-v1-guarded-writer-package-manifest.json",
    "binding": ROOT / "00_tools/run_y2_beta2_bluetooth_stock_v1_guarded_writer_offline.py",
    "wrapper": ROOT.parent / "y2-rbox-toolchains/run_y2_beta2_bluetooth_stock_v1_guarded_flash.py",
    "launcher": ROOT.parent / "y2-rbox-toolchains/Launch Y2 Beta2 Bluetooth Stock V1 Guarded Flash.command",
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
        raise SystemExit("Stock Bluetooth V1 validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-stock-v1-test.zip",
    "y2-beta2-bluetooth-stock-v1-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_stock_v1_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_stock_v1_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth Stock V1 Guarded Flash.command",
    "Type FLASH BLUETOOTH STOCK V1",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Stock Bluetooth V1 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
