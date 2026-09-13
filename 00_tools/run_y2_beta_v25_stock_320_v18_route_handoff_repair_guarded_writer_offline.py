#!/usr/bin/env python3
"""Bind the proven five-target writer to the exact V18 test package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_v17_bounded_overlay_guard_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "86e3f67165428edc5c82d285f8412af82adcba9afe004deea07596a95fff9b94"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v18-route-handoff-repair-TEST-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "8ff86514b8ea12c76c6cc5d42ef7ce51e83c0e859a375905c5780d9304591af1"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-v18-route-handoff-repair-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "bddc0aedd5d8fa28e526e0953014b9505689830ddb222f56b2808c077c3cfbdb"
PINNED_PYTHON = ROOT.parents[1] / "y2-rbox-toolchains/innioasis-readback-venv/bin/python"
PINNED_PYTHON_SHA256 = "abc1d6707b5f79cf5a1c6d9a851837d771096711ae7294f3d48a53c9ab8e551f"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def ensure_pinned_python() -> None:
    if not PINNED_PYTHON.is_file() or sha256_file(PINNED_PYTHON) != PINNED_PYTHON_SHA256:
        raise RuntimeError("pinned updater Python is missing or drifted")
    if Path(sys.executable).resolve() != PINNED_PYTHON.resolve() or sys.version_info[:2] != (3, 10):
        os.execv(str(PINNED_PYTHON), [str(PINNED_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]])


ensure_pinned_python()
if sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
    raise RuntimeError("V17 five-target writer binding drifted")
SPEC = importlib.util.spec_from_file_location("v18_route_handoff_base_binding", BASE_BINDING)
assert SPEC is not None and SPEC.loader is not None
base = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(base)
writer = base.writer


def bind_candidate() -> None:
    base.LOCKED_PACKAGE = LOCKED_PACKAGE
    base.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    base.LOCKED_MANIFEST = LOCKED_MANIFEST
    base.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    base.bind_candidate()


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = base.offline_plan()
    plan.update({"binding": "beta-v2.5-v18-route-handoff-repair-state-preserving",
                 "focused_final_verifier": "five-target-full-readback; Android compared to pinned V18 raw image (byte-identical to V17)",
                 "package": str(LOCKED_PACKAGE), "package_sha256": LOCKED_PACKAGE_SHA256,
                 "package_manifest": str(LOCKED_MANIFEST), "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
                 "physical_tested": False, "publication_authorized": False, "execution_enabled": False,
                 "device_accessed": False,
                 "next_authority_required": "one powered-off Y2 connection after explicit approval"})
    return plan


def run_execute() -> int:
    bind_candidate()
    return base.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"V18 route-handoff guarded-writer offline failure: {exc}")
        raise SystemExit(1)
