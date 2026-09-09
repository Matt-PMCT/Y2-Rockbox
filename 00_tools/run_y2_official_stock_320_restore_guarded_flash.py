#!/usr/bin/env python3
"""Execution boundary for the exact official Stock 3.2 full restore."""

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
BINDING = ROOT / "00_tools/run_y2_official_stock_320_restore_guarded_writer.py"
BINDING_SHA256 = "e29778113dc03bd2030c992496e04f52119e1938fc7d14b299991b2413c6e75e"
PINNED_PYTHON = ROOT.parents[1] / "y2-rbox-toolchains/innioasis-readback-venv/bin/python"
PINNED_PYTHON_SHA256 = "abc1d6707b5f79cf5a1c6d9a851837d771096711ae7294f3d48a53c9ab8e551f"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ensure_pinned_python() -> None:
    if not PINNED_PYTHON.is_file() or sha256_file(PINNED_PYTHON) != PINNED_PYTHON_SHA256:
        raise RuntimeError("pinned updater Python 3.10 is missing or drifted")
    if Path(sys.executable).resolve() != PINNED_PYTHON.resolve() or sys.version_info[:2] != (3, 10):
        os.execv(str(PINNED_PYTHON), [str(PINNED_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]])


def load_binding():
    if sha256_file(BINDING) != BINDING_SHA256:
        raise RuntimeError("Stock 3.2 restore binding drifted")
    spec = importlib.util.spec_from_file_location("y2_stock_320_binding", BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    try:
        ensure_pinned_python()
        binding = load_binding()
        plan = binding.offline_plan()
        if args.offline:
            plan.update({"execution_wrapper_mode": "offline-preflight-only", "physical_execution_started": False})
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        return binding.run_execute()
    except (RuntimeError, zipfile.BadZipFile) as exc:
        print(f"Stock 3.2 guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
