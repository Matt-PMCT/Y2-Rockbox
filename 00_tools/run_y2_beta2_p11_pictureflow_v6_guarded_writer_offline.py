#!/usr/bin/env python3
"""Offline binding for the exact P11 PictureFlow V6 guarded writer."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def find_toolchains() -> Path:
    candidates = (ROOT.parent / "y2-rbox-toolchains",
                  ROOT.parents[1] / "y2-rbox-toolchains")
    return next((path for path in candidates if path.is_dir()), candidates[0])


TOOLCHAINS = find_toolchains()
SOURCE_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
SOURCE_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
LOCKED_PACKAGE = (ROOT / "build-intermediates"
                  / "beta2-p11-pictureflow-v6-integrity-test.zip")
LOCKED_PACKAGE_SHA256 = "c27250cb88a9ca170c9ef1bbb3df40e53fd92846274c950c28eac31e53ca859f"
LOCKED_MANIFEST = (ROOT / "config"
                   / "y2-beta2-p11-pictureflow-v6-guarded-writer-package-manifest.json")
LOCKED_MANIFEST_SHA256 = "cf512c8de63cff33a8a2c52ca46210dca016d35552ab401470b4f987b0e4d258"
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
        "y2_gate_c_beta2_p11_pictureflow_v6", SOURCE_WRITER)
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
        "binding": "beta2-p11-pictureflow-v6-integrity-test",
        "source_writer": str(SOURCE_WRITER),
        "source_writer_sha256": SOURCE_WRITER_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "accepted_baseline_sha256":
            "0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c",
        "signed_app_verified": True,
        "execution_enabled": False,
        "physical_execution_started": False,
        "device_accessed": False,
        "next_authority_required": "separate explicit physical approval",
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
        print(f"P11 PictureFlow V6 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
