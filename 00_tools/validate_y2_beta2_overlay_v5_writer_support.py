#!/usr/bin/env python3
"""Offline safety gate for item 4 overlay v5 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v5-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-04-overlay-v5-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-overlay-v5-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_overlay_v5_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_overlay_v5_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Overlay V5 Guarded Flash.command"),
    ("boot-feedback v3", "item 4 overlay v5"),
    ("boot-feedback-v3", "overlay-v5"),
    ("boot_feedback_v3", "overlay_v5"),
    ("boot_v3", "overlay_v5"),
    ("boot-v3", "overlay-v5"),
    ("Boot V3", "Overlay V5"),
    ("Boot v3", "Overlay v5"),
    ("BootV3", "OverlayV5"),
    ("Boot-v3", "Overlay-v5"),
    ("BOOT V3", "OVERLAY V5"),
    ("BOOT-V3", "OVERLAY-V5"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v5-focused-test",
    "beta2-04-overlay-v5-test",
)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "f9426ccbeb69caa776228d341ec7f4d529acdf38ef9cd1a03bf2ba4cc1bb25f8",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "f7758dcf409e3c90f5f1d6501eb4ee7e206d097ace53e49d360f5ca868a02bb4",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "3ef630cc5b42a9f45d879e3307eeecb58cb85024b37ed24f0c63944181660bca",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "9d8caa23c0a809b6f5276b94fb1b3680342b4edae954632babd5e5b77c5e09f4",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "f53166a6b9a090ca903dc0bc39b9b982cb611d7a0ca896e40325d4958e1f5920",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("overlay v5 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v5-test.zip",
    "y2-beta2-overlay-v5-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v5_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v5_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V5 Guarded Flash.command",
    "Type FLASH OVERLAY V5",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v5 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
