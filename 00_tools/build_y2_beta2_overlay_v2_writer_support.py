#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for item 4 overlay v2."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v2-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("BETA 2 BOOT-FEEDBACK V3 OFFLINE PREFLIGHT PASSED.",
     "BETA 2 ITEM 4 OVERLAY V2 OFFLINE PREFLIGHT PASSED."),
    ("Boot-feedback v3", "Item 4 overlay v2"),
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
    ("Y2-BETA2-BOOT-V3", "Y2-BETA2-OVERLAY-V2"),
    ("FLASH OVERLAY V3", "FLASH OVERLAY V2"),
    ("FLASH BOOT V1", "FLASH OVERLAY V2"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v2-focused-test",
    "beta2-04-overlay-v2-test",
)

required = (
    "beta2-04-overlay-v2-test.zip",
    "y2-beta2-overlay-v2-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v2_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v2_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V2 Guarded Flash.command",
    "FLASH OVERLAY V2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v2 writer generation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
