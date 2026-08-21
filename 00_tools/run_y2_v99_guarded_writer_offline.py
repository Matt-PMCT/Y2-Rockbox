#!/usr/bin/env python3
"""Offline-only V99 binding for the proven single-process Gate C writer."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def find_toolchains() -> Path:
    """Resolve the shared toolchains beside either a repo or its worktree parent."""
    candidates = (
        ROOT.parent / "y2-rbox-toolchains",
        ROOT.parents[1] / "y2-rbox-toolchains",
    )
    return next((path for path in candidates if path.is_dir()), candidates[0])


TOOLCHAINS = find_toolchains()
V88_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
V88_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
V99_PACKAGE = ROOT / "build-intermediates" / "y2-v99-runtime-completion-innioasis-full.zip"
V99_PACKAGE_SHA256 = "259cfe66b178b90c405bf2408c4cec92a90bde8c6014e66e39139e27be59eb81"
V99_MANIFEST = ROOT / "config" / "y2-v99-guarded-writer-package-manifest.json"
V99_MANIFEST_SHA256 = "b4c149f71bc64755eaa5ada1a14bd3f48fcb0fb79e3781a4d974cb480b34b05a"
V99_SCATTER_SHA256 = "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_locked_writer():
    if not V88_WRITER.is_file() or sha256_file(V88_WRITER) != V88_WRITER_SHA256:
        raise RuntimeError("Proven V88 single-process writer is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_v88_gate_c_v99", V88_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(V88_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_locked_writer()
writer.LOCKED_PACKAGE = V99_PACKAGE
writer.LOCKED_PACKAGE_SHA256 = V99_PACKAGE_SHA256
writer.LOCKED_MANIFEST = V99_MANIFEST
writer.LOCKED_MANIFEST_SHA256 = V99_MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = V99_SCATTER_SHA256


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    plan.update({
        "binding": "y2-v99-runtime-completion",
        "source_writer": str(V88_WRITER),
        "source_writer_sha256": V88_WRITER_SHA256,
        "package_manifest": str(V99_MANIFEST),
        "package_manifest_sha256": V99_MANIFEST_SHA256,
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
        print(f"V99 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
