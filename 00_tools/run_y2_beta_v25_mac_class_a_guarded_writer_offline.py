#!/usr/bin/env python3
"""Bind the proven V2.5 five-target writer to the frozen Mac Class A asset."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v5_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "fb9adefc24c0971b842813f2fb8b7078f830fdf0454ddb2e9c0dd477d94d2a31"
LOCKED_PACKAGE = ROOT / "build-intermediates/beta-v2.5-class-a-candidate/Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "7d2877c6e23ba4afd3a43156ba876c2d8f23811b5656596ef17cf27f79938cfe"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-mac-class-a-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "99c259b23e34b006cbfa2b8d2ebce53bde2c76d64cfc2ce724a3a6d0785848f0"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
    raise RuntimeError("accepted V2.5 V5 guarded binding drifted")
spec = importlib.util.spec_from_file_location("beta_v25_v5_binding", BASE_BINDING)
assert spec is not None and spec.loader is not None
v5 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v5)
writer = v5.writer


def bind_candidate() -> None:
    v5.LOCKED_PACKAGE = LOCKED_PACKAGE
    v5.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v5.LOCKED_MANIFEST = LOCKED_MANIFEST
    v5.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v5.bind_candidate()
    v5.v4.v3.p14.VARIANT_LABEL = "BETA V2.5 MAC CLASS A STOCK 3.2"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v5.v4.v3.p14.offline_plan()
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
    return v5.v4.v3.p14.run_execute()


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
