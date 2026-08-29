#!/usr/bin/env python3
"""Build P14 V6 through the deterministic P14 assembler."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_P14_VARIANT"] = "v6"
runpy.run_path(
    str(Path(__file__).with_name(
        "build_y2_beta2_p14_boot_presentation_v1.py")),
    run_name="__main__",
)
