#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V7."""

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
BUILDER = load("fm_v7_builder", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v7.py")
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v7"
BASE.BUILD_ID = BUILD_ID
BASE.BASE.BUILD_ID = BUILD_ID
BASE.BASE.PS_HEADER_TOKEN = "FM_PS_COLUMNS=8"
BASE.BASE.VALIDATOR.BUILD_ID = BUILD_ID
BASE.BASE.VALIDATOR.PACKAGE = (
    ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip")
BASE.BASE.VALIDATOR.EXPECTED_PACKAGE_SHA256 = (
    "6FFBF2EF286B2446B6218AA9D613054CF3E4CF3CFF04B0221878E92E4F7FCA4F")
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
        "private static synchronized void pollResponse",
        "drainResponse(appContext, expectedOperation,",
    ):
        if token not in client:
            raise RuntimeError(f"serialized tuple consumption absent: {token}")
    toast = client[client.index("private static void showNoAntennaToast"):
                   client.index("private static boolean isWiredAntennaConnected")]
    if "RESPONSE_HANDLER.post" not in toast or "Toast.makeText" not in toast:
        raise RuntimeError("no-antenna UI is not dispatched wholly on main looper")
    target_case = broker[broker.index('case "$FM_PS_NAME" in'):
                         broker.index("esac", broker.index('case "$FM_PS_NAME" in'))]
    if '[ "$FM_PS_PID" -gt 1 ]' not in target_case:
        raise RuntimeError("target PID safety check is not scoped to target rows")
    numeric_checks = broker.index('case "$3" in') < broker.index(
        'case "$FM_PS_NAME" in')
    if not numeric_checks:
        raise RuntimeError("full process rows are not validated before selection")
    report["checks"].extend([
        "API-19 no-antenna Toast wholly dispatched on main looper",
        "valid PID-one system rows accepted while target PID zero/one is rejected",
        "serialized tuple-bound FM client lifecycle retained",
    ])
    BASE.BASE.VALIDATOR.REPORT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
