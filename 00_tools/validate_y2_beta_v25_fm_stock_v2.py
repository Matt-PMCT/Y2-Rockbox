#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V2."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


VALIDATOR = load(
    "fm_stage2_v1_validator",
    ROOT / "00_tools/validate_y2_beta_v25_fm_stock_v1.py",
)
BUILDER = load(
    "fm_stage2_v2_builder",
    ROOT / "00_tools/build_y2_beta_v25_fm_stock_v2.py",
)
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v2"
VALIDATOR.BUILD_ID = BUILD_ID
VALIDATOR.PACKAGE = (
    ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
)
VALIDATOR.EXPECTED_PACKAGE_SHA256 = (
    "C0CBEE66152949357B7764545A936CF853B929CC756D43C386FB2FD7142463C1"
)
VALIDATOR.APK = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}.apk"
)
VALIDATOR.REPORT = ROOT / f"build-intermediates/{BUILD_ID}-offline-validation.json"
VALIDATOR.builder = BUILDER.BASE


if __name__ == "__main__":
    print(json.dumps(VALIDATOR.validate(), indent=2))
