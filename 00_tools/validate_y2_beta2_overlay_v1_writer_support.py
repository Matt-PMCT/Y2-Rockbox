#!/usr/bin/env python3
"""Offline safety gate for item 4 overlay v1 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v1-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-04-overlay-v1-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-overlay-v1-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_overlay_v1_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_overlay_v1_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Overlay V1 Guarded Flash.command"),
    ("boot-feedback v3", "item 4 overlay v1"),
    ("boot-feedback-v3", "overlay-v1"),
    ("boot_feedback_v3", "overlay_v1"),
    ("boot_v3", "overlay_v1"),
    ("boot-v3", "overlay-v1"),
    ("Boot V3", "Overlay V1"),
    ("BootV3", "OverlayV1"),
    ("Boot-v3", "Overlay-v1"),
    ("BOOT V3", "OVERLAY V1"),
    ("BOOT-V3", "OVERLAY-V1"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v1-focused-test",
    "beta2-04-overlay-v1-test",
)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "cd7fe55bcdd8db8280d39e62664ee33acfc44d02913335cfc19c8c15ab4afbed",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "4c97c42c11f2f1977024f62dd3b57a8069496d2200fbffcef239c4878321f538",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "01dffae90041f4419d1fd1c0781da731c56d2cca9b683519eed2287b378bcbd2",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "b448b4b946d27107c7565d0a69cfca96614fd1608cbb90fdc1b78a9198990615",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "c3e398c9292f5dacf29a3c9ae9da95d15411b85ab8b9cb3c46f674398f8a585a",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("overlay v1 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v1-test.zip",
    "y2-beta2-overlay-v1-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v1_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v1_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V1 Guarded Flash.command",
    "Type FLASH OVERLAY V1",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v1 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
