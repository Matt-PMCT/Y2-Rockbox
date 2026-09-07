#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Beta V2.5 FM V4."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V3_BINDING = ROOT / "00_tools/run_y2_beta_v25_fm_stock_v3_guarded_writer_offline.py"
V3_BINDING_SHA256 = "c0cb45acab35779a3ac1648ab30c1e9df24cf4e9c2c2e0cefc0aaaf490a90794"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v4-TEST.zip"
LOCKED_PACKAGE_SHA256 = "351dbd96e57fa5e864f8ec614697af9e12ce764f5e80ffacb9fa677fe3019c55"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-fm-stock-3.2.0-v4-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "2a7be835729e06ccd0927ddf9651506151295dcd80b7f87ae34ac7b7440004bb"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v4/system/system.v25.raw.img"
SYSTEM_RAW_SHA256 = "6aa415ef1c1a7ba130ec6e7b1dd8c4c4d4fbd9a3453b405dfb2d8a385161b27c"
SYSTEM_RAW_BYTES = 859832320


def sha256_file(path: Path) -> str:
    import hashlib
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(V3_BINDING) != V3_BINDING_SHA256:
    raise RuntimeError("audited V3 writer binding is missing or drifted")
spec = importlib.util.spec_from_file_location("v25_fm_v4_v3", V3_BINDING)
v3 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(v3)
writer = v3.writer


def bind_candidate() -> None:
    v3.LOCKED_PACKAGE = LOCKED_PACKAGE
    v3.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v3.LOCKED_MANIFEST = LOCKED_MANIFEST
    v3.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v3.SYSTEM_RAW = SYSTEM_RAW
    v3.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    v3.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES
    v3.bind_candidate()
    v3.p14.VARIANT_LABEL = "BETA V2.5 FM STOCK 3.2.0 V4"


bind_candidate()
EXPECTED_FINAL_ORDER = v3.EXPECTED_FINAL_ORDER
TABLE_PROBES = v3.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-fm-stock-3.2.0-v4-state-preserving",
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
    return v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 FM V4 guarded-writer offline failure: {exc}")
        raise SystemExit(1)
