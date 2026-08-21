#!/usr/bin/env python3
"""Build the isolated Beta v1.2.0 wheel-vibration V2 candidate."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_WHEEL_ITERATION"] = "v2"
runpy.run_path(
    str(Path(__file__).with_name("build_y2_beta2_wheel_v1.py")),
    run_name="__main__",
)
