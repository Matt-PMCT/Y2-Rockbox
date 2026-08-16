#!/usr/bin/env python3
"""Offline safety gate for item 4 Overlay V6 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_overlay_v5_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v6-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("overlay-v5", "overlay-v6"),
    ("overlay_v5", "overlay_v6"),
    ("Overlay V5", "Overlay V6"),
    ("Overlay v5", "Overlay v6"),
    ("OVERLAY V5", "OVERLAY V6"),
    ("OVERLAY-V5", "OVERLAY-V6"),
)
for old, new in replacements:
    text = text.replace(old, new)

hashes = {
    "f9426ccbeb69caa776228d341ec7f4d529acdf38ef9cd1a03bf2ba4cc1bb25f8":
        "feed939f3cac7e99ef631aad0f844dc7d9565af243254fa7cc4c53b0e134f266",
    "f7758dcf409e3c90f5f1d6501eb4ee7e206d097ace53e49d360f5ca868a02bb4":
        "a401ed4d843322701352316dba89e8ff8a448b6a0671ecae6e8fcde53a34005a",
    "3ef630cc5b42a9f45d879e3307eeecb58cb85024b37ed24f0c63944181660bca":
        "f8ca0cc86756d33090aa4b845db24d808ad200d9597819d9167f37762d2692b9",
    "9d8caa23c0a809b6f5276b94fb1b3680342b4edae954632babd5e5b77c5e09f4":
        "97c923c3d3c7ba822360ac08be1661e8843e38a9a698cb235da3a233fa553d9b",
    "f53166a6b9a090ca903dc0bc39b9b982cb611d7a0ca896e40325d4958e1f5920":
        "5ccbab3a8923a3c0dbad2fb9b3cfd5789dd70d3bfa7b649bea5a46e2bb04eb9d",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("Overlay V6 validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v6-test.zip",
    "y2-beta2-overlay-v6-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v6_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v6_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V6 Guarded Flash.command",
    "Type FLASH OVERLAY V6",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Overlay V6 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
