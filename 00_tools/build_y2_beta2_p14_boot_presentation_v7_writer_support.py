#!/usr/bin/env python3
"""Generate the exact P14 V7 guarded-writer package-member manifest."""

from __future__ import annotations

import os
import runpy
from pathlib import Path


os.environ["Y2_P14_WRITER_VARIANT"] = "v7"
runpy.run_path(
    str(Path(__file__).with_name(
        "build_y2_beta2_p14_boot_presentation_v5_writer_support.py")),
    run_name="__main__",
)
