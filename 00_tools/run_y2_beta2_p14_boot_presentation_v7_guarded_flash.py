#!/usr/bin/env python3
"""Execution wrapper for the exact hash-bound P14 V7 physical test."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_P14_WRITER_VARIANT"] = "v7"
runpy.run_path(
    str(Path(__file__).with_name(
        "run_y2_beta2_p14_boot_presentation_v5_guarded_flash.py")),
    run_name="__main__",
)
