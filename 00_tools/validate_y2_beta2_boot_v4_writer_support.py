#!/usr/bin/env python3
"""Offline safety gate for the boot-feedback v4 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-boot-v4-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("boot-feedback v3", "boot-feedback v4"),
    ("boot-feedback-v3", "boot-feedback-v4"),
    ("boot_feedback_v3", "boot_feedback_v4"),
    ("boot_v3", "boot_v4"),
    ("boot-v3", "boot-v4"),
    ("Boot V3", "Boot V4"),
    ("BootV3", "BootV4"),
    ("Boot-v3", "Boot-v4"),
    ("BOOT V3", "BOOT V4"),
    ("v3 guarded", "v4 guarded"),
    ("V3 guarded", "V4 guarded"),
    ("v3 writer", "v4 writer"),
)
for old, new in replacements:
    text = text.replace(old, new)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "e8ce2b5c7e0a4dda6d5c773ca0318216156bea58558c564cfa4f588d4b4fb59d",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "aab5c34bebfaf29f3a77474e4fcd57953911d29dc8fd0c28b9488f8efdc7a3ed",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "b07dbad576fd485ae37f6e5a17c407c3a219c9764436dd1f88383fc08f47474a",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "fce2d678d27a35e5c4ec921533ff6c61f401a77a5ae8c18d2e136ed3809326f8",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "e193c414a68047beae53aaca8e467684b60e6a4f2c637dcc4d91c993d705e175",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("V4 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-01-boot-feedback-v4-focused-test.zip",
    "y2-beta2-boot-v4-guarded-writer-package-manifest.json",
    "run_y2_beta2_boot_v4_guarded_writer_offline.py",
    "run_y2_beta2_boot_v4_guarded_flash.py",
    "Launch Y2 Beta2 Boot V4 Guarded Flash.command",
    "Type FLASH BOOT V4",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"V4 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
