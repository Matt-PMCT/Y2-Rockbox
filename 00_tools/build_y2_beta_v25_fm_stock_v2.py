#!/usr/bin/env python3
"""Build FM Stage 2 V2 with the physically accepted V3 presentation guard.

The FM system and official Stock 3.2 kernel merge remain those of the focused
V1 candidate. V2 adds the reviewed FM lifecycle repairs and replaces only the
route guard in boot/recovery with the guard physically accepted in Stage 1.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


BASE = load("fm_stage2_v1", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v1.py")
PRESENTATION = load(
    "stage1_presentation_v3",
    ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v3.py",
)

BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v2"
BASE.BUILD_ID = BUILD_ID
BASE.VERSION_CODE = 129
BASE.WORK = ROOT / f"build-intermediates/{BUILD_ID}"
BASE.APK = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}.apk"
)
BASE.FULL = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}-full.zip"
)
BASE.OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
BASE.REPORT = BASE.WORK / "build-report.json"
BASE.MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
BASE.WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"

ORIGINAL_MERGE = BASE.merge_beta_ramdisk
GUARD = PRESENTATION.GUARD_SOURCE.read_bytes()


def merge_with_accepted_guard(name: str, old_stock: bytes, beta: bytes,
                              fm_stock: bytes):
    image, report = ORIGINAL_MERGE(name, old_stock, beta, fm_stock)
    image, guard_report = PRESENTATION.patch_image(name, image, GUARD)
    report["stage1_v3_presentation_guard"] = guard_report
    return image, report


BASE.merge_beta_ramdisk = merge_with_accepted_guard


if __name__ == "__main__":
    BASE.main()
