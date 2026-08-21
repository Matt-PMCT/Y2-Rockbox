#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for boot-feedback v6."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-boot-v6-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("boot-feedback v3", "boot-feedback v6"),
    ("boot-feedback-v3", "boot-feedback-v6"),
    ("boot_feedback_v3", "boot_feedback_v6"),
    ("boot_v3", "boot_v6"),
    ("boot-v3", "boot-v6"),
    ("Boot V3", "Boot V6"),
    ("BootV3", "BootV6"),
    ("Boot-v3", "Boot-v6"),
    ("BOOT V3", "BOOT V6"),
    ("BOOT-V3", "BOOT-V6"),
    ("v3 focused", "v6 recovery"),
    ("V3 focused", "V6 recovery"),
    ("v3 package", "v6 package"),
    ("V3 OFFLINE", "V6 OFFLINE"),
    ("v3 writer", "v6 writer"),
    ("v3 guarded", "v6 guarded"),
    ("beta2-01-boot-feedback-v6-focused-test.zip",
     "beta2-01-boot-feedback-v6-recovery-test.zip"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b",
    "b1872735240584535393be1ada8201213186347940efe4f03a273ac51a3f2d4a",
)
required = (
    "beta2-01-boot-feedback-v6-recovery-test.zip",
    "y2-beta2-boot-v6-guarded-writer-package-manifest.json",
    "run_y2_beta2_boot_v6_guarded_writer_offline.py",
    "run_y2_beta2_boot_v6_guarded_flash.py",
    "Launch Y2 Beta2 Boot V6 Guarded Flash.command",
    "FLASH BOOT V6",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"V6 writer generation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
