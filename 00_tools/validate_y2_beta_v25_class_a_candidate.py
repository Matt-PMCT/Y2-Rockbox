#!/usr/bin/env python3
"""Validate both Beta V2.5 Class A platform candidates without device access."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSEMBLER_PATH = ROOT / "00_tools/assemble_y2_beta_v25_class_a_candidate.py"
SPEC = importlib.util.spec_from_file_location("v25_class_a", ASSEMBLER_PATH)
ASSEMBLER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(ASSEMBLER)
REPORT = ASSEMBLER.OUT_DIR / "offline-validation.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def sparse_identity(data: bytes) -> tuple[int, str]:
    if len(data) < 28:
        raise RuntimeError("truncated sparse image")
    magic, major, _, file_hdr, chunk_hdr, block, total_blocks, total_chunks, _ = struct.unpack_from("<IHHHHIIII", data)
    if magic != 0xED26FF3A or major != 1 or file_hdr < 28 or chunk_hdr < 12:
        raise RuntimeError("invalid sparse header")
    pos, seen, value = file_hdr, 0, hashlib.sha256()
    zero = b"\0" * (1024 * 1024)
    for _ in range(total_chunks):
        kind, _, chunks, total_size = struct.unpack_from("<HHII", data, pos)
        pos += chunk_hdr
        raw_bytes, payload = chunks * block, total_size - chunk_hdr
        if kind == 0xCAC1:
            if payload != raw_bytes:
                raise RuntimeError("bad RAW chunk")
            value.update(data[pos:pos + payload]); pos += payload
        elif kind == 0xCAC2:
            if payload != 4:
                raise RuntimeError("bad FILL chunk")
            fill = data[pos:pos + 4]; pos += 4
            pattern = fill * (len(zero) // 4)
            for offset in range(0, raw_bytes, len(pattern)):
                value.update(pattern[:min(len(pattern), raw_bytes - offset)])
        elif kind == 0xCAC3:
            if payload:
                raise RuntimeError("bad DONT_CARE chunk")
            for offset in range(0, raw_bytes, len(zero)):
                value.update(zero[:min(len(zero), raw_bytes - offset)])
        elif kind == 0xCAC4:
            if payload != 4:
                raise RuntimeError("bad CRC chunk")
            pos += 4; raw_bytes = 0
        else:
            raise RuntimeError(f"unknown sparse chunk {kind:#x}")
        seen += chunks
    if seen != total_blocks or pos != len(data):
        raise RuntimeError("sparse extent/trailing-byte mismatch")
    return total_blocks * block, value.hexdigest()


def main() -> None:
    mac = ASSEMBLER.OUT_DIR / ASSEMBLER.MAC_NAME
    windows = ASSEMBLER.OUT_DIR / ASSEMBLER.WINDOWS_NAME
    if mac.read_bytes() != windows.read_bytes():
        raise RuntimeError("platform assets differ")
    with zipfile.ZipFile(ASSEMBLER.SOURCE) as source_archive:
        source = {name: source_archive.read(name) for name in ASSEMBLER.PAYLOADS}
    with zipfile.ZipFile(mac) as archive:
        if archive.testzip() is not None or tuple(archive.namelist()) != ASSEMBLER.ORDER:
            raise RuntimeError("candidate CRC, inventory or order failed")
        candidate = {name: archive.read(name) for name in archive.namelist()}
        if any(info.date_time != ASSEMBLER.FIXED_DATE for info in archive.infolist()):
            raise RuntimeError("ZIP timestamps are not fixed")
    for name in ASSEMBLER.PAYLOADS:
        if candidate[name] != source[name]:
            raise RuntimeError(f"reset RC5 payload drifted: {name}")
    size, raw_hash = sparse_identity(candidate["system.img"])
    if (size, raw_hash) != (ASSEMBLER.RAW_SYSTEM_SIZE, ASSEMBLER.RAW_SYSTEM_SHA256):
        raise RuntimeError("decoded system identity drifted")
    sums = dict(line.split("  ", 1) for line in candidate["SHA256SUMS.txt"].decode().splitlines())
    if set(sums.values()) != set(ASSEMBLER.PAYLOADS):
        raise RuntimeError("checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"checksum mismatch: {name}")
    manifest = json.loads(candidate["UPDATE-MANIFEST.json"])
    if (manifest.get("schema") != 2
            or manifest.get("status") != "PRODUCTION RELEASE - CLASS A UPDATE ONLY"
            or "publication_authorized" in manifest
            or "Windows and macOS physical qualification" not in manifest.get("release_gate", "")
            or manifest.get("supported_baselines") != ["Stock 3.2.0"]
            or set(manifest.get("enabled_partitions", {})) != {"UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"}
            or manifest.get("installer_contract", {}).get("format_all_permitted") is not False
            or manifest.get("installer_contract", {}).get("erase_omitted_partitions_permitted") is not False
            or manifest.get("verification_contract", {}).get("automatic_retry") is not False):
        raise RuntimeError("manifest production/safety contract drifted")
    report = {
        "status": "PASS-PUBLICATION-BLOCKED", "candidate_sha256": file_hash(mac),
        "candidate_size": mac.stat().st_size, "platform_assets_byte_identical": True,
        "payloads_exact_reset_rc5": True, "system_decoded_size": size,
        "system_decoded_sha256": raw_hash, "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
