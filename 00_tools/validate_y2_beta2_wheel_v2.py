#!/usr/bin/env python3
"""Focused offline validation for wheel-vibration V2."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_WHEEL_ITERATION"] = "v2"
os.environ["Y2_WHEEL_EXPECTED_PACKAGE_SHA256"] = (
    "1FB76BB4147EEE86F143B6FE689C9FBFEFDFEC2CE09AB26AB265B998EF407CC0"
)
os.environ["Y2_WHEEL_EXPECTED_APK_SHA256"] = (
    "C497E311C3718506624D71A6B8D77A30ADDC35E5BB486EB20D23B90E4CC7766F"
)
runpy.run_path(
    str(Path(__file__).with_name("validate_y2_beta2_wheel_v1.py")),
    run_name="__main__",
)
