#!/usr/bin/env python3
"""Bind the proven five-target writer to the exact V15 overlay-quiesce build."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_v14_title_settle_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "a17f166e90b22e959ebcf0eba61f721960c750c9b803cc5d1d5439c785917478"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v15-overlay-quiesce-TEST-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "80c72963892a4cb747b648554ccd3cd4fc3bc7ff93bae7cb32a6b554c605cdfc"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-v15-overlay-quiesce-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "ed4d0a76358c6476e764217b93520ab45a63389d22097e16f46db246a8f73d7e"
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
        os.execv(str(PINNED_PYTHON), [
            str(PINNED_PYTHON), "-B", str(Path(__file__).resolve()), *sys.argv[1:]
        ])


ensure_pinned_python()
if sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
    raise RuntimeError("V14 five-target writer binding drifted")
SPEC = importlib.util.spec_from_file_location("v15_overlay_base_binding", BASE_BINDING)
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
    base.base.v4.v3.p14.VARIANT_LABEL = "BETA V2.5 V15 OVERLAY QUIESCE"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = base.base.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-v15-overlay-quiesce-state-preserving",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "diagnostic_internal_files": [
            "/data/local/tmp/Y2_V81_DEBUG/v25-v12-route-<boot-id>.txt",
            "/data/local/tmp/Y2_V81_DEBUG/v25-v12-presentation-<boot-id>.txt",
        ],
        "physical_tested": False,
        "publication_authorized": False,
        "execution_enabled": False,
        "device_accessed": False,
        "next_authority_required": "one powered-off Y2 connection after explicit approval",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return base.base.v4.v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"V15 overlay-quiesce guarded-writer offline failure: {exc}")
        raise SystemExit(1)
