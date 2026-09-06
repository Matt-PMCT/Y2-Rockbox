#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Beta V2.5 FM V1."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
P14_BINDING = ROOT / "00_tools/run_y2_beta2_p14_boot_presentation_v5_guarded_writer_offline.py"
P14_BINDING_SHA256 = "ade8bf32e70d8886ad012b44bef85aeb133a430339f6ae6d33946e25552c5a78"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v1-TEST.zip"
LOCKED_PACKAGE_SHA256 = "96a00e71de75048f3781e1ca3561d93ee63f70f1c268cad9a9dabcdccaa2b4b4"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-fm-stock-3.2.0-v1-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "3f589a8122ee15ea3db588477dfae96b77063193e6e2adad6409d7aef665308e"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v1/system/system.v25.raw.img"
SYSTEM_RAW_SHA256 = "1f8497eea092d968a23622399c95135e9dc6adc74e3a71c1a984759956ac30a9"
SYSTEM_RAW_BYTES = 859832320


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_p14_binding():
    if not P14_BINDING.is_file() or sha256_file(P14_BINDING) != P14_BINDING_SHA256:
        raise RuntimeError("audited P14 writer binding is missing or drifted")
    os.environ["Y2_P14_WRITER_VARIANT"] = "v8"
    spec = importlib.util.spec_from_file_location("v25_p14_binding", P14_BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(P14_BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


p14 = load_p14_binding()
writer = p14.writer


def bind_candidate() -> None:
    p14.VARIANT_LABEL = "BETA V2.5 FM STOCK 3.2.0 V1"
    p14.LOCKED_PACKAGE = LOCKED_PACKAGE
    p14.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    p14.LOCKED_MANIFEST = LOCKED_MANIFEST
    p14.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    p14.SYSTEM_RAW = SYSTEM_RAW
    p14.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    p14.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES


bind_candidate()
EXPECTED_FINAL_ORDER = p14.EXPECTED_FINAL_ORDER
TABLE_PROBES = p14.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-fm-stock-3.2.0-v1-state-preserving",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "focused_final_verifier":
            "five-target-full-readback; sparse-aware Android comparison to pinned V2.5 raw",
        "android_full_readback_bytes": SYSTEM_RAW_BYTES,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "physical_tested": False,
        "publication_authorized": False,
        "next_authority_required": "one explicit powered-off Y2 connection",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return p14.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
