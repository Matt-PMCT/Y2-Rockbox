#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for wheel-vibration V1."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_boot_v3_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-wheel-v1-writer-support.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("BETA 2 BOOT-FEEDBACK V3 OFFLINE PREFLIGHT PASSED.",
     "BETA 2 WHEEL V1 OFFLINE PREFLIGHT PASSED."),
    ("Beta 2 boot-feedback v3", "Beta 2 wheel-vibration V1"),
    ("Beta 2 Boot-feedback v3", "Beta 2 Wheel-Vibration V1"),
    ("Boot-feedback v3", "Wheel V1"),
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-06-wheel-vibration-v1-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-wheel-v1-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_wheel_v1_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_wheel_v1_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Wheel V1 Guarded Flash.command"),
    ("boot-feedback v3", "wheel-vibration V1"),
    ("boot-feedback-v3", "wheel-vibration-v1"),
    ("boot_feedback_v3", "wheel_vibration_v1"),
    ("boot_v3", "wheel_v1"),
    ("boot-v3", "wheel-v1"),
    ("Boot V3", "Wheel V1"),
    ("Boot v3", "Wheel V1"),
    ("BootV3", "WheelV1"),
    ("Boot-v3", "Wheel-V1"),
    ("BOOT V3", "WHEEL V1"),
    ("BOOT-V3", "WHEEL-V1"),
    ("Y2-BETA2-BOOT-V3", "Y2-BETA2-WHEEL-V1"),
    ("FLASH BOOT V3", "FLASH WHEEL V1"),
    ("beta2-01-wheel-v1-focused-test", "beta2-06-wheel-vibration-v1-test"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "beta2-06-wheel-vibration-v1-test.zip",
    "y2-beta2-wheel-v1-guarded-writer-package-manifest.json",
    "run_y2_beta2_wheel_v1_guarded_writer_offline.py",
    "run_y2_beta2_wheel_v1_guarded_flash.py",
    "Launch Y2 Beta2 Wheel V1 Guarded Flash.command",
    "FLASH WHEEL V1",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"wheel V1 writer anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
