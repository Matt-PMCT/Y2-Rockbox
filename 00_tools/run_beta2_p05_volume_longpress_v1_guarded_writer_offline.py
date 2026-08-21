#!/usr/bin/env python3
"""Offline-only P05 V1 binding for the proven single-process Gate C writer."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLCHAINS = ROOT.parents[1] / "y2-rbox-toolchains"
V88_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
V88_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
PACKAGE = ROOT / "build-intermediates/y2-beta2-p05-volume-longpress-v1-innioasis-full.zip"
PACKAGE_SHA256 = "9045eb709530d3f73bedfd2f29f5b90ee6a090e5db807ec79464da64a9aeab49"
MANIFEST = ROOT / "config/y2-beta2-p05-volume-longpress-v1-guarded-writer-package-manifest.json"
MANIFEST_SHA256 = "4f335c1a0933419ef69dbd5fff81fdcd6be31e3558a506506ef5db47c5e3b34b"
SCATTER_SHA256 = "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_locked_writer():
    if not V88_WRITER.is_file() or sha256_file(V88_WRITER) != V88_WRITER_SHA256:
        raise RuntimeError("Proven V88 single-process writer is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_v88_gate_c_p05_v1", V88_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(V88_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_locked_writer()
writer.LOCKED_PACKAGE = PACKAGE
writer.LOCKED_PACKAGE_SHA256 = PACKAGE_SHA256
writer.LOCKED_MANIFEST = MANIFEST
writer.LOCKED_MANIFEST_SHA256 = MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = SCATTER_SHA256


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    plan.update({
        "binding": "y2-beta2-p05-volume-longpress-v1",
        "source_writer": str(V88_WRITER),
        "source_writer_sha256": V88_WRITER_SHA256,
        "package_manifest": str(MANIFEST),
        "package_manifest_sha256": MANIFEST_SHA256,
        "signed_app_verified": True,
        "execution_enabled": False,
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
        print(f"P05 V1 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
