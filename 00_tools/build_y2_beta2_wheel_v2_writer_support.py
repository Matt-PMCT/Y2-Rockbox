#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for wheel-vibration V2."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_wheel_v1_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-wheel-v2-writer-support.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("wheel-vibration V1", "wheel-vibration V2"),
    ("Wheel-Vibration V1", "Wheel-Vibration V2"),
    ("WHEEL V1", "WHEEL V2"),
    ("Wheel V1", "Wheel V2"),
    ("WheelV1", "WheelV2"),
    ("wheel-vibration-v1", "wheel-vibration-v2"),
    ("wheel_vibration_v1", "wheel_vibration_v2"),
    ("wheel-v1", "wheel-v2"),
    ("wheel_v1", "wheel_v2"),
    ("WHEEL-V1", "WHEEL-V2"),
    ("Wheel-V1", "Wheel-V2"),
)
for old, new in replacements:
    text = text.replace(old, new)

# The V1 generator inherits a historical display-only binding label after its
# boot-v3 transformations. Add the exact V2 normalization before it runs.
anchor = (
    '    ("beta2-01-wheel-v2-focused-test", '
    '"beta2-06-wheel-vibration-v2-test"),\n'
)
if anchor not in text:
    raise SystemExit("wheel V2 binding normalization anchor drifted")
text = text.replace(
    anchor,
    anchor
    + '    ("beta2-01-wheel-vibration-v2-focused-test", '
      '"beta2-06-wheel-vibration-v2-test"),\n',
)

required = (
    "beta2-06-wheel-vibration-v2-test.zip",
    "y2-beta2-wheel-v2-guarded-writer-package-manifest.json",
    "run_y2_beta2_wheel_v2_guarded_writer_offline.py",
    "run_y2_beta2_wheel_v2_guarded_flash.py",
    "Launch Y2 Beta2 Wheel V2 Guarded Flash.command",
    "FLASH WHEEL V2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"wheel V2 writer anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
