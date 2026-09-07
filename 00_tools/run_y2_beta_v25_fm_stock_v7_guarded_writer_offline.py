#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Beta V2.5 FM V7."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V6_BINDING = ROOT / "00_tools/run_y2_beta_v25_fm_stock_v6_guarded_writer_offline.py"
V6_BINDING_SHA256 = "cdad8ed4f6ce694260f9bc6c530b545e55066eefa485907e5be33c82d4ba0f2d"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v7-TEST.zip"
LOCKED_PACKAGE_SHA256 = "6ffbf2ef286b2446b6218aa9d613054cf3e4cf3cff04b0221878e92e4f7fca4f"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-fm-stock-3.2.0-v7-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "948d6219908e8ce97ee8123f80f44f9803be6faf24e67da399051fb08e7587d1"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v7/system/system.v25.raw.img"
SYSTEM_RAW_SHA256 = "5cd8a58c8a1e5684bdfb0fac8e559481ca72af0fb263db81a9e69f537138c9b6"
SYSTEM_RAW_BYTES = 859832320


def sha256_file(path: Path) -> str:
    import hashlib
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(V6_BINDING) != V6_BINDING_SHA256:
    raise RuntimeError("audited V6 writer binding is missing or drifted")
spec = importlib.util.spec_from_file_location("v25_fm_v7_v6", V6_BINDING)
v6 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(v6)
writer = v6.writer


def bind_candidate() -> None:
    v6.LOCKED_PACKAGE = LOCKED_PACKAGE
    v6.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v6.LOCKED_MANIFEST = LOCKED_MANIFEST
    v6.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v6.SYSTEM_RAW = SYSTEM_RAW
    v6.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    v6.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES
    v6.bind_candidate()
    v6.v5.v4.v3.p14.VARIANT_LABEL = "BETA V2.5 FM STOCK 3.2.0 V7"


bind_candidate()
EXPECTED_FINAL_ORDER = v6.EXPECTED_FINAL_ORDER
TABLE_PROBES = v6.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v6.v5.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-fm-stock-3.2.0-v7-state-preserving",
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
    return v6.v5.v4.v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 FM V7 guarded-writer offline failure: {exc}")
        raise SystemExit(1)
