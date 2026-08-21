#!/usr/bin/env python3
"""Focused offline validation for wheel-vibration V3."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_WHEEL_ITERATION"] = "v3"
os.environ["Y2_WHEEL_EXPECTED_PACKAGE_SHA256"] = (
    "760DD3CE198B78516468F96ED0BB9E76715D1CE747B205ED50C0D403D59417F1"
)
os.environ["Y2_WHEEL_EXPECTED_APK_SHA256"] = (
    "EEABD6E3952FE6B8440D27B3CBE9D6D598DD8ECAB2E48A5C4BC340B321B1BEA2"
)
runpy.run_path(
    str(Path(__file__).with_name("validate_y2_beta2_wheel_v1.py")),
    run_name="__main__",
)
