#!/usr/bin/env python3
"""Build P16 V2 with the cross-runtime protected-comparison correction."""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools/build_y2_beta2_p16_stock_rollback_recovery_v1.py"
spec = importlib.util.spec_from_file_location("p16_v2_builder_base", SOURCE)
if spec is None or spec.loader is None:
    raise RuntimeError(SOURCE)
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

builder.STEM = "beta2-p16-stock-rollback-recovery-v2-control"
builder.ITERATION = "v2-ignore-intentional-runtime-dependent-android-sentinel"
builder.OUT = builder.WORK / f"{builder.STEM}-test.zip"
builder.OUT_SHA = builder.WORK / f"{builder.STEM}-test.zip.sha256.txt"
builder.REPORT = builder.WORK / f"{builder.STEM}-build.json"


if __name__ == "__main__":
    builder.main()
