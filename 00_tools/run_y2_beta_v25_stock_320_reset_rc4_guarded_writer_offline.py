#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to reset RC4."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_BINDING = ROOT / "00_tools/run_y2_beta_v25_stock_320_reset_rc1_guarded_writer_offline.py"
BASE_BINDING_SHA256 = "89e4954931acec80afa78b5d11d59f11cbcfb00023411a2268a5c7517a4ac8c0"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc4-TEST-ONLY.zip"
LOCKED_PACKAGE_SHA256 = "3c154a219b4e44da909ef29446b8aa64e91a12282a29d47dc21c6e65ac9c66a8"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-reset-rc4-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "b0843d4cec9a6c42ead9dbabf83a231ea32d588a0e8232acf295b50c37ff72a6"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
    raise RuntimeError("audited reset RC1 writer binding drifted")
spec = importlib.util.spec_from_file_location("reset_rc4_base_binding", BASE_BINDING)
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
    base.base.base.v4.v3.p14.VARIANT_LABEL = "BETA V2 RESET + STOCK 3.2.0 RC4"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = base.base.base.v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2-reset-stock-3.2.0-rc4-parallel-pre-reveal-cleanup",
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
    return base.base.base.v4.v3.p14.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Reset RC4 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
