#!/usr/bin/env python3
"""Validate the P16 V2 cross-runtime recovery control package."""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools/validate_y2_beta2_p16_stock_rollback_recovery_v1.py"
spec = importlib.util.spec_from_file_location("p16_v2_validator_base", SOURCE)
if spec is None or spec.loader is None:
    raise RuntimeError(SOURCE)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

validator.STEM = "beta2-p16-stock-rollback-recovery-v2-control"
validator.CANDIDATE = validator.WORK / f"{validator.STEM}-test.zip"
validator.REPORT = validator.WORK / f"{validator.STEM}-focused-validation.json"


if __name__ == "__main__":
    validator.main()
