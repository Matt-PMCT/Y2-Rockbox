#!/usr/bin/env python3
"""Fail-closed P16 binding for the official Stock rollback writer."""

from __future__ import annotations

import importlib.util
import json
import zipfile

from _y2_beta2_p16_recovery_paths import (
    SOURCE_STOCK_WRITER,
    SOURCE_STOCK_WRITER_SHA256,
    STOCK_MANIFEST,
    STOCK_MANIFEST_SHA256,
    STOCK_PACKAGE,
    STOCK_PACKAGE_SHA256,
    STOCK_SCATTER_SHA256,
    ensure_updater_python,
    require_file,
)


ensure_updater_python()


def load_writer():
    require_file(SOURCE_STOCK_WRITER, SOURCE_STOCK_WRITER_SHA256,
                 "proven single-process Stock writer")
    spec = importlib.util.spec_from_file_location("y2_p16_stock_writer", SOURCE_STOCK_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(SOURCE_STOCK_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_writer()
writer.LOCKED_PACKAGE = STOCK_PACKAGE
writer.LOCKED_PACKAGE_SHA256 = STOCK_PACKAGE_SHA256
writer.LOCKED_MANIFEST = STOCK_MANIFEST
writer.LOCKED_MANIFEST_SHA256 = STOCK_MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = STOCK_SCATTER_SHA256


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    required = {
        "package_sha256": STOCK_PACKAGE_SHA256,
        "scatter_sha256": STOCK_SCATTER_SHA256,
        "write_count": 12,
        "auxiliary_resets": 0,
        "whole_user_erase": False,
        "format_user_before_flash": False,
        "format_skippable_partitions": False,
        "protected_range_overlaps": 0,
        "preloader_target": "EMMC_BOOT_1-last",
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
        "device_accessed": False,
    }
    drifted = {key: {"expected": expected, "actual": plan.get(key)}
               for key, expected in required.items() if plan.get(key) != expected}
    if drifted:
        raise RuntimeError(f"P16 Stock rollback plan drifted: {drifted}")
    if tuple(plan["write_order"]) != writer.EXPECTED_FINAL_ORDER:
        raise RuntimeError("P16 Stock rollback order drifted")
    plan.update({
        "binding": "beta2-p16-v1-official-stock-rollback",
        "source_writer_sha256": SOURCE_STOCK_WRITER_SHA256,
        "package_manifest_sha256": STOCK_MANIFEST_SHA256,
        "signed_app_verified": True,
        "execution_enabled": False,
        "device_accessed": False,
        "next_authority_required": "separate explicit destructive physical approval",
    })
    return plan


def run_execute() -> int:
    offline_plan()
    return writer.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile) as exc:
        print(f"P16 Stock rollback offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
