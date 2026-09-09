#!/usr/bin/env python3
"""Execution boundary for the Stock 3.2 Stage 1 V4 repair."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v4_guarded_writer_offline.py"
BINDING_SHA256 = "ff1b679277aafa95f8d56d4c917bf2ccea850dc15050e34dcdf161e19fb9e0c1"
PACKAGE_SHA256 = "5a2b40a90df7b9888d2abfdd4854ea8c561b174d7471e2f46a65fbad7ab4ff10"
MANIFEST_SHA256 = "25121e553b8f6a6b3b761bf9b501216c9b309d4f5260a083d0220b1cda310416"
SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
PINNED_PYTHON = ROOT.parents[1] / "y2-rbox-toolchains/innioasis-readback-venv/bin/python"
PINNED_PYTHON_SHA256 = "abc1d6707b5f79cf5a1c6d9a851837d771096711ae7294f3d48a53c9ab8e551f"


class Stage1V4ExecutionGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_binding():
    if sha256_file(BINDING_PATH) != BINDING_SHA256:
        raise Stage1V4ExecutionGuardError("Stage 1 V4 writer binding drifted")
    spec = importlib.util.spec_from_file_location("stage1_v4_binding", BINDING_PATH)
    if spec is None or spec.loader is None:
        raise Stage1V4ExecutionGuardError(BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ensure_pinned_python() -> None:
    if not PINNED_PYTHON.is_file() or sha256_file(PINNED_PYTHON) != PINNED_PYTHON_SHA256:
        raise Stage1V4ExecutionGuardError("pinned updater Python 3.10 is missing or drifted")
    running_exact = Path(sys.executable).resolve() == PINNED_PYTHON.resolve()
    running_310 = sys.version_info[:2] == (3, 10)
    if not (running_exact and running_310):
        os.execv(
            str(PINNED_PYTHON),
            [str(PINNED_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]],
        )


def validated_plan(binding) -> dict[str, object]:
    plan = binding.offline_plan()
    required = {
        "binding": "beta-v2-stock-3.2.0-stage1-v4-broker-environment-repair",
        "package_sha256": PACKAGE_SHA256,
        "package_manifest_sha256": MANIFEST_SHA256,
        "scatter_sha256": "dc2f0769ed4697fe16846fab092a2d7fd91f6ea117957c9ec4b8ef5eca83e658",
        "write_count": 5, "whole_user_erase": False,
        "format_user_before_flash": False, "format_skippable_partitions": False,
        "protected_range_overlaps": 0, "preloader_target": "not-written",
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
        "android_full_readback_bytes": 859832320,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "state_preserving_update": True, "signed_app_verified": True,
        "execution_enabled": False, "device_accessed": False,
        "physical_tested": False, "publication_authorized": False,
    }
    drifted = {key: {"expected": expected, "actual": plan.get(key)}
               for key, expected in required.items() if plan.get(key) != expected}
    if drifted:
        raise Stage1V4ExecutionGuardError(f"guarded plan drifted: {drifted}")
    if plan.get("write_order") != ORDER or plan.get("postwrite_full_readbacks") != ORDER:
        raise Stage1V4ExecutionGuardError("write/readback order drifted")
    if plan.get("prewrite_table_probes") != ["MBR", "EBR1", "EBR2"]:
        raise Stage1V4ExecutionGuardError("prewrite identity probes drifted")
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    try:
        ensure_pinned_python()
        binding = load_binding()
        if args.offline:
            plan = validated_plan(binding)
            plan.update({"execution_wrapper": str(Path(__file__).resolve()),
                         "physical_execution_started": False})
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        validated_plan(binding)
        return binding.run_execute()
    except (Stage1V4ExecutionGuardError, RuntimeError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Stage 1 V4 guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
