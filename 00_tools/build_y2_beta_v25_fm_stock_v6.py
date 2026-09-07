#!/usr/bin/env python3
"""Build FM Stage 2 V6 after serialized tuple consumption and PID hardening."""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "fm_stage2_v2", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v2.py")
V2 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(V2)
BASE = V2.BASE
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v6"
BASE.BUILD_ID = BUILD_ID
BASE.VERSION_CODE = 133
BASE.WORK = ROOT / f"build-intermediates/{BUILD_ID}"
BASE.APK = (ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
            f"rockbox-y2-{BUILD_ID}.apk")
BASE.FULL = (ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
             f"rockbox-y2-{BUILD_ID}-full.zip")
BASE.OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
BASE.REPORT = BASE.WORK / "build-report.json"
BASE.MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
BASE.WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"


if __name__ == "__main__":
    BASE.main()
