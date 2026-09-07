#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V4."""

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


BASE = load("fm_v3_validator", ROOT / "00_tools/validate_y2_beta_v25_fm_stock_v3.py")
BUILDER = load("fm_v4_builder", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v4.py")
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v4"
BASE.BUILD_ID = BUILD_ID
BASE.PS_HEADER_TOKEN = "FM_PS_COLUMNS=8"
BASE.VALIDATOR.BUILD_ID = BUILD_ID
BASE.VALIDATOR.PACKAGE = (
    ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
)
BASE.VALIDATOR.EXPECTED_PACKAGE_SHA256 = (
    "351DBD96E57FA5E864F8EC614697AF9E12CE764F5E80FFACB9FA677FE3019C55"
)
BASE.VALIDATOR.APK = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}.apk"
)
BASE.VALIDATOR.REPORT = ROOT / f"build-intermediates/{BUILD_ID}-offline-validation.json"
BASE.VALIDATOR.builder = BUILDER.BASE


def validate():
    report = BASE.validate()
    client = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/"
              "Y2FMRadioBroker.java").read_text("utf-8")
    broker = (ROOT / f"build-intermediates/{BUILD_ID}/system/payloads/"
              "y2_boot_route_broker-v25.sh").read_text("ascii")
    if "LAST_STOP_ATTEMPT" in client or "now - lastAttempt" in client:
        raise RuntimeError("automatic cleanup burst can still reset by elapsed time")
    for token in ("restartCleanupBurst", "manual-launch-recovery",
                  "activity-return-recovery"):
        if token not in client:
            raise RuntimeError(f"explicit cleanup recovery trigger absent: {token}")
    for token in (
        "FM_PS_COLUMNS=8", "FM_PS_COLUMNS=9",
        '[ "$#" -eq "$FM_PS_COLUMNS" ] || exit 2',
        "FM_REQUEST_AGE_UPPER_MS", "write_fm_session launch-intent",
        "write_fm_session cleaned", '[ "$FM_SESSION_STATE" = cleaned ]',
    ):
        if token not in broker:
            raise RuntimeError(f"V4 root recovery contract absent: {token}")
    if broker.index("write_fm_session launch-intent") > broker.index(
            'am start -f 0x34000000 -n "$FM_ACTIVITY"'):
        raise RuntimeError("launch intent is not durable before side effect")
    report["checks"].extend([
        "fixed automatic stop-retry burst with explicit later recovery",
        "launch intent persisted before Stock FM side effect",
        "cleaned replay outcome separated from active session ownership",
        "exact supported ps layouts with malformed-row rejection",
        "conservative upper-bound 10-second request expiry",
    ])
    BASE.VALIDATOR.REPORT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
