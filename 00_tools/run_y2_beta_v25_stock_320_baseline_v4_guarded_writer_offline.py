#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Stock 3.2 Stage 1 V4."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V3_BINDING_PATH = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v3_guarded_writer_offline.py"
V3_BINDING_SHA256 = "e43bc25261368ae6795b7f3e4a31755003c5bb0b9d1d6057e6c037ca6142d55f"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v4-TEST.zip"
LOCKED_PACKAGE_SHA256 = "5a2b40a90df7b9888d2abfdd4854ea8c561b174d7471e2f46a65fbad7ab4ff10"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-baseline-v4-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "25121e553b8f6a6b3b761bf9b501216c9b309d4f5260a083d0220b1cda310416"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_v3_binding():
    if sha256_file(V3_BINDING_PATH) != V3_BINDING_SHA256:
        raise RuntimeError("audited Stage 1 V3 writer binding drifted")
    spec = importlib.util.spec_from_file_location("stage1_v4_v3_binding", V3_BINDING_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(V3_BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v3 = load_v3_binding()
writer = v3.writer


def bind_candidate() -> None:
    v3.LOCKED_PACKAGE = LOCKED_PACKAGE
    v3.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v3.LOCKED_MANIFEST = LOCKED_MANIFEST
    v3.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v3.bind_candidate()
    v3.p14.VARIANT_LABEL = "BETA V2 + STOCK 3.2.0 STAGE 1 V4 BROKER ENVIRONMENT REPAIR"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2-stock-3.2.0-stage1-v4-broker-environment-repair",
        "package": str(LOCKED_PACKAGE), "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "focused_final_verifier": "five-target-full-readback; sparse-aware Android comparison to pinned raw",
        "sd_boot_log_expected": "y2_p14_v8_presentation_latest.txt",
        "physical_tested": False, "publication_authorized": False,
        "next_authority_required": "one explicit powered-off Y2 connection",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return v3.p14.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Stage 1 V4 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
