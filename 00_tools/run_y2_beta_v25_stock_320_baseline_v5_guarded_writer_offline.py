#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Stock 3.2 Stage 1 V5."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V4_BINDING_PATH = ROOT / "00_tools/run_y2_beta_v25_stock_320_baseline_v4_guarded_writer_offline.py"
V4_BINDING_SHA256 = "ff1b679277aafa95f8d56d4c917bf2ccea850dc15050e34dcdf161e19fb9e0c1"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v5-TEST.zip"
LOCKED_PACKAGE_SHA256 = "bec7b97737c3f6ef1e4594540116fb38f41bb5837cfeb34d86a7cc0d153302f8"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-baseline-v5-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "5691b75a79bf44ad966c790db6b05ac803dfb8e0dd535fc6cccba41b636f2fdf"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(V4_BINDING_PATH) != V4_BINDING_SHA256:
    raise RuntimeError("audited Stage 1 V4 writer binding drifted")
spec = importlib.util.spec_from_file_location("stage1_v4_binding", V4_BINDING_PATH)
assert spec is not None and spec.loader is not None
v4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v4)
writer = v4.writer


def bind_candidate() -> None:
    v4.LOCKED_PACKAGE = LOCKED_PACKAGE
    v4.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    v4.LOCKED_MANIFEST = LOCKED_MANIFEST
    v4.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    v4.bind_candidate()
    v4.v3.p14.VARIANT_LABEL = "BETA V2 + STOCK 3.2.0 STAGE 1 V5 FIRST-BOOT LIFECYCLE REPAIR"


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = v4.v3.p14.offline_plan()
    plan.update({
        "binding": "beta-v2-stock-3.2.0-stage1-v5-first-boot-lifecycle-repair",
        "package": str(LOCKED_PACKAGE), "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "physical_tested": False, "publication_authorized": False,
        "next_authority_required": "one explicit powered-off Y2 connection",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return v4.v3.p14.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Stage 1 V5 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
