#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to reset RC0."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v5_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "fb9adefc24c0971b842813f2fb8b7078f830fdf0454ddb2e9c0dd477d94d2a31"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc0-TEST-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "4f7a04116ae33a5324e399b3268809a729b25dd958a2ce16ce2bc9c9c5f6e0d1"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-reset-rc0-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "150d9f41c73b65680cc68666d002ef97157f70a24f18fbe0c96ec0a0c8fca1d3"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
    raise RuntimeError("audited Stage 1 V5 writer binding drifted")
spec = importlib.util.spec_from_file_location("reset_rc0_base_binding", BASE_BINDING)
assert spec is not None and spec.loader is not None
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
writer = base.writer


def bind_candidate() -> None:
    base.LOCKED_PACKAGE = LOCKED_PACKAGE
    base.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    base.LOCKED_MANIFEST = LOCKED_MANIFEST
    base.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    base.bind_candidate()
    base.v4.v3.p14.VARIANT_LABEL = "BETA V2 RESET + STOCK 3.2.0 RC0"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = base.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2-reset-stock-3.2.0-rc0-state-preserving",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "package_member_count": 8,
        "table_reference_files_in_package": False,
        "prewrite_table_validation": "read-only SHA-256 probes",
        "focused_final_verifier":
            "five-target-full-readback; Android compared to pinned decoded raw image",
        "physical_tested": False,
        "publication_authorized": False,
        "execution_enabled": False,
        "device_accessed": False,
        "next_authority_required": "one powered-off Y2 connection after offline pass",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return base.v4.v3.p14.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Reset RC0 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
