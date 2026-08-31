#!/usr/bin/env python3
"""Fail-closed writer binding for the exact P15 V2 candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
P14_BINDING = (ROOT / "00_tools"
               / "run_y2_beta2_p14_boot_presentation_v5_guarded_writer_offline.py")
P14_BINDING_SHA256 = "ade8bf32e70d8886ad012b44bef85aeb133a430339f6ae6d33946e25552c5a78"
LOCKED_PACKAGE = (ROOT / "build-intermediates"
                  / "beta2-p15-stock-overlay-regression-v2-p14-base-test.zip")
LOCKED_PACKAGE_SHA256 = "abcc0fe6bd61bd7ccfa805e76718cacf852d867f8d85c69afa493b405e36bad5"
LOCKED_MANIFEST = (ROOT / "config"
                   / "y2-beta2-p15-stock-overlay-regression-v2-guarded-writer-package-manifest.json")
LOCKED_MANIFEST_SHA256 = "3490decd90795eb252a3fa76c21dbfe2f43f3e3fb1f8b0349b43b7c8efa31a79"
SYSTEM_RAW = (ROOT / "build-intermediates"
              / "beta2-p14-boot-presentation-v8-system/system.raw.img")
SYSTEM_RAW_SHA256 = "d539b740039d5da938098787a60fef28b3609788a7ef60e1cac4749bbdea5deb"
SYSTEM_RAW_BYTES = 859832320


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_p14_binding():
    if not P14_BINDING.is_file() or sha256_file(P14_BINDING) != P14_BINDING_SHA256:
        raise RuntimeError("Accepted P14 writer binding is missing or drifted")
    os.environ["Y2_P14_WRITER_VARIANT"] = "v8"
    spec = importlib.util.spec_from_file_location("p15_v2_p14_binding", P14_BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(P14_BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


p14 = load_p14_binding()
writer = p14.writer


def bind_candidate() -> None:
    """Rebind only immutable payload inputs; retain audited P14 safety logic."""
    p14.VARIANT_LABEL = "P15 V2"
    p14.LOCKED_PACKAGE = LOCKED_PACKAGE
    p14.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    p14.LOCKED_MANIFEST = LOCKED_MANIFEST
    p14.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    p14.SYSTEM_RAW = SYSTEM_RAW
    p14.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    p14.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES


bind_candidate()
EXPECTED_FINAL_ORDER = p14.EXPECTED_FINAL_ORDER
TABLE_PROBES = p14.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = p14.offline_plan()
    plan.update({
        "binding": "beta2-p15-stock-overlay-regression-v2-state-preserving",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "focused_final_verifier":
            "five-target-full-readback; Android compared to pinned P14 V8 raw image",
        "next_authority_required": "connect powered-off Y2 after validation",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return p14.run_execute()


def main() -> int:
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"P15 V2 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
