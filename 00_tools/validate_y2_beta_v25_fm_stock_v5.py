#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V5."""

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
BUILDER = load("fm_v5_builder", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v5.py")
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v5"
BASE.BUILD_ID = BUILD_ID
BASE.BASE.BUILD_ID = BUILD_ID
BASE.BASE.PS_HEADER_TOKEN = "FM_PS_COLUMNS=8"
BASE.BASE.VALIDATOR.BUILD_ID = BUILD_ID
BASE.BASE.VALIDATOR.PACKAGE = (
    ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip")
BASE.BASE.VALIDATOR.EXPECTED_PACKAGE_SHA256 = (
    "DF0BD59EC8C53D0BF735FB835D10F34184D0D074B7D748DBEAC367FBB39CC982")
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
        "pendingMatches(pendingState, expectedOperation,",
        "expectedRequestId, expectedBootId",
        "scheduleResponsePoll(appContext, expectedOperation,",
    ):
        if token not in client:
            raise RuntimeError(f"request-bound response poll absent: {token}")
    intent = broker.index('if [ "$FM_SESSION_STATE" = launch-intent ]')
    launched = broker.index('if [ "$FM_SESSION_STATE" != launched ]', intent)
    intent_block = broker[intent:launched]
    if "kill_stock_processes" not in intent_block or "error-launch-cleaned" not in intent_block:
        raise RuntimeError("uncertain launch-intent replay is not forced through cleanup")
    process_check = broker.index("stock_process_running", launched)
    if process_check < launched:
        raise RuntimeError("package process incorrectly proves launch-intent replay")
    report["checks"].extend([
        "response poll callbacks bound to originating operation/request/boot",
        "uncertain launch-intent replay cleaned instead of inferred from package PID",
    ])
    BASE.BASE.VALIDATOR.REPORT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
