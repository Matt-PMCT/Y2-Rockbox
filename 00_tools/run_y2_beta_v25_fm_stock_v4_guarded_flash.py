#!/usr/bin/env python3
"""Execution boundary for the exact Beta V2.5 FM V4 test candidate."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = ROOT / "00_tools/run_y2_beta_v25_fm_stock_v4_guarded_writer_offline.py"
BINDING_SHA256 = "78cac902f0fbefdaadc6eaa62fff7f0899aea8b93a74e6c434f350598dffef6f"
PACKAGE_SHA256 = "351dbd96e57fa5e864f8ec614697af9e12ce764f5e80ffacb9fa677fe3019c55"
MANIFEST_SHA256 = "2a7be835729e06ccd0927ddf9651506151295dcd80b7f87ae34ac7b7440004bb"
SYSTEM_RAW_SHA256 = "6aa415ef1c1a7ba130ec6e7b1dd8c4c4d4fbd9a3453b405dfb2d8a385161b27c"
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
        raise ExecutionGuardError("Beta V2.5 FM V4 writer binding drifted")
    spec = importlib.util.spec_from_file_location("v25_fm_v4_binding", BINDING_PATH)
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
        print(f"Beta V2.5 FM V4 guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
