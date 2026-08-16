#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for item 4 Overlay V7."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_overlay_v6_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v7-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("overlay-v6", "overlay-v7"),
    ("overlay_v6", "overlay_v7"),
    ("Overlay V6", "Overlay V7"),
    ("Overlay v6", "Overlay v7"),
    ("OVERLAY V6", "OVERLAY V7"),
    ("OVERLAY-V6", "OVERLAY-V7"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v7-test.zip",
    "y2-beta2-overlay-v7-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v7_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v7_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V7 Guarded Flash.command",
    "FLASH OVERLAY V7",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Overlay V7 writer generation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
