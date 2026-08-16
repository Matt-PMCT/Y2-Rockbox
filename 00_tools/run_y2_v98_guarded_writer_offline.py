#!/usr/bin/env python3
"""Offline-only V98 binding for the proven single-process Gate C writer."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLCHAINS = ROOT.parent / "y2-rbox-toolchains"
V88_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
V88_WRITER_SHA256 = (
    "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
)
V98_PACKAGE = (
    ROOT / "build-intermediates"
    / "y2-v98-boot-presentation-innioasis-full.zip"
)
V98_PACKAGE_SHA256 = (
    "32500a9caa3f86fbb02b68388f8cd3a20186ef8cdd5d4a0b6ed4b50d5d1c7237"
)
V98_MANIFEST = ROOT / "config" / "y2-v98-guarded-writer-package-manifest.json"
V98_MANIFEST_SHA256 = (
    "01bc0b48c9db4a2b6b1e288214de00cff31ba19b08fc1ccea261efcee7b222a7"
)
V98_SCATTER_SHA256 = (
    "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_locked_writer():
    if not V88_WRITER.is_file() or sha256_file(V88_WRITER) != V88_WRITER_SHA256:
        raise RuntimeError("Proven V88 single-process writer is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_v88_gate_c_v98", V88_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(V88_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_locked_writer()
writer.LOCKED_PACKAGE = V98_PACKAGE
writer.LOCKED_PACKAGE_SHA256 = V98_PACKAGE_SHA256
writer.LOCKED_MANIFEST = V98_MANIFEST
writer.LOCKED_MANIFEST_SHA256 = V98_MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = V98_SCATTER_SHA256


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    plan.update({
        "binding": "y2-v98-boot-presentation",
        "source_writer": str(V88_WRITER),
        "source_writer_sha256": V88_WRITER_SHA256,
        "package_manifest": str(V98_MANIFEST),
        "package_manifest_sha256": V98_MANIFEST_SHA256,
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
        print(f"V98 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
