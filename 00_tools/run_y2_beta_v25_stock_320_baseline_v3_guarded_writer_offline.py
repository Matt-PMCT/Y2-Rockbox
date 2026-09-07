#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Stage 1 V3."""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
P14_BINDING = ROOT / "00_tools/run_y2_beta2_p14_boot_presentation_v5_guarded_writer_offline.py"
P14_BINDING_SHA256 = "d7eb5257c67e983d660494069d18cee6268837e8a3845b53d7eb4e7f6d27b430"
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v3-TEST.zip"
LOCKED_PACKAGE_SHA256 = "38269ad1e8788c3223ffeec2c5375b092335a76cf5b89a5bc4fd6404d887cd36"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-stock-3.2.0-baseline-v3-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "4e15f2722aa9a9793f79d9a93ed23a1cb7b39be11a187a6691050a70ac6378a4"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-stock-3.2.0-baseline-v2/system/system.raw.img"
SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
SYSTEM_RAW_BYTES = 859832320
TABLE_REFERENCES = ROOT / "config/y2-stock-3.2.0-partition-table-probes.json"
TABLE_REFERENCES_SHA256 = "646aab0f9350cbd86c0dabe93233fb3ebef598674a5977d2819f7640e1981a66"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_p14_binding():
    if not P14_BINDING.is_file() or sha256_file(P14_BINDING) != P14_BINDING_SHA256:
        raise RuntimeError("audited P14 writer binding is missing or drifted")
    os.environ["Y2_P14_WRITER_VARIANT"] = "v8"
    spec = importlib.util.spec_from_file_location("stage1_v3_p14_binding", P14_BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(P14_BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


p14 = load_p14_binding()
writer = p14.writer


def bind_candidate() -> None:
    if (not TABLE_REFERENCES.is_file()
            or sha256_file(TABLE_REFERENCES) != TABLE_REFERENCES_SHA256):
        raise RuntimeError("Stock 3.2.0 partition-table references drifted")
    reference_manifest = json.loads(TABLE_REFERENCES.read_text("utf-8"))
    if (reference_manifest.get("source") != "official Y2 FM Stock 3.2.0"
            or reference_manifest.get("encoding") != "base64"):
        raise RuntimeError("Stock 3.2.0 partition-table identity changed")
    members = reference_manifest.get("members", {})
    if set(members) != set(p14.TABLE_PROBES):
        raise RuntimeError("partition-table reference set changed")
    references: dict[str, bytes] = {}
    for name, (_start, expected_hash) in p14.TABLE_PROBES.items():
        record = members[name]
        data = base64.b64decode(record["data"], validate=True)
        if (record.get("size") != 512 or len(data) != 512
                or record.get("sha256") != expected_hash
                or hashlib.sha256(data).hexdigest() != expected_hash):
            raise RuntimeError(f"Stock 3.2.0 {name} reference changed")
        references[name] = data
    p14.VARIANT_LABEL = "BETA V2 + STOCK 3.2.0 STAGE 1 V3 PRESENTATION REPAIR"
    p14.LOCKED_PACKAGE = LOCKED_PACKAGE
    p14.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    p14.LOCKED_MANIFEST = LOCKED_MANIFEST
    p14.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    p14.SYSTEM_RAW = SYSTEM_RAW
    p14.SYSTEM_RAW_SHA256 = SYSTEM_RAW_SHA256
    p14.SYSTEM_RAW_BYTES = SYSTEM_RAW_BYTES
    p14.TABLE_PROBE_REFERENCE_BYTES = references


bind_candidate()
EXPECTED_FINAL_ORDER = p14.EXPECTED_FINAL_ORDER
TABLE_PROBES = p14.TABLE_PROBES


def offline_plan() -> dict[str, object]:
    bind_candidate()
    plan = p14.offline_plan()
    plan.update({
        "binding": "beta-v2-stock-3.2.0-stage1-v3-presentation-repair",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "table_probe_reference_manifest": str(TABLE_REFERENCES),
        "table_probe_reference_manifest_sha256": TABLE_REFERENCES_SHA256,
        "focused_final_verifier": (
            "five-target-full-readback; sparse-aware Android comparison to pinned raw"
        ),
        "android_full_readback_bytes": SYSTEM_RAW_BYTES,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "sd_boot_log_expected": "y2_p14_v8_presentation_latest.txt",
        "physical_tested": False,
        "publication_authorized": False,
        "next_authority_required": "one explicit powered-off Y2 connection",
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
        print(f"Stage 1 V3 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
