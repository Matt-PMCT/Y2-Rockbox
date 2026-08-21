#!/usr/bin/env python3
"""Offline safety gate for item 4 overlay v2 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v2-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-04-overlay-v2-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-overlay-v2-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_overlay_v2_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_overlay_v2_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Overlay V2 Guarded Flash.command"),
    ("boot-feedback v3", "item 4 overlay v2"),
    ("boot-feedback-v3", "overlay-v2"),
    ("boot_feedback_v3", "overlay_v2"),
    ("boot_v3", "overlay_v2"),
    ("boot-v3", "overlay-v2"),
    ("Boot V3", "Overlay V2"),
    ("Boot v3", "Overlay v2"),
    ("BootV3", "OverlayV2"),
    ("Boot-v3", "Overlay-v2"),
    ("BOOT V3", "OVERLAY V2"),
    ("BOOT-V3", "OVERLAY-V2"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v2-focused-test",
    "beta2-04-overlay-v2-test",
)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "c244131a6fe86e0f51add48c59f673ecbc7f7cb79a4b6050a34eaf1b4b630c14",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "cd159999acfe32e4a36220b9bf64e0ffc1a96f6ee33e75a8e810eac1707e4c96",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "b890cc04934ca37140adfe6c9bdc69da84819d33eb580fa3773a3e01bb8cf2d0",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "30f11fdca3b0cdecda8896bd9cdf9185b5434ddef66f9c9ac728e2e04e5afcc5",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "71a4947f706845d1ff7456da2bd68508e5e7f720c24bfb7fa9671299d15951a6",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("overlay v2 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v2-test.zip",
    "y2-beta2-overlay-v2-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v2_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v2_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V2 Guarded Flash.command",
    "Type FLASH OVERLAY V2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v2 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
