#!/usr/bin/env python3
"""Bind the proven reset writer to the frozen RC6 Mac Class A candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_reset_rc5_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "977f88f398e3421c9ab81a42c23c7f5cf80672eab2a3b4824a5c802aba4b9b83"
LOCKED_PACKAGE = ROOT / "build-intermediates/beta-v2.5-class-a-candidate-rc6/Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-mac-class-a-rc6-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "98ad9cb710a333e7e680f77640b635b272331af087a6077b1f62b3bd67282738"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
    raise RuntimeError("accepted V2.5 reset RC5 guarded binding drifted")
spec = importlib.util.spec_from_file_location("beta_v25_rc5_binding", BASE_BINDING)
assert spec is not None and spec.loader is not None
rc5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc5)
writer = rc5.writer


def bind_candidate() -> None:
    rc5.LOCKED_PACKAGE = LOCKED_PACKAGE
    rc5.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    rc5.LOCKED_MANIFEST = LOCKED_MANIFEST
    rc5.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    rc5.bind_candidate()
    rc5.base.base.base.v4.v3.p14.VARIANT_LABEL = "BETA V2.5 MAC CLASS A RC6 STOCK 3.2"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = rc5.base.base.base.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2.5-mac-class-a-state-preserving",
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
    return rc5.base.base.base.v4.v3.p14.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 Mac Class A offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
