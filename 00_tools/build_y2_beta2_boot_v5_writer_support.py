#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for boot-feedback v5."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-boot-v5-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("boot-feedback v3", "boot-feedback v5"),
    ("boot-feedback-v3", "boot-feedback-v5"),
    ("boot_feedback_v3", "boot_feedback_v5"),
    ("boot_v3", "boot_v5"),
    ("boot-v3", "boot-v5"),
    ("Boot V3", "Boot V5"),
    ("BootV3", "BootV5"),
    ("Boot-v3", "Boot-v5"),
    ("BOOT V3", "BOOT V5"),
    ("BOOT-V3", "BOOT-V5"),
    ("v3 focused", "v5 focused"),
    ("V3 focused", "V5 focused"),
    ("v3 package", "v5 package"),
    ("V3 OFFLINE", "V5 OFFLINE"),
    ("v3 writer", "v5 writer"),
    ("v3 guarded", "v5 guarded"),
)
for old, new in replacements:
    text = text.replace(old, new)

old_package_sha = (
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b"
)
new_package_sha = (
    "d357f22b7c2900de98771d8fa5b85997998a37d287bf611152a5ac4b3d620d93"
)
text = text.replace(old_package_sha, new_package_sha)

required = (
    "beta2-01-boot-feedback-v5-focused-test.zip",
    "y2-beta2-boot-v5-guarded-writer-package-manifest.json",
    "run_y2_beta2_boot_v5_guarded_writer_offline.py",
    "run_y2_beta2_boot_v5_guarded_flash.py",
    "Launch Y2 Beta2 Boot V5 Guarded Flash.command",
    "FLASH BOOT V5",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"V5 writer generation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
