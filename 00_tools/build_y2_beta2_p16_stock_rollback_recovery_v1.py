#!/usr/bin/env python3
"""Build the deterministic P16 V1 rollback/recovery control package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path

from _y2_beta2_p16_recovery_paths import (
    ACCEPTED_MANIFEST_SHA256,
    ACCEPTED_PACKAGE_SHA256,
    ACCEPTED_SYSTEM_RAW_BYTES,
    ACCEPTED_SYSTEM_RAW_SHA256,
    SOURCE_PROTECTED_READER_SHA256,
    SOURCE_STOCK_WRITER_SHA256,
    STOCK_MANIFEST_SHA256,
    STOCK_PACKAGE_SHA256,
    ensure_updater_python,
    verify_all_inputs,
)


ensure_updater_python()

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
STEM = "beta2-p16-stock-rollback-recovery-v1-control"
ITERATION = "v1-initial-protected-comparison"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
BRANCH = "beta2/15-stock-rollback-recovery"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
ZIP_TIMESTAMP = (2026, 8, 31, 12, 0, 0)

SOURCES = (
    "_y2_beta2_p16_recovery_paths.py",
    "run_y2_beta2_p16_protected_snapshot_v1.py",
    "run_y2_beta2_p16_stock_rollback_v1_guarded_writer_offline.py",
    "run_y2_beta2_p16_stock_rollback_v1_guarded_flash.py",
    "run_y2_beta2_p16_accepted_runtime_v1_guarded_writer_offline.py",
    "run_y2_beta2_p16_accepted_runtime_v1_guarded_flash.py",
    "compare_y2_beta2_p16_protected_snapshots.py",
)


def load(name: str, filename: str):
    path = ROOT / "00_tools" / filename
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


protected = load("p16_build_protected", "run_y2_beta2_p16_protected_snapshot_v1.py")
stock = load("p16_build_stock", "run_y2_beta2_p16_stock_rollback_v1_guarded_writer_offline.py")
accepted = load("p16_build_accepted", "run_y2_beta2_p16_accepted_runtime_v1_guarded_writer_offline.py")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
    if bad is not None:
        raise RuntimeError(f"P16 control package failed CRC at {bad}")


def main() -> None:
    branch = git("branch", "--show-current")
    if branch != BRANCH:
        raise RuntimeError(f"P16 V1 must build on {BRANCH}, not {branch}")
    subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"],
        check=True,
    )
    submodule = git("rev-parse", "HEAD:11_rockbox_android/rockbox-y1")
    if submodule != EXPECTED_SUBMODULE:
        raise RuntimeError(f"P16 Rockbox submodule drifted: {submodule}")

    locked_inputs = verify_all_inputs()
    protected_plan = protected.offline_plan()
    stock_plan = stock.offline_plan()
    accepted_plan = accepted.offline_plan()
    source_payloads = {
        f"tools/{name}": (ROOT / "00_tools" / name).read_bytes() for name in SOURCES
    }
    source_hashes = {
        name: sha256_bytes(data) for name, data in sorted(source_payloads.items())
    }
    sequence = [
        {
            "step": 1,
            "name": "pre-rollback protected snapshot",
            "operation": "read-only",
            "authority": "separate physical approval",
        },
        {
            "step": 2,
            "name": "official Stock 3.1.7 guarded rollback",
            "operation": "12 partition writes; no auxiliary protected resets",
            "authority": "separate destructive physical approval",
        },
        {
            "step": 3,
            "name": "post-Stock protected snapshot and byte comparison",
            "operation": "read-only",
            "authority": "separate physical approval",
        },
        {
            "step": 4,
            "name": "official Stock physical regression",
            "operation": "manual UI test; no tool write",
            "authority": "user physical test",
        },
        {
            "step": 5,
            "name": "accepted P15 runtime reinstall",
            "operation": "5 state-preserving partition writes",
            "authority": "separate destructive physical approval",
        },
        {
            "step": 6,
            "name": "final protected snapshot and byte comparison",
            "operation": "read-only",
            "authority": "separate physical approval",
        },
        {
            "step": 7,
            "name": "Rockbox, Stock, Boot Settings and USB regression",
            "operation": "manual UI test; no tool write",
            "authority": "user physical test",
        },
    ]
    manifest = {
        "schema_version": 1,
        "package": STEM,
        "release": "Beta V2",
        "priority": "P16",
        "branch": BRANCH,
        "iteration": ITERATION,
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": git("rev-parse", "HEAD"),
        "accepted_main": git("rev-parse", "main"),
        "main_is_ancestor": True,
        "rockbox_submodule_commit": submodule,
        "purpose": "prove Stock rollback and exact accepted-runtime recovery without protected-range damage",
        "locked_inputs": {
            "official_stock_package_sha256": STOCK_PACKAGE_SHA256,
            "official_stock_manifest_sha256": STOCK_MANIFEST_SHA256,
            "accepted_p15_package_sha256": ACCEPTED_PACKAGE_SHA256,
            "accepted_p15_manifest_sha256": ACCEPTED_MANIFEST_SHA256,
            "accepted_p15_system_raw_sha256": ACCEPTED_SYSTEM_RAW_SHA256,
            "accepted_p15_system_raw_bytes": ACCEPTED_SYSTEM_RAW_BYTES,
            "source_stock_writer_sha256": SOURCE_STOCK_WRITER_SHA256,
            "source_protected_reader_sha256": SOURCE_PROTECTED_READER_SHA256,
        },
        "verified_input_labels": locked_inputs,
        "source_hashes": source_hashes,
        "protected_snapshot_plan": protected_plan,
        "official_stock_plan": stock_plan,
        "accepted_runtime_plan": accepted_plan,
        "physical_sequence": sequence,
        "safety_contract": {
            "automatic_chaining": False,
            "whole_user_format": False,
            "protected_range_writes": False,
            "protected_snapshots_published": False,
            "preloader_written_last_for_stock": True,
            "accepted_runtime_is_state_preserving": True,
        },
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }
    runbook = """Y2 Beta V2 P16 V1 — Stock rollback and recovery\n\nThis is a deterministic control package, not a one-click firmware ZIP.\nEvery device operation is deliberately separate and fail-closed.\nDo not publish protected snapshot data; it is unique to the device.\n\nPhysical order:\n1. Capture the read-only protected snapshot.\n2. Flash the hash-locked official Stock package with the guarded writer.\n3. Capture and compare a second protected snapshot.\n4. Pass the official Stock UI regression.\n5. Reinstall the hash-locked, physically accepted P15 runtime.\n6. Capture and compare the final protected snapshot.\n7. Pass Rockbox, Stock, Boot Settings and USB regression.\n\nStop immediately if any offline guard, flash, snapshot, or comparison fails.\n"""
    commands = """# Run from the P16 worktree; each command is a separate step.\npython3 -B 00_tools/run_y2_beta2_p16_protected_snapshot_v1.py\npython3 -B 00_tools/run_y2_beta2_p16_stock_rollback_v1_guarded_flash.py --offline\npython3 -B 00_tools/run_y2_beta2_p16_accepted_runtime_v1_guarded_flash.py --offline\n\n# Physical execution commands are run one at a time only after their specific gate is reached:\npython3 -B 00_tools/run_y2_beta2_p16_protected_snapshot_v1.py --execute\npython3 -B 00_tools/run_y2_beta2_p16_stock_rollback_v1_guarded_flash.py --execute\npython3 -B 00_tools/run_y2_beta2_p16_accepted_runtime_v1_guarded_flash.py --execute\npython3 -B 00_tools/compare_y2_beta2_p16_protected_snapshots.py BEFORE/diagnostic-report.json AFTER/diagnostic-report.json\n"""
    members = dict(source_payloads)
    members.update({
        "P16-READ-ME-FIRST.txt": runbook.encode("utf-8"),
        "P16-COMMANDS.txt": commands.encode("utf-8"),
        "p16-control-manifest.json": (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8"),
    })
    deterministic_zip(OUT, members)
    output_sha = sha256_file(OUT)
    OUT_SHA.write_text(f"{output_sha}  {OUT.name}\n", encoding="ascii")
    report = {
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": output_sha,
        "member_count": len(members),
        "branch": branch,
        "head": git("rev-parse", "HEAD"),
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
