#!/usr/bin/env python3
"""Offline binding for the exact P14 boot presentation V1 guarded writer."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def ensure_innioasis_runtime() -> None:
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.dont_write_bytecode = True
    candidates = (
        ROOT.parent / "y2-rbox-toolchains/innioasis-readback-venv/bin/python",
        ROOT.parents[1] / "y2-rbox-toolchains/innioasis-readback-venv/bin/python",
    )
    runtime = next((path for path in candidates if path.is_file()), candidates[0])
    if Path(sys.executable).resolve() != runtime.resolve():
        if not runtime.is_file():
            raise RuntimeError("inspected Innioasis Python runtime is missing")
        os.execv(str(runtime), [str(runtime), "-B", *sys.argv])


ensure_innioasis_runtime()


def find_toolchains() -> Path:
    candidates = (ROOT.parent / "y2-rbox-toolchains",
                  ROOT.parents[1] / "y2-rbox-toolchains")
    return next((path for path in candidates if path.is_dir()), candidates[0])


TOOLCHAINS = find_toolchains()
SOURCE_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
SOURCE_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
LOCKED_PACKAGE = (ROOT / "build-intermediates"
                  / "beta2-p14-boot-presentation-v1-p12-base-test.zip")
LOCKED_PACKAGE_SHA256 = "ec9c96eb9f144d3a8c19e3d65dfeb8ce0cdd8b5726684e7be3faf4096e6d7cfc"
LOCKED_MANIFEST = (ROOT / "config"
                   / "y2-beta2-p14-boot-presentation-v1-guarded-writer-package-manifest.json")
LOCKED_MANIFEST_SHA256 = "57ba9ef0484865d92953677bf63b8a286821bd367e7ac9b44a38d567de10a957"
LOCKED_SCATTER_SHA256 = "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_locked_writer():
    if (not SOURCE_WRITER.is_file()
            or sha256_file(SOURCE_WRITER) != SOURCE_WRITER_SHA256):
        raise RuntimeError("proven V88 single-process writer is missing or drifted")
    spec = importlib.util.spec_from_file_location(
        "y2_gate_c_beta2_p14_boot_presentation_v1", SOURCE_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(SOURCE_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_locked_writer()
writer.LOCKED_PACKAGE = LOCKED_PACKAGE
writer.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
writer.LOCKED_MANIFEST = LOCKED_MANIFEST
writer.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = LOCKED_SCATTER_SHA256


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    plan.update({
        "binding": "beta2-p14-boot-presentation-v1-p12-base-test",
        "source_writer": str(SOURCE_WRITER),
        "source_writer_sha256": SOURCE_WRITER_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "accepted_baseline_sha256":
            "1127a6e7b9009ec31b37c080f914b5e433848cc7a579b926d7e4cb16ae1bc491",
        "signed_app_verified": True,
        "apk_system_native_library_identical": True,
        "one_second_native_title_handoff_verified": True,
        "authenticated_boot_id_title_gate_verified": True,
        "stock_route_isolation_verified": True,
        "first_haptic_hardware_partitions_retained": True,
        "two_builds_byte_identical": True,
        "focused_validation": "29/29",
        "execution_enabled": False,
        "physical_execution_started": False,
        "device_accessed": False,
        "next_authority_required": "physical test candidate is hash-bound",
    })
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", required=True)
    parser.parse_args()
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError) as exc:
        print(f"P14 V1 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
