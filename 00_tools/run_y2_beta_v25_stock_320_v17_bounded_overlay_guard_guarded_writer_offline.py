#!/usr/bin/env python3
"""Bind the proven five-target writer to the exact V17 test package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_v15_overlay_quiesce_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "ee6387cd789b5ccdefcecfec0e2cf4207b6ede4a339db679dfecfc87bb063017"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v17-bounded-overlay-guard-TEST-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "b09addf481b2f4adc1f576b31e6fae627d33b9f05b7efa4ee3498b8c1c642531"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-v17-bounded-overlay-guard-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "43c5993ff805846b10f429b769c32b106aaf25f66ff783d3215ac01892a5dfaa"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-stock-3.2.0-v17-bounded-overlay-guard/system/system.v17.raw.img"
SYSTEM_RAW_SHA256 = "2a8e20c16c6ca2be37c82a0b6fac96497bac8dda272a1b2a52358a87d18ddbf7"
SYSTEM_RAW_BYTES = 859832320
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
    raise RuntimeError("V15 five-target writer binding drifted")
SPEC = importlib.util.spec_from_file_location("v17_overlay_base_binding", BASE_BINDING)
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
    # The inherited writer is deliberately reused, but its sparse-aware final
    # verifier must follow V17's decoded Android image rather than V15's.
    p14 = base.base.base.v4.v3.p14
    if not SYSTEM_RAW.is_file() or sha256_file(SYSTEM_RAW) != SYSTEM_RAW_SHA256:
        raise RuntimeError("V17 decoded Android image is missing or drifted")
    if SYSTEM_RAW.stat().st_size != SYSTEM_RAW_BYTES:
        raise RuntimeError("V17 decoded Android image size drifted")
    p14.SYSTEM_RAW = SYSTEM_RAW
    p14.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    p14.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES
    p14.VARIANT_LABEL = "BETA V2.5 V17 BOUNDED OVERLAY GUARD"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = base.base.base.v4.v3.p14.offline_plan()
    plan.update({"binding": "beta-v2.5-v17-bounded-overlay-guard-state-preserving",
                 "package": str(LOCKED_PACKAGE), "package_sha256": LOCKED_PACKAGE_SHA256,
                 "package_manifest": str(LOCKED_MANIFEST), "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
                 "physical_tested": False, "publication_authorized": False, "execution_enabled": False,
                 "device_accessed": False,
                 "next_authority_required": "one powered-off Y2 connection after explicit approval"})
    return plan


def run_execute() -> int:
    bind_candidate()
    return base.base.base.v4.v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"V17 bounded-overlay guarded-writer offline failure: {exc}")
        raise SystemExit(1)
