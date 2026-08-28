#!/usr/bin/env python3
"""Run focused validation for the P14 V6 physical candidate."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_P14_VALIDATION_VARIANT"] = "v6"
runpy.run_path(
    str(Path(__file__).with_name(
        "validate_y2_beta2_p14_boot_presentation_v5.py")),
    run_name="__main__",
)
