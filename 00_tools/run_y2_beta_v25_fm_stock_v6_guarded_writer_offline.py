#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Beta V2.5 FM V6."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V5_BINDING = ROOT / "00_tools/run_y2_beta_v25_fm_stock_v5_guarded_writer_offline.py"
V5_BINDING_SHA256 = "d377913c6f5ae001e15a734d91678b266e04074940d18a3616e6fc451bcdaaad"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v6-TEST.zip"
LOCKED_PACKAGE_SHA256 = "c89cb6375827a8424560bada4d6940dac71f1c1c9a0d4976abb528ad8a6146aa"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-fm-stock-3.2.0-v6-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "43150db11f22c696f0c579f30412e815c6b8c44ceaab3ab89e1ec0f52e0763da"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v6/system/system.v25.raw.img"
SYSTEM_RAW_SHA256 = "39c5f4cc681aee48fdfb296758e41a83377282722f4e38f3c48eb4f3e2aff7ab"
SYSTEM_RAW_BYTES = 859832320


def sha256_file(path: Path) -> str:
    import hashlib
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(V5_BINDING) != V5_BINDING_SHA256:
    raise RuntimeError("audited V5 writer binding is missing or drifted")
spec = importlib.util.spec_from_file_location("v25_fm_v6_v5", V5_BINDING)
v5 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(v5)
writer = v5.writer


def bind_candidate() -> None:
    v5.LOCKED_PACKAGE = LOCKED_PACKAGE
    v5.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v5.LOCKED_MANIFEST = LOCKED_MANIFEST
    v5.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v5.SYSTEM_RAW = SYSTEM_RAW
    v5.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    v5.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES
    v5.bind_candidate()
    v5.v4.v3.p14.VARIANT_LABEL = "BETA V2.5 FM STOCK 3.2.0 V6"


bind_candidate()
EXPECTED_FINAL_ORDER = v5.EXPECTED_FINAL_ORDER
TABLE_PROBES = v5.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v5.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-fm-stock-3.2.0-v6-state-preserving",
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
    return v5.v4.v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 FM V6 guarded-writer offline failure: {exc}")
        raise SystemExit(1)
