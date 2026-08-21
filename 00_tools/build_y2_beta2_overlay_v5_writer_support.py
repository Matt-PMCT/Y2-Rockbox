#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for item 4 overlay v5."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v5-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("BETA 2 BOOT-FEEDBACK V3 OFFLINE PREFLIGHT PASSED.",
     "BETA 2 ITEM 4 OVERLAY V5 OFFLINE PREFLIGHT PASSED."),
    ("Boot-feedback v3", "Item 4 overlay v5"),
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
    ("Y2-BETA2-BOOT-V3", "Y2-BETA2-OVERLAY-V5"),
    ("FLASH OVERLAY V5", "FLASH OVERLAY V5"),
    ("FLASH BOOT V1", "FLASH OVERLAY V5"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v5-focused-test",
    "beta2-04-overlay-v5-test",
)

required = (
    "beta2-04-overlay-v5-test.zip",
    "y2-beta2-overlay-v5-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v5_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v5_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V5 Guarded Flash.command",
    "FLASH OVERLAY V5",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v5 writer generation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
