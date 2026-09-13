#!/usr/bin/env python3
"""Execution boundary for the exact V13 post-boot-dispatch test package."""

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
BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_v13_post_boot_dispatch_guarded_writer_offline.py"
BINDING_SHA256 = "1f7efae63dede898c6b56e4debae8cd533819c01129cfbe3526792c9968e7f65"
PACKAGE_SHA256 = "118b349459176addd9430ab058b68a57be6857c7f280689cc48ac8e398d64f17"
MANIFEST_SHA256 = "66dd5f6bea0503d6de82f4d5d6fbbb7b34df7dd75db187506b3d9d35b530a946"
SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
APPROVAL_TOKEN = "Y2-V25-V13-POST-BOOT-DISPATCH-118B3494"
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
        raise GuardError("V13 post-boot-dispatch writer binding is missing or drifted")
    spec = importlib.util.spec_from_file_location("v13_post_boot_dispatch_binding", BINDING)
    if spec is None or spec.loader is None:
        raise GuardError(str(BINDING))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validated_plan(binding) -> dict[str, object]:
    plan = binding.offline_plan()
    required = {
        "binding": "beta-v2.5-v13-post-boot-dispatch-state-preserving",
        "package_sha256": PACKAGE_SHA256,
        "package_manifest_sha256": MANIFEST_SHA256,
        "write_count": 5,
        "whole_user_erase": False,
        "format_user_before_flash": False,
        "format_skippable_partitions": False,
        "auxiliary_resets": 0,
        "protected_range_overlaps": 0,
        "preloader_target": "not-written",
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
        "android_full_readback_bytes": 859832320,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "state_preserving_update": True,
        "execution_enabled": False,
        "device_accessed": False,
        "physical_tested": False,
        "publication_authorized": False,
    }
    drifted = {key: {"expected": expected, "actual": plan.get(key)}
               for key, expected in required.items() if plan.get(key) != expected}
    if drifted:
        raise GuardError(f"guarded plan drifted: {drifted}")
    if plan.get("write_order") != ORDER or plan.get("postwrite_full_readbacks") != ORDER:
        raise GuardError("write/readback order drifted")
    if plan.get("prewrite_table_probes") != ["MBR", "EBR1", "EBR2"]:
        raise GuardError("write-protected partition-table probes drifted")
    preserved = set(plan.get("preserved_partitions", []))
    if not {"PRELOADER", "MBR", "EBR1", "SEC_RO", "EBR2", "CACHE", "USRDATA"}.issubset(preserved):
        raise GuardError("preserved partition boundary drifted")
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--approval-token")
    args = parser.parse_args()
    try:
        ensure_pinned_python()
        binding = load_binding()
        plan = validated_plan(binding)
        if args.offline:
            if args.approval_token is not None:
                raise GuardError("approval token is not accepted in offline mode")
            plan["physical_execution_started"] = False
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        if args.approval_token != APPROVAL_TOKEN:
            raise GuardError("exact V13 physical approval token required")
        return binding.run_execute()
    except (GuardError, RuntimeError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"V13 post-boot-dispatch guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
