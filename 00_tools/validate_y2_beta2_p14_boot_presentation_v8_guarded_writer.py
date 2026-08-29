#!/usr/bin/env python3
"""Validate the exact P14 V8 state-preserving writer offline."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_P14_WRITER_VARIANT"] = "v8"
runpy.run_path(
    str(Path(__file__).with_name(
        "validate_y2_beta2_p14_boot_presentation_v5_guarded_writer.py")),
    run_name="__main__",
)
