#!/usr/bin/env python3
"""Execution wrapper for the exact hash-bound P15 V2 physical test."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = (ROOT / "00_tools"
                / "run_y2_beta2_p15_stock_overlay_regression_v2_guarded_writer_offline.py")
BINDING_SHA256 = "1e704289ce2c7b5e212342267d4db384f03c49271103fcdef40d0733d682dcb9"
PACKAGE_SHA256 = "abcc0fe6bd61bd7ccfa805e76718cacf852d867f8d85c69afa493b405e36bad5"
MANIFEST_SHA256 = "3490decd90795eb252a3fa76c21dbfe2f43f3e3fb1f8b0349b43b7c8efa31a79"
SYSTEM_RAW_SHA256 = "d539b740039d5da938098787a60fef28b3609788a7ef60e1cac4749bbdea5deb"


class P15V2ExecutionGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_binding():
    if not BINDING_PATH.is_file() or sha256_file(BINDING_PATH) != BINDING_SHA256:
        raise P15V2ExecutionGuardError("P15 V2 writer binding is missing or drifted")
    spec = importlib.util.spec_from_file_location("p15_v2_binding", BINDING_PATH)
    if spec is None or spec.loader is None:
        raise P15V2ExecutionGuardError(BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


binding = load_binding()


def validated_plan() -> dict[str, object]:
    plan = binding.offline_plan()
    required = {
        "package_sha256": PACKAGE_SHA256,
        "package_manifest_sha256": MANIFEST_SHA256,
        "scatter_sha256":
            "dc2f0769ed4697fe16846fab092a2d7fd91f6ea117957c9ec4b8ef5eca83e658",
        "write_count": 5,
        "auxiliary_resets": 0,
        "whole_user_erase": False,
        "format_user_before_flash": False,
        "format_skippable_partitions": False,
        "protected_range_overlaps": 0,
        "preloader_target": "not-written",
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
        "focused_final_verifier":
            "five-target-full-readback; Android compared to pinned P14 V8 raw image",
        "android_full_readback_bytes": 859832320,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "state_preserving_update": True,
        "signed_app_verified": True,
        "execution_enabled": False,
        "device_accessed": False,
    }
    drifted = {key: {"expected": expected, "actual": plan.get(key)}
               for key, expected in required.items()
               if plan.get(key) != expected}
    if drifted:
        raise P15V2ExecutionGuardError(f"P15 V2 guarded plan drifted: {drifted}")
    if tuple(plan.get("write_order", [])) != binding.EXPECTED_FINAL_ORDER:
        raise P15V2ExecutionGuardError("P15 V2 write order drifted")
    if tuple(plan.get("prewrite_table_probes", [])) != tuple(binding.TABLE_PROBES):
        raise P15V2ExecutionGuardError("P15 V2 table probes drifted")
    if tuple(plan.get("postwrite_full_readbacks", [])) != binding.EXPECTED_FINAL_ORDER:
        raise P15V2ExecutionGuardError("P15 V2 full-readback order drifted")
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    try:
        if args.offline:
            plan = validated_plan()
            plan.update({"execution_wrapper": str(Path(__file__).resolve()),
                         "execution_wrapper_mode": "offline-preflight-only",
                         "physical_execution_started": False})
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        validated_plan()
        return binding.run_execute()
    except (P15V2ExecutionGuardError, binding.writer.GateCGuardError,
            zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"P15 V2 guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
