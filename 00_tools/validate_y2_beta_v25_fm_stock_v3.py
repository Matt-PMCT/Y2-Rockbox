#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V3."""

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
    "fm_stage2_v3_builder",
    ROOT / "00_tools/build_y2_beta_v25_fm_stock_v3.py",
)
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v3"
PS_HEADER_TOKEN = '*PID*NAME*|*PID*CMD*'
VALIDATOR.BUILD_ID = BUILD_ID
VALIDATOR.PACKAGE = (
    ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
)
VALIDATOR.EXPECTED_PACKAGE_SHA256 = (
    "F70D4417CE379CAFD4951E4352DCD34453926464B969CEE042BC04BF56B18971"
)
VALIDATOR.APK = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}.apk"
)
VALIDATOR.REPORT = ROOT / f"build-intermediates/{BUILD_ID}-offline-validation.json"
VALIDATOR.builder = BUILDER.BASE


def validate():
    report = VALIDATOR.validate()
    client = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/"
              "Y2FMRadioBroker.java").read_text("utf-8")
    provider = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/"
                "Y2BootRouteProvider.java").read_text("utf-8")
    broker = (ROOT / f"build-intermediates/{BUILD_ID}/system/payloads/"
              "y2_boot_route_broker-v25.sh").read_text("ascii")
    for token in (
        'SESSION_BOOT_ID = "session_boot_id"',
        'PENDING_BOOT_ID = "pending_boot_id"',
        'clearClientState(context, "stale-boot-state")',
        'queueStop(appContext, preferences(appContext))',
        'error-launch-cleaned',
        'MAX_STOP_RETRIES = 3',
    ):
        if token not in client:
            raise RuntimeError(f"FM client recovery contract absent: {token}")
    if client.index("boolean committed = preferences.edit()") > client.index(
            'publishRequest(appContext, "launch"'):
        raise RuntimeError("FM launch intent is not durable before publication")
    for token in (
        'another FM request is already active',
        'KIND_RESPONSE.equals(activeKind)',
        '.putString(OPERATION, operation)',
    ):
        if token not in provider:
            raise RuntimeError(f"FM provider idempotence absent: {token}")
    for token in (
        '[ -x /system/bin/ps ] || return 2',
        PS_HEADER_TOKEN,
        'fm_antenna_connected',
        'FM_REQUEST_AGE',
        'error-process-state-unknown',
        'am broadcast --user 0 -a "$FM_STOP_ACTION" -p "$FM_PACKAGE"',
    ):
        if token not in broker:
            raise RuntimeError(f"FM root safety contract absent: {token}")
    action_case = broker[broker.rindex('case "$ACTION" in'):]
    ready = action_case[action_case.index("    ready)"):
                        action_case.index("    poll)")]
    if "FM_REQUEST_URI" in ready:
        raise RuntimeError("optional FM still gates established readiness")
    poll = action_case[action_case.index("    poll)"):
                       action_case.index("    *)")]
    if poll.index("process_usb_cleanup_request") > poll.index(
            "process_fm_request"):
        raise RuntimeError("FM runs before established USB cleanup")
    report["checks"].extend([
        "durable boot-scoped FM session and bounded cleanup recovery",
        "idempotent current-boot FM mailbox publication",
        "root antenna recheck and request expiry",
        "package-scoped stop with fail-closed process enumeration",
        "optional FM isolated from readiness and ordered after USB cleanup",
    ])
    VALIDATOR.REPORT.write_text(json.dumps(report, indent=2) + "\n", "utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
