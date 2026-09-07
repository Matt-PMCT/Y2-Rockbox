#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Beta V2.5 FM V5."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V4_BINDING = ROOT / "00_tools/run_y2_beta_v25_fm_stock_v4_guarded_writer_offline.py"
V4_BINDING_SHA256 = "78cac902f0fbefdaadc6eaa62fff7f0899aea8b93a74e6c434f350598dffef6f"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v5-TEST.zip"
LOCKED_PACKAGE_SHA256 = "df0bd59ec8c53d0bf735fb835d10f34184d0d074b7d748dbeac367fbb39cc982"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-fm-stock-3.2.0-v5-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "1f653febd0cdab5fe8e2916bef63fb42164ee0a480496ccfeb867c7de9b90e09"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v5/system/system.v25.raw.img"
SYSTEM_RAW_SHA256 = "f85f6d79517299ba5db47412f1c1a59766771abd600088b2533ecfbcd46fa9a5"
SYSTEM_RAW_BYTES = 859832320


def sha256_file(path: Path) -> str:
    import hashlib
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(V4_BINDING) != V4_BINDING_SHA256:
    raise RuntimeError("audited V4 writer binding is missing or drifted")
spec = importlib.util.spec_from_file_location("v25_fm_v5_v4", V4_BINDING)
v4 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(v4)
writer = v4.writer


def bind_candidate() -> None:
    v4.LOCKED_PACKAGE = LOCKED_PACKAGE
    v4.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v4.LOCKED_MANIFEST = LOCKED_MANIFEST
    v4.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v4.SYSTEM_RAW = SYSTEM_RAW
    v4.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    v4.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES
    v4.bind_candidate()
    v4.v3.p14.VARIANT_LABEL = "BETA V2.5 FM STOCK 3.2.0 V5"


bind_candidate()
EXPECTED_FINAL_ORDER = v4.EXPECTED_FINAL_ORDER
TABLE_PROBES = v4.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-fm-stock-3.2.0-v5-state-preserving",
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
    return v4.v3.p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 FM V5 guarded-writer offline failure: {exc}")
        raise SystemExit(1)
