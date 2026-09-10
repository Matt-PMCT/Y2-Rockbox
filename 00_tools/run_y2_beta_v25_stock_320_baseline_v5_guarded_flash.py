#!/usr/bin/env python3
"""Execution boundary for the Stock 3.2 Stage 1 V5 repair."""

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
BINDING_PATH = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v5_guarded_writer_offline.py"
BINDING_SHA256 = "fb9adefc24c0971b842813f2fb8b7078f830fdf0454ddb2e9c0dd477d94d2a31"
PACKAGE_SHA256 = "bec7b97737c3f6ef1e4594540116fb38f41bb5837cfeb34d86a7cc0d153302f8"
MANIFEST_SHA256 = "5691b75a79bf44ad966c790db6b05ac803dfb8e0dd535fc6cccba41b636f2fdf"
SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
PINNED_PYTHON = ROOT.parents[1] / "y2-rbox-toolchains/innioasis-readback-venv/bin/python"
PINNED_PYTHON_SHA256 = "abc1d6707b5f79cf5a1c6d9a851837d771096711ae7294f3d48a53c9ab8e551f"


class Stage1V5ExecutionGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_binding():
    if sha256_file(BINDING_PATH) != BINDING_SHA256:
        raise Stage1V5ExecutionGuardError("Stage 1 V5 writer binding drifted")
    spec = importlib.util.spec_from_file_location("stage1_v5_binding", BINDING_PATH)
    if spec is None or spec.loader is None:
        raise Stage1V5ExecutionGuardError(BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ensure_pinned_python() -> None:
    if not PINNED_PYTHON.is_file() or sha256_file(PINNED_PYTHON) != PINNED_PYTHON_SHA256:
        raise Stage1V5ExecutionGuardError("pinned updater Python 3.10 is missing or drifted")
    if Path(sys.executable).resolve() != PINNED_PYTHON.resolve() or sys.version_info[:2] != (3, 10):
        os.execv(str(PINNED_PYTHON),
                 [str(PINNED_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]])


def validated_plan(binding) -> dict[str, object]:
    plan = binding.offline_plan()
    required = {
        "binding": "beta-v2-stock-3.2.0-stage1-v5-first-boot-lifecycle-repair",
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
        raise Stage1V5ExecutionGuardError(f"guarded plan drifted: {drifted}")
    if plan.get("write_order") != ORDER or plan.get("postwrite_full_readbacks") != ORDER:
        raise Stage1V5ExecutionGuardError("write/readback order drifted")
    if plan.get("prewrite_table_probes") != ["MBR", "EBR1", "EBR2"]:
        raise Stage1V5ExecutionGuardError("prewrite identity probes drifted")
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
    except (Stage1V5ExecutionGuardError, RuntimeError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Stage 1 V5 guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
