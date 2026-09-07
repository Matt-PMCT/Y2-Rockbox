#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Beta V2.5 FM V8."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V7_BINDING = ROOT / "00_tools/run_y2_beta_v25_fm_stock_v7_guarded_writer_offline.py"
V7_BINDING_SHA256 = "928d94524ff5312ea1e0b6aba732a52554597e170124c46bf9f5cfcb19198e15"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v8-TEST.zip"
LOCKED_PACKAGE_SHA256 = "1c1bc384691d2bc8b4f910446738b7ad6d2a48ef1e77e06629c280c74cf342a2"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-fm-stock-3.2.0-v8-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "996a1f09469c2a9e933b18a3dbfcb88e5472a06cb40e5c69d5040badb79d1b7e"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v8/system/system.v25.raw.img"
SYSTEM_RAW_SHA256 = "aa75d7783c7c9ebc982dc133f75c8a99b03658586c48ace3477d070474e65dff"
SYSTEM_RAW_BYTES = 859832320


def sha256_file(path: Path) -> str:
    import hashlib
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(V7_BINDING) != V7_BINDING_SHA256:
    raise RuntimeError("audited V7 writer binding is missing or drifted")
spec = importlib.util.spec_from_file_location("v25_fm_v8_v7", V7_BINDING)
v7 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(v7)
writer = v7.writer


def bind_candidate() -> None:
    v7.LOCKED_PACKAGE = LOCKED_PACKAGE
    v7.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v7.LOCKED_MANIFEST = LOCKED_MANIFEST
    v7.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v7.SYSTEM_RAW = SYSTEM_RAW
    v7.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    v7.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES
    v7.bind_candidate()
    v7.v6.v5.v4.v3.p14.VARIANT_LABEL = "BETA V2.5 FM STOCK 3.2.0 V8"


bind_candidate()
EXPECTED_FINAL_ORDER = v7.EXPECTED_FINAL_ORDER
TABLE_PROBES = v7.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v7.v6.v5.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-fm-stock-3.2.0-v8-state-preserving",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "android_full_readback_bytes": SYSTEM_RAW_BYTES,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "physical_tested": False,
        "publication_authorized": False,
        "next_authority_required": "one explicit powered-off Y2 connection",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return v7.v6.v5.v4.v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 FM V8 guarded-writer offline failure: {exc}")
        raise SystemExit(1)
