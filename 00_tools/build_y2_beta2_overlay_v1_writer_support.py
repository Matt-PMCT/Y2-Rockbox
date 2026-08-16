#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for item 4 overlay v1."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v1-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("BETA 2 BOOT-FEEDBACK V3 OFFLINE PREFLIGHT PASSED.",
     "BETA 2 ITEM 4 OVERLAY V1 OFFLINE PREFLIGHT PASSED."),
    ("Boot-feedback v3", "Item 4 overlay v1"),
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
    ("Y2-BETA2-BOOT-V3", "Y2-BETA2-OVERLAY-V1"),
    ("FLASH OVERLAY V3", "FLASH OVERLAY V1"),
    ("FLASH BOOT V1", "FLASH OVERLAY V1"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v1-focused-test",
    "beta2-04-overlay-v1-test",
)

required = (
    "beta2-04-overlay-v1-test.zip",
    "y2-beta2-overlay-v1-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v1_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v1_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V1 Guarded Flash.command",
    "FLASH OVERLAY V1",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v1 writer generation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
