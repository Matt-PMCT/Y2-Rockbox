#!/usr/bin/env python3
"""Execution wrapper for the exact hash-bound P14 V5 physical test."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VARIANT = os.environ.get("Y2_P14_WRITER_VARIANT", "v5")
if VARIANT not in ("v5", "v6", "v7"):
    raise RuntimeError(f"unsupported P14 writer variant: {VARIANT}")
VARIANT_LABEL = VARIANT.upper()
BINDING_PATH = (ROOT / "00_tools"
                / "run_y2_beta2_p14_boot_presentation_v5_guarded_writer_offline.py")
BINDING_SHA256 = "ac92eee2d31cf346d9ec5ddb1db262d2747d9588761e909cf70d5d7f8847da92"
PACKAGE_SHA256 = {
    "v5": "48efd12d0afe50f22a900878cd99a7967c371ebbb61eee3e87905a9014655147",
    "v6": "59449b90b05de4b99344c9f0522c781eb23ef6a9180b549300b700b3a057960f",
    "v7": "42b88e8aa64691b9baa478d3c41d9df5636ab70c4d299d992a0b578061dcb1f0",
}[VARIANT]
MANIFEST_SHA256 = {
    "v5": "baef4a7812b58ba345fad2b1c59e6141312943da994189cdc1b6ea2389afab8c",
    "v6": "cbaa6d518479a17da87bae1427277a51d8398a71cab44a243ba3e1364f04b6a0",
    "v7": "1d8d956df0fecf2614d9472c4a882ed2d6567fb5a5cd2ecf10dbe128ecb45591",
}[VARIANT]
SYSTEM_RAW_SHA256 = {
    "v5": "4c43651a837d3c5fd37924c7b38a3b2dc2fa7a6405983ce623e5c970d41695c2",
    "v6": "efdd346f4d2bd1e64efa875a3a7619d49c58a88ff05b33b42cc19c579d1702dc",
    "v7": "b651b0ce0196e42bb062302fcb971b52a6a0627fcf968319f524c3f84ab2850f",
}[VARIANT]


class P14V5ExecutionGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_binding():
    if (not BINDING_PATH.is_file()
            or sha256_file(BINDING_PATH) != BINDING_SHA256):
        raise P14V5ExecutionGuardError(
            "Validated P14 V5 writer binding is missing or drifted")
    spec = importlib.util.spec_from_file_location("p14_v5_binding", BINDING_PATH)
    if spec is None or spec.loader is None:
        raise P14V5ExecutionGuardError(BINDING_PATH)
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
            f"five-target-full-readback; Android compared to pinned P14 {VARIANT_LABEL} raw image",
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
        raise P14V5ExecutionGuardError(f"P14 V5 guarded plan drifted: {drifted}")
    if tuple(plan.get("write_order", [])) != binding.EXPECTED_FINAL_ORDER:
        raise P14V5ExecutionGuardError("P14 V5 write order drifted")
    if tuple(plan.get("prewrite_table_probes", [])) != tuple(binding.TABLE_PROBES):
        raise P14V5ExecutionGuardError("P14 V5 table probes drifted")
    if tuple(plan.get("postwrite_full_readbacks", [])) != binding.EXPECTED_FINAL_ORDER:
        raise P14V5ExecutionGuardError("P14 V5 full readback order drifted")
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
    except (P14V5ExecutionGuardError, binding.writer.GateCGuardError,
            zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"P14 {VARIANT_LABEL} guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
