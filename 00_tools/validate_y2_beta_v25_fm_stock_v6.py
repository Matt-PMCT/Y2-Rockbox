#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V6."""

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


BASE = load("fm_v4_validator", ROOT / "00_tools/validate_y2_beta_v25_fm_stock_v4.py")
BUILDER = load("fm_v6_builder", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v6.py")
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v6"
BASE.BUILD_ID = BUILD_ID
BASE.BASE.BUILD_ID = BUILD_ID
BASE.BASE.PS_HEADER_TOKEN = "FM_PS_COLUMNS=8"
BASE.BASE.VALIDATOR.BUILD_ID = BUILD_ID
BASE.BASE.VALIDATOR.PACKAGE = (
    ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip")
BASE.BASE.VALIDATOR.EXPECTED_PACKAGE_SHA256 = (
    "C89CB6375827A8424560BADA4D6940DAC71F1C1C9A0D4976ABB528AD8A6146AA")
BASE.BASE.VALIDATOR.APK = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}.apk")
BASE.BASE.VALIDATOR.REPORT = ROOT / f"build-intermediates/{BUILD_ID}-offline-validation.json"
BASE.BASE.VALIDATOR.builder = BUILDER.BASE


def validate():
    report = BASE.validate()
    client = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/"
              "Y2FMRadioBroker.java").read_text("utf-8")
    broker = (ROOT / f"build-intermediates/{BUILD_ID}/system/payloads/"
              "y2_boot_route_broker-v25.sh").read_text("ascii")
    for token in (
        "public static synchronized boolean requestLaunch",
        "public static synchronized void stopReturnedSession",
        "private static synchronized void pollResponse",
        "drainResponse(appContext, expectedOperation,",
        "pendingMatches(preferences, expectedOperation,",
    ):
        if token not in client:
            raise RuntimeError(f"serialized tuple consumption absent: {token}")
    for token in (
        '[ "$FM_PS_PID" -gt 1 ] 2>/dev/null || exit 2',
        'case "$3" in ""|*[!0-9]*) exit 2 ;; esac',
        'case "$4" in ""|*[!0-9]*) exit 2 ;; esac',
        'case "$5" in ""|*[!0-9]*) exit 2 ;; esac',
    ):
        if token not in broker:
            raise RuntimeError(f"strict process-row validation absent: {token}")
    report["checks"].extend([
        "serialized FM client transitions and tuple-bound response consumption",
        "non-system positive PID plus numeric process-row validation",
    ])
    BASE.BASE.VALIDATOR.REPORT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
