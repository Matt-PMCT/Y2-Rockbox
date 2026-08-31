#!/usr/bin/env python3
"""Hash-bound read-only protected-range snapshot for P16."""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys

from _y2_beta2_p16_recovery_paths import (
    SOURCE_PROTECTED_READER,
    SOURCE_PROTECTED_READER_SHA256,
    ensure_updater_python,
    require_file,
)


ensure_updater_python()


def load_reader():
    require_file(SOURCE_PROTECTED_READER, SOURCE_PROTECTED_READER_SHA256,
                 "protected-range reader")
    spec = importlib.util.spec_from_file_location("y2_p16_protected_reader", SOURCE_PROTECTED_READER)
    if spec is None or spec.loader is None:
        raise RuntimeError(SOURCE_PROTECTED_READER)
    module = importlib.util.module_from_spec(spec)
    source_dir = str(SOURCE_PROTECTED_READER.parent)
    inserted = source_dir not in sys.path
    if inserted:
        sys.path.insert(0, source_dir)
    try:
        spec.loader.exec_module(module)
    finally:
        if inserted:
            sys.path.remove(source_dir)
    return module


reader = load_reader()


def offline_plan() -> dict[str, object]:
    plan = reader.verify_offline()
    required = {
        "status": "offline-pass-explicit-read-only-device-approval-required",
        "device_operation": "read-only",
        "total_read_bytes": 31457280,
        "write_operations": 0,
        "erase_operations": 0,
        "format_operations": 0,
        "reset_operations": 0,
        "device_accessed": False,
    }
    drifted = {key: {"expected": expected, "actual": plan.get(key)}
               for key, expected in required.items() if plan.get(key) != expected}
    if drifted:
        raise RuntimeError(f"P16 protected snapshot plan drifted: {drifted}")
    names = tuple(item["name"] for item in plan["ranges"])
    if names != ("PROTECT_F", "PROTECT_S", "EXPDB"):
        raise RuntimeError(f"P16 protected snapshot ranges drifted: {names}")
    plan.update({
        "binding": "beta2-p16-v1-protected-range-read-only",
        "reader_sha256": SOURCE_PROTECTED_READER_SHA256,
        "next_authority_required": "separate explicit read-only physical approval",
    })
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True), flush=True)
        if args.execute:
            return reader.execute_diagnostic()
        return 0
    except (RuntimeError, reader.DiagnosticError) as exc:
        print(f"P16 protected snapshot failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
