#!/usr/bin/env python3
"""Execution boundary for the exact V15 overlay-quiesce test package."""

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
BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_v15_overlay_quiesce_guarded_writer_offline.py"
BINDING_SHA256 = "ee6387cd789b5ccdefcecfec0e2cf4207b6ede4a339db679dfecfc87bb063017"
PACKAGE_SHA256 = "80c72963892a4cb747b648554ccd3cd4fc3bc7ff93bae7cb32a6b554c605cdfc"
MANIFEST_SHA256 = "ed4d0a76358c6476e764217b93520ab45a63389d22097e16f46db246a8f73d7e"
SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
APPROVAL_TOKEN = "Y2-V25-V15-OVERLAY-QUIESCE-80C72963"
PINNED_PYTHON = ROOT.parents[1] / "y2-rbox-toolchains/innioasis-readback-venv/bin/python"
PINNED_PYTHON_SHA256 = "abc1d6707b5f79cf5a1c6d9a851837d771096711ae7294f3d48a53c9ab8e551f"


class GuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def ensure_pinned_python() -> None:
    if not PINNED_PYTHON.is_file() or sha256_file(PINNED_PYTHON) != PINNED_PYTHON_SHA256:
        raise GuardError("pinned updater Python is missing or drifted")
    if Path(sys.executable).resolve() != PINNED_PYTHON.resolve() or sys.version_info[:2] != (3, 10):
        os.execv(str(PINNED_PYTHON), [
            str(PINNED_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]
        ])


def load_binding():
    if not BINDING.is_file() or sha256_file(BINDING) != BINDING_SHA256:
        raise GuardError("V15 overlay-quiesce writer binding is missing or drifted")
    spec = importlib.util.spec_from_file_location("v15_overlay_binding", BINDING)
    assert spec is not None and spec.loader is not None
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    return binding


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approval-token")
    args = parser.parse_args()
    try:
        ensure_pinned_python()
        binding = load_binding()
        plan = binding.offline_plan()
        if plan["package_sha256"] != PACKAGE_SHA256:
            raise GuardError("V15 package identity mismatch")
        if plan["package_manifest_sha256"] != MANIFEST_SHA256:
            raise GuardError("V15 writer manifest identity mismatch")
        if plan["android_full_readback_sha256"] != SYSTEM_RAW_SHA256:
            raise GuardError("decoded Android payload identity mismatch")
        if plan["write_order"] != ORDER or plan["write_count"] != 5:
            raise GuardError("five-target order mismatch")
        if plan["protected_range_overlaps"] != 0:
            raise GuardError("protected target overlap detected")
        if not args.execute:
            plan["physical_execution_started"] = False
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        if args.approval_token != APPROVAL_TOKEN:
            raise GuardError("exact V15 physical approval token required")
        return binding.run_execute()
    except (GuardError, RuntimeError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"V15 overlay-quiesce guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
