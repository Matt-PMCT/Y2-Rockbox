#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for boot-feedback v4."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-boot-v4-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("boot-feedback v3", "boot-feedback v4"),
    ("boot-feedback-v3", "boot-feedback-v4"),
    ("boot_feedback_v3", "boot_feedback_v4"),
    ("boot_v3", "boot_v4"),
    ("boot-v3", "boot-v4"),
    ("Boot V3", "Boot V4"),
    ("BootV3", "BootV4"),
    ("Boot-v3", "Boot-v4"),
    ("BOOT V3", "BOOT V4"),
    ("BOOT-V3", "BOOT-V4"),
    ("v3 focused", "v4 focused"),
    ("V3 focused", "V4 focused"),
    ("v3 package", "v4 package"),
    ("V3 OFFLINE", "V4 OFFLINE"),
    ("v3 writer", "v4 writer"),
    ("v3 guarded", "v4 guarded"),
)
for old, new in replacements:
    text = text.replace(old, new)

old_package_sha = (
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b"
)
new_package_sha = (
    "e8ce2b5c7e0a4dda6d5c773ca0318216156bea58558c564cfa4f588d4b4fb59d"
)
text = text.replace(old_package_sha, new_package_sha)

required = (
    "beta2-01-boot-feedback-v4-focused-test.zip",
    "y2-beta2-boot-v4-guarded-writer-package-manifest.json",
    "run_y2_beta2_boot_v4_guarded_writer_offline.py",
    "run_y2_beta2_boot_v4_guarded_flash.py",
    "Launch Y2 Beta2 Boot V4 Guarded Flash.command",
    "FLASH BOOT V4",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"V4 writer generation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
