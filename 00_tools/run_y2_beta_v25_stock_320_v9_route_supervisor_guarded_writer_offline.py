#!/usr/bin/env python3
"""Bind the proven five-target writer to the exact V9 route-supervisor build."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v5_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "fb9adefc24c0971b842813f2fb8b7078f830fdf0454ddb2e9c0dd477d94d2a31"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v9-route-supervisor-TEST-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "ab76b7a4c4715f768b4ba0669d05d0393a6e9ded419c5a2f250cc15cf1214222"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-v9-route-supervisor-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "82edeafc80652f9aa6c4035ccec02cd38c64f1d16968f3fc67862dc9e038efaa"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
    raise RuntimeError("accepted V2.5 five-target writer binding drifted")
SPEC = importlib.util.spec_from_file_location("v9_route_base_binding", BASE_BINDING)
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
    base.v4.v3.p14.VARIANT_LABEL = "BETA V2.5 V9 ROUTE SUPERVISOR"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = base.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-v9-route-supervisor-state-preserving",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "diagnostic_internal_files": [
            "/storage/sdcard0/y2_v25_v9_route_latest.txt",
            "/storage/sdcard0/y2_v25_v9_presentation_latest.txt",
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
    return base.v4.v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"V9 route-supervisor guarded-writer offline failure: {exc}")
        raise SystemExit(1)
