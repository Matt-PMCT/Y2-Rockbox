#!/usr/bin/env python3
"""Expose the exact P14 V8 guarded-writer offline plan."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_P14_WRITER_VARIANT"] = "v8"
runpy.run_path(
    str(Path(__file__).with_name(
        "run_y2_beta2_p14_boot_presentation_v5_guarded_writer_offline.py")),
    run_name="__main__",
)
