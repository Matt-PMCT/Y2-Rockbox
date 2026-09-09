#!/usr/bin/env python3
"""Bind the proven twelve-target Y2 writer to official Stock 3.2."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
SOURCE_WRITER = WORKSPACE / "y2-rbox-toolchains/run_y2_v88_gate_c_flash.py"
SOURCE_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
LOCKED_PACKAGE = ROOT / "build-intermediates/y2-official-stock-v3.2.0-20260813-full-TEST.zip"
LOCKED_PACKAGE_SHA256 = "98773bfcce878bb890d1e3be43508098cda10d6fa566216fb76aa72dab958f72"
LOCKED_MANIFEST = ROOT / "config/y2-official-stock-v3.2.0-20260813-full-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "7b965303dbe2ef4ba520706d715c6780406245eabc9b1f1e450df8534b878324"
LOCKED_SCATTER_SHA256 = "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_writer():
    if not SOURCE_WRITER.is_file() or sha256_file(SOURCE_WRITER) != SOURCE_WRITER_SHA256:
        raise RuntimeError("proven twelve-target Y2 writer is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_stock_320_writer", SOURCE_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(SOURCE_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_writer()
writer.LOCKED_PACKAGE = LOCKED_PACKAGE
writer.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
writer.LOCKED_MANIFEST = LOCKED_MANIFEST
writer.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = LOCKED_SCATTER_SHA256


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    required = {
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "scatter_sha256": LOCKED_SCATTER_SHA256,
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
    drifted = {
        key: {"expected": expected, "actual": plan.get(key)}
        for key, expected in required.items()
        if plan.get(key) != expected
    }
    if drifted:
        raise RuntimeError(f"Stock 3.2 restore plan drifted: {drifted}")
    if tuple(plan["write_order"]) != writer.EXPECTED_FINAL_ORDER:
        raise RuntimeError("Stock 3.2 restore order drifted")
    plan.update({
        "binding": "official-stock-3.2.0-pristine-full-restore",
        "source_writer_sha256": SOURCE_WRITER_SHA256,
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "execution_enabled": False,
        "device_accessed": False,
        "publication_authorized": False,
        "next_authority_required": "one powered-off Y2 connection after live wait",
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
        print(f"Stock 3.2 restore offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
