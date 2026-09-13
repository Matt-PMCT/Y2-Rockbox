#!/usr/bin/env python3
"""Execution boundary for the exact V18 route-handoff test package."""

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
BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_v18_route_handoff_repair_guarded_writer_offline.py"
BINDING_SHA256 = "597377926c26994ec77b0d9c898a043d8b63c6b3bd3a8ce3e07c42b51eb0000a"
PACKAGE_SHA256 = "387608c01c09db8055040e119da1720f07762d66922ec938357b3e4e90d87f7b"
MANIFEST_SHA256 = "ed2b5d63263204067587c0b657a8f3f5df193fc112a52fc1d3f464594ec43bb9"
SYSTEM_RAW_SHA256 = "2a8e20c16c6ca2be37c82a0b6fac96497bac8dda272a1b2a52358a87d18ddbf7"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
APPROVAL_TOKEN = "Y2-V25-V18-ROUTE-HANDOFF-387608C0"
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
        os.execv(str(PINNED_PYTHON), [str(PINNED_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]])


def load_binding():
    if not BINDING.is_file() or sha256_file(BINDING) != BINDING_SHA256:
        raise GuardError("V18 writer binding is missing or drifted")
    spec = importlib.util.spec_from_file_location("v18_route_handoff_binding", BINDING)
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
        if plan["package_sha256"] != PACKAGE_SHA256 or plan["package_manifest_sha256"] != MANIFEST_SHA256:
            raise GuardError("V18 package binding mismatch")
        if plan["android_full_readback_sha256"] != SYSTEM_RAW_SHA256:
            raise GuardError("decoded Android payload identity mismatch")
        if plan["write_order"] != ORDER or plan["write_count"] != 5 or plan["protected_range_overlaps"] != 0:
            raise GuardError("five-target safety plan mismatch")
        if not args.execute:
            plan["physical_execution_started"] = False
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        if args.approval_token != APPROVAL_TOKEN:
            raise GuardError("exact V18 physical approval token required")
        return binding.run_execute()
    except (GuardError, RuntimeError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"V18 route-handoff guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
