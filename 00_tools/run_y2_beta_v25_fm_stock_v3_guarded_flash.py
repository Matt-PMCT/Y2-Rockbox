#!/usr/bin/env python3
"""Execution boundary for the exact Beta V2.5 FM V3 test candidate."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = ROOT / "00_tools/run_y2_beta_v25_fm_stock_v3_guarded_writer_offline.py"
BINDING_SHA256 = "c0cb45acab35779a3ac1648ab30c1e9df24cf4e9c2c2e0cefc0aaaf490a90794"
PACKAGE_SHA256 = "f70d4417ce379cafd4951e4352dcd34453926464b969cee042bc04bf56b18971"
MANIFEST_SHA256 = "9d6289913653481be397d7d54983cf56b0fa52de0746d2a5ad6c4955e20e2660"
SYSTEM_RAW_SHA256 = "32e2fd3536ebeda487768b2212e1be0544fca86fbd2a6ad6ddc6d9f0651326bc"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]


class ExecutionGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_binding():
    if sha256_file(BINDING_PATH) != BINDING_SHA256:
        raise ExecutionGuardError("Beta V2.5 FM V3 writer binding drifted")
    spec = importlib.util.spec_from_file_location("v25_fm_v3_binding", BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


binding = load_binding()


def validated_plan() -> dict[str, object]:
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
               for key, expected in required.items()
               if plan.get(key) != expected}
    if drifted:
        raise ExecutionGuardError(f"guarded plan drifted: {drifted}")
    if plan.get("write_order") != ORDER:
        raise ExecutionGuardError("write order drifted")
    if plan.get("postwrite_full_readbacks") != ORDER:
        raise ExecutionGuardError("readback order drifted")
    if plan.get("prewrite_table_probes") != ["MBR", "EBR1", "EBR2"]:
        raise ExecutionGuardError("table probes drifted")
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
            plan["physical_execution_started"] = False
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        validated_plan()
        return binding.run_execute()
    except (ExecutionGuardError, binding.writer.GateCGuardError,
            zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"Beta V2.5 FM V3 guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
