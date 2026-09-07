#!/usr/bin/env python3
"""Execution boundary for the isolated Beta V2 + Stock 3.2.0 candidate."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v2_guarded_writer_offline.py"
BINDING_SHA256 = "33da1c96684c76e7ef205842fd447346d2c19a1b802977cbccf8761927906a39"
PACKAGE_SHA256 = "f3b64cafa50b14e6e63090974738ee8f66f0d060c1d9cb0fff2b4ee67a5cc1f5"
MANIFEST_SHA256 = "edfd4dbd7a328ce0bc120571ace6f6593f5bab8ef003da2bdba38819a44b320e"
SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]


class Stage1ExecutionGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_binding():
    if BINDING_SHA256 == "TO_BE_PINNED":
        raise Stage1ExecutionGuardError("writer binding hash is not pinned")
    if not BINDING_PATH.is_file() or sha256_file(BINDING_PATH) != BINDING_SHA256:
        raise Stage1ExecutionGuardError("Stage 1 writer binding is missing or drifted")
    spec = importlib.util.spec_from_file_location("stage1_binding", BINDING_PATH)
    if spec is None or spec.loader is None:
        raise Stage1ExecutionGuardError(BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validated_plan(binding) -> dict[str, object]:
    plan = binding.offline_plan()
    required = {
        "package_sha256": PACKAGE_SHA256,
        "package_manifest_sha256": MANIFEST_SHA256,
        "scatter_sha256": "dc2f0769ed4697fe16846fab092a2d7fd91f6ea117957c9ec4b8ef5eca83e658",
        "write_count": 5,
        "whole_user_erase": False,
        "format_user_before_flash": False,
        "format_skippable_partitions": False,
        "protected_range_overlaps": 0,
        "preloader_target": "not-written",
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
        "android_full_readback_bytes": 859832320,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "state_preserving_update": True,
        "signed_app_verified": True,
        "execution_enabled": False,
        "device_accessed": False,
        "physical_tested": False,
        "publication_authorized": False,
    }
    drifted = {key: {"expected": expected, "actual": plan.get(key)}
               for key, expected in required.items() if plan.get(key) != expected}
    if drifted:
        raise Stage1ExecutionGuardError(f"guarded plan drifted: {drifted}")
    if plan.get("write_order") != ORDER or plan.get("postwrite_full_readbacks") != ORDER:
        raise Stage1ExecutionGuardError("write/readback order drifted")
    if plan.get("prewrite_table_probes") != ["MBR", "EBR1", "EBR2"]:
        raise Stage1ExecutionGuardError("prewrite identity probes drifted")
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    try:
        binding = load_binding()
        if args.offline:
            plan = validated_plan(binding)
            plan.update({"execution_wrapper": str(Path(__file__).resolve()),
                         "physical_execution_started": False})
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        validated_plan(binding)
        return binding.run_execute()
    except (Stage1ExecutionGuardError, RuntimeError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Stage 1 guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
