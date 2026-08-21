#!/usr/bin/env python3
"""Offline safety gate for item 4 overlay v4 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v4-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-04-overlay-v4-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-overlay-v4-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_overlay_v4_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_overlay_v4_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Overlay V4 Guarded Flash.command"),
    ("boot-feedback v3", "item 4 overlay v4"),
    ("boot-feedback-v3", "overlay-v4"),
    ("boot_feedback_v3", "overlay_v4"),
    ("boot_v3", "overlay_v4"),
    ("boot-v3", "overlay-v4"),
    ("Boot V3", "Overlay V4"),
    ("Boot v3", "Overlay v4"),
    ("BootV3", "OverlayV4"),
    ("Boot-v3", "Overlay-v4"),
    ("BOOT V3", "OVERLAY V4"),
    ("BOOT-V3", "OVERLAY-V4"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v4-focused-test",
    "beta2-04-overlay-v4-test",
)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "78e543b16209ab7d253c50de6c259279cc7e6e0fee53871294e86db4e0030912",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "b2874e27e054acee5ca753693648013f9456ca7122801438732ed624e8f195aa",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "d37a98635bc77f1f3954a87d7a42ea8a04c5136b3a5e269b78cafe19b5545d5c",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "9a7f76e617195f94903920f2bbb22e1bf499b51e8a8a61398b627bc8e7361c68",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "4fed54f811209bc371853c15859936db78d07d617d836d4aba85e25736d5dabe",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("overlay v4 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v4-test.zip",
    "y2-beta2-overlay-v4-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v4_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v4_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V4 Guarded Flash.command",
    "Type FLASH OVERLAY V4",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v4 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
