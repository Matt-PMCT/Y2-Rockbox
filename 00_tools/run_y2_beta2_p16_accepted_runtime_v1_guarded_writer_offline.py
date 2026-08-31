#!/usr/bin/env python3
"""Fail-closed P16 binding for reinstalling the accepted P15 runtime."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path

from _y2_beta2_p16_recovery_paths import (
    ACCEPTED_MANIFEST,
    ACCEPTED_MANIFEST_SHA256,
    ACCEPTED_PACKAGE,
    ACCEPTED_PACKAGE_SHA256,
    ACCEPTED_SYSTEM_RAW,
    ACCEPTED_SYSTEM_RAW_BYTES,
    ACCEPTED_SYSTEM_RAW_SHA256,
    ROOT,
    ensure_updater_python,
    require_file,
)


ensure_updater_python()


SOURCE_BINDING = ROOT / "00_tools/run_y2_beta2_p15_stock_overlay_regression_v3_guarded_writer_offline.py"


def load_binding():
    spec = importlib.util.spec_from_file_location("y2_p16_accepted_p15_binding", SOURCE_BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(SOURCE_BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


p15 = load_binding()
writer = p15.writer


def bind_inputs() -> None:
    require_file(ACCEPTED_PACKAGE, ACCEPTED_PACKAGE_SHA256, "accepted P15 package")
    require_file(ACCEPTED_MANIFEST, ACCEPTED_MANIFEST_SHA256, "accepted P15 manifest")
    require_file(ACCEPTED_SYSTEM_RAW, ACCEPTED_SYSTEM_RAW_SHA256, "accepted P15 raw system")
    if ACCEPTED_SYSTEM_RAW.stat().st_size != ACCEPTED_SYSTEM_RAW_BYTES:
        raise RuntimeError("accepted P15 raw system size drifted")
    p15.LOCKED_PACKAGE = ACCEPTED_PACKAGE
    p15.LOCKED_PACKAGE_SHA256 = ACCEPTED_PACKAGE_SHA256
    p15.LOCKED_MANIFEST = ACCEPTED_MANIFEST
    p15.LOCKED_MANIFEST_SHA256 = ACCEPTED_MANIFEST_SHA256
    p15.SYSTEM_RAW = ACCEPTED_SYSTEM_RAW
    p15.SYSTEM_RAW_SHA256 = ACCEPTED_SYSTEM_RAW_SHA256
    p15.SYSTEM_RAW_BYTES = ACCEPTED_SYSTEM_RAW_BYTES
    p15.bind_candidate()


def offline_plan() -> dict[str, object]:
    bind_inputs()
    plan = p15.offline_plan()
    required = {
        "package_sha256": ACCEPTED_PACKAGE_SHA256,
        "package_manifest_sha256": ACCEPTED_MANIFEST_SHA256,
        "write_count": 5,
        "auxiliary_resets": 0,
        "whole_user_erase": False,
        "format_user_before_flash": False,
        "format_skippable_partitions": False,
        "protected_range_overlaps": 0,
        "preloader_target": "not-written",
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
        "android_full_readback_bytes": ACCEPTED_SYSTEM_RAW_BYTES,
        "android_full_readback_sha256": ACCEPTED_SYSTEM_RAW_SHA256,
        "state_preserving_update": True,
        "signed_app_verified": True,
        "execution_enabled": False,
        "device_accessed": False,
    }
    drifted = {key: {"expected": expected, "actual": plan.get(key)}
               for key, expected in required.items() if plan.get(key) != expected}
    if drifted:
        raise RuntimeError(f"P16 accepted-runtime plan drifted: {drifted}")
    if tuple(plan["write_order"]) != p15.EXPECTED_FINAL_ORDER:
        raise RuntimeError("P16 accepted-runtime write order drifted")
    plan.update({
        "binding": "beta2-p16-v1-accepted-p15-runtime-reinstall",
        "accepted_source_commit": "38945ce096aa701137eb80d8d3a36c507a2a28ec",
        "accepted_physical_evidence": "Progress logs/p15-v3-physical-pass/evidence-summary.md",
        "next_authority_required": "separate explicit physical reinstall approval",
    })
    return plan


def run_execute() -> int:
    bind_inputs()
    offline_plan()
    return p15.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"P16 accepted-runtime offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
