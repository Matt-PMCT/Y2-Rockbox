#!/usr/bin/env python3
"""Hash-bind the audited five-target writer to Beta V2.5 FM V3."""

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
LOCKED_PACKAGE = ROOT / "build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-fm-stock-3.2.0-v3-TEST.zip"
LOCKED_PACKAGE_SHA256 = "f70d4417ce379cafd4951e4352dcd34453926464b969cee042bc04bf56b18971"
LOCKED_MANIFEST = ROOT / "config/y2-beta-v2.5-fm-stock-3.2.0-v3-writer-manifest.json"
LOCKED_MANIFEST_SHA256 = "9d6289913653481be397d7d54983cf56b0fa52de0746d2a5ad6c4955e20e2660"
SYSTEM_RAW = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v3/system/system.v25.raw.img"
SYSTEM_RAW_SHA256 = "32e2fd3536ebeda487768b2212e1be0544fca86fbd2a6ad6ddc6d9f0651326bc"
SYSTEM_RAW_BYTES = 859832320
TABLE_PROBE_REFERENCES = ROOT / "config/y2-stock-3.2.0-partition-table-probes.json"
TABLE_PROBE_REFERENCES_SHA256 = "646aab0f9350cbd86c0dabe93233fb3ebef598674a5977d2819f7640e1981a66"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


if sha256_file(P14_BINDING) != P14_BINDING_SHA256:
    raise RuntimeError("audited P14 writer binding is missing or drifted")
os.environ["Y2_P14_WRITER_VARIANT"] = "v8"
spec = importlib.util.spec_from_file_location("v25_fm_v3_p14", P14_BINDING)
p14 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(p14)
writer = p14.writer


def bind_candidate() -> None:
    if sha256_file(TABLE_PROBE_REFERENCES) != TABLE_PROBE_REFERENCES_SHA256:
        raise RuntimeError("Stock 3.2.0 partition-table references drifted")
    reference_manifest = json.loads(TABLE_PROBE_REFERENCES.read_text("utf-8"))
    if (reference_manifest.get("source") != "official Y2 FM Stock 3.2.0"
            or reference_manifest.get("encoding") != "base64"):
        raise RuntimeError("Stock 3.2.0 table reference identity changed")
    members = reference_manifest.get("members", {})
    if set(members) != set(p14.TABLE_PROBES):
        raise RuntimeError("Stock 3.2.0 table reference set changed")
    references = {}
    for name, (_start, expected_hash) in p14.TABLE_PROBES.items():
        record = members[name]
        data = base64.b64decode(record["data"], validate=True)
        if (record.get("size") != 512 or len(data) != 512
                or record.get("sha256") != expected_hash
                or hashlib.sha256(data).hexdigest() != expected_hash):
            raise RuntimeError(f"Stock 3.2.0 {name} table reference changed")
        references[name] = data
    p14.VARIANT_LABEL = "BETA V2.5 FM STOCK 3.2.0 V3"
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
        "binding": "beta-v2.5-fm-stock-3.2.0-v3-state-preserving",
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "table_probe_reference_manifest": str(TABLE_PROBE_REFERENCES),
        "table_probe_reference_manifest_sha256": TABLE_PROBE_REFERENCES_SHA256,
        "android_full_readback_bytes": SYSTEM_RAW_BYTES,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "physical_tested": False,
        "publication_authorized": False,
        "next_authority_required": "one explicit powered-off Y2 connection",
    })
    return plan


def run_execute() -> int:
    bind_candidate()
    return p14.run_execute()


if __name__ == "__main__":
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Beta V2.5 FM V3 guarded-writer offline failure: {exc}")
        raise SystemExit(1)
