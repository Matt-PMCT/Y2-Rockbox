#!/usr/bin/env python3
"""Focused offline validation for the P16 V1 recovery control package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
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
CANDIDATE = WORK / f"{STEM}-test.zip"
REPORT = WORK / f"{STEM}-focused-validation.json"
BRANCH = "beta2/15-stock-rollback-recovery"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
EXPECTED_MEMBERS = {
    "P16-COMMANDS.txt",
    "P16-READ-ME-FIRST.txt",
    "p16-control-manifest.json",
    "tools/_y2_beta2_p16_recovery_paths.py",
    "tools/compare_y2_beta2_p16_protected_snapshots.py",
    "tools/run_y2_beta2_p16_accepted_runtime_v1_guarded_flash.py",
    "tools/run_y2_beta2_p16_accepted_runtime_v1_guarded_writer_offline.py",
    "tools/run_y2_beta2_p16_protected_snapshot_v1.py",
    "tools/run_y2_beta2_p16_stock_rollback_v1_guarded_flash.py",
    "tools/run_y2_beta2_p16_stock_rollback_v1_guarded_writer_offline.py",
}


def load(name: str, filename: str):
    path = ROOT / "00_tools" / filename
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


protected = load("p16_validate_protected", "run_y2_beta2_p16_protected_snapshot_v1.py")
stock = load("p16_validate_stock", "run_y2_beta2_p16_stock_rollback_v1_guarded_writer_offline.py")
accepted = load("p16_validate_accepted", "run_y2_beta2_p16_accepted_runtime_v1_guarded_writer_offline.py")
comparison = load("p16_validate_comparison", "compare_y2_beta2_p16_protected_snapshots.py")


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


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    check("candidate_present", CANDIDATE.is_file(), str(CANDIDATE))
    if not CANDIDATE.is_file():
        raise SystemExit(1)
    branch = git("branch", "--show-current")
    ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"]
    ).returncode == 0
    submodule = git("rev-parse", "HEAD:11_rockbox_android/rockbox-y1")
    check("branch_main_and_submodule",
          branch == BRANCH and ancestry and submodule == EXPECTED_SUBMODULE,
          {"branch": branch, "main_is_ancestor": ancestry, "submodule": submodule})

    try:
        locked = verify_all_inputs()
        inputs_ok = True
    except RuntimeError as exc:
        locked = {"error": str(exc)}
        inputs_ok = False
    check("all_external_inputs_hash_locked", inputs_ok, locked)

    with zipfile.ZipFile(CANDIDATE) as archive:
        bad = archive.testzip()
        names = archive.namelist()
        payloads = {name: archive.read(name) for name in names}
    check("zip_crc_and_unique_members", bad is None and len(names) == len(set(names)),
          {"bad_member": bad, "members": len(names)})
    check("control_member_set_exact", set(names) == EXPECTED_MEMBERS,
          {"missing": sorted(EXPECTED_MEMBERS - set(names)),
           "extra": sorted(set(names) - EXPECTED_MEMBERS)})
    check("control_package_contains_no_firmware_payload",
          not any(name.endswith((".img", ".bin")) or name in {"MBR", "EBR1", "EBR2"}
                  for name in names), names)

    manifest = json.loads(payloads["p16-control-manifest.json"])
    build_parent = manifest.get("build_parent_commit", "")
    build_parent_ancestor = bool(build_parent) and subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", build_parent, "HEAD"]
    ).returncode == 0
    expected_locked = {
        "official_stock_package_sha256": STOCK_PACKAGE_SHA256,
        "official_stock_manifest_sha256": STOCK_MANIFEST_SHA256,
        "accepted_p15_package_sha256": ACCEPTED_PACKAGE_SHA256,
        "accepted_p15_manifest_sha256": ACCEPTED_MANIFEST_SHA256,
        "accepted_p15_system_raw_sha256": ACCEPTED_SYSTEM_RAW_SHA256,
        "accepted_p15_system_raw_bytes": ACCEPTED_SYSTEM_RAW_BYTES,
        "source_stock_writer_sha256": SOURCE_STOCK_WRITER_SHA256,
        "source_protected_reader_sha256": SOURCE_PROTECTED_READER_SHA256,
    }
    check("manifest_identity_and_locked_inputs",
          manifest.get("priority") == "P16"
          and manifest.get("branch") == BRANCH
          and manifest.get("accepted_main") == git("rev-parse", "main")
          and build_parent_ancestor
          and manifest.get("locked_inputs") == expected_locked,
          {key: manifest.get(key) for key in (
              "priority", "branch", "accepted_main", "build_parent_commit", "locked_inputs")}
          | {"build_parent_is_ancestor": build_parent_ancestor})
    source_hashes = {
        name: sha256_bytes(data) for name, data in payloads.items() if name.startswith("tools/")
    }
    check("embedded_tools_exact_and_hash_bound",
          manifest.get("source_hashes") == source_hashes,
          source_hashes)

    protected_plan = protected.offline_plan()
    stock_plan = stock.offline_plan()
    accepted_plan = accepted.offline_plan()
    check("protected_snapshot_strictly_read_only",
          protected_plan.get("total_read_bytes") == 31457280
          and all(protected_plan.get(key) == 0 for key in (
              "write_operations", "erase_operations", "format_operations", "reset_operations"))
          and protected_plan.get("device_accessed") is False,
          protected_plan)
    check("stock_rollback_guard_contract",
          stock_plan.get("write_count") == 12
          and stock_plan.get("auxiliary_resets") == 0
          and stock_plan.get("protected_range_overlaps") == 0
          and stock_plan.get("whole_user_erase") is False
          and stock_plan.get("preloader_target") == "EMMC_BOOT_1-last"
          and stock_plan.get("device_accessed") is False,
          {key: stock_plan.get(key) for key in (
              "write_count", "auxiliary_resets", "protected_range_overlaps",
              "whole_user_erase", "preloader_target", "device_accessed")})
    check("accepted_runtime_guard_contract",
          accepted_plan.get("write_count") == 5
          and accepted_plan.get("auxiliary_resets") == 0
          and accepted_plan.get("protected_range_overlaps") == 0
          and accepted_plan.get("whole_user_erase") is False
          and accepted_plan.get("state_preserving_update") is True
          and accepted_plan.get("android_full_readback_sha256") == ACCEPTED_SYSTEM_RAW_SHA256
          and accepted_plan.get("device_accessed") is False,
          {key: accepted_plan.get(key) for key in (
              "write_count", "auxiliary_resets", "protected_range_overlaps",
              "whole_user_erase", "state_preserving_update",
              "android_full_readback_sha256", "device_accessed")})
    check("manifest_plans_exact_current_offline_plans",
          manifest.get("protected_snapshot_plan") == protected_plan
          and manifest.get("official_stock_plan") == stock_plan
          and manifest.get("accepted_runtime_plan") == accepted_plan,
          "all three serialized plans match live fail-closed validation")
    sequence = manifest.get("physical_sequence", [])
    check("seven_steps_separate_and_ordered",
          [item.get("step") for item in sequence] == list(range(1, 8))
          and sequence[0].get("operation") == "read-only"
          and sequence[1].get("name") == "official Stock 3.1.7 guarded rollback"
          and sequence[4].get("name") == "accepted P15 runtime reinstall",
          sequence)
    safety = manifest.get("safety_contract", {})
    check("no_chaining_format_or_protected_write",
          safety.get("automatic_chaining") is False
          and safety.get("whole_user_format") is False
          and safety.get("protected_range_writes") is False
          and safety.get("protected_snapshots_published") is False,
          safety)

    sample = {
        "status": "complete-read-only",
        "ranges": [
            {"name": name, "sha256": hashlib.sha256(name.encode()).hexdigest()}
            for name in comparison.RANGE_NAMES
        ],
        "sentinels": {
            **{name: hashlib.sha256(name.encode()).hexdigest()
               for name in comparison.IMMUTABLE_SENTINELS},
            "ANDROID_HEAD": "runtime-a",
        },
    }
    with tempfile.TemporaryDirectory(prefix="p16-comparison-selftest-") as temporary:
        before = Path(temporary) / "before.json"
        same = Path(temporary) / "same.json"
        runtime_changed = Path(temporary) / "runtime-changed.json"
        protected_changed = Path(temporary) / "protected-changed.json"
        immutable_changed = Path(temporary) / "immutable-changed.json"
        before.write_text(json.dumps(sample), encoding="utf-8")
        same.write_text(json.dumps(sample), encoding="utf-8")
        altered = json.loads(json.dumps(sample))
        altered["ranges"][0]["sha256"] = "0" * 64
        protected_changed.write_text(json.dumps(altered), encoding="utf-8")
        runtime = json.loads(json.dumps(sample))
        runtime["sentinels"]["ANDROID_HEAD"] = "runtime-b"
        runtime_changed.write_text(json.dumps(runtime), encoding="utf-8")
        immutable = json.loads(json.dumps(sample))
        immutable["sentinels"][comparison.IMMUTABLE_SENTINELS[0]] = "0" * 64
        immutable_changed.write_text(json.dumps(immutable), encoding="utf-8")
        identical_passed = comparison.compare(before, same)["status"] \
            == "pass-byte-identical-protected-ranges"
        runtime_change_accepted = comparison.compare(before, runtime_changed)["status"] \
            == "pass-byte-identical-protected-ranges"
        try:
            comparison.compare(before, protected_changed)
            protected_mismatch_rejected = False
        except RuntimeError:
            protected_mismatch_rejected = True
        try:
            comparison.compare(before, immutable_changed)
            immutable_mismatch_rejected = False
        except RuntimeError:
            immutable_mismatch_rejected = True
    check("protected_comparator_positive_and_negative_selftest",
          identical_passed and runtime_change_accepted
          and protected_mismatch_rejected and immutable_mismatch_rejected,
          {"identical_passed": identical_passed,
           "runtime_change_accepted": runtime_change_accepted,
           "protected_mismatch_rejected": protected_mismatch_rejected,
           "immutable_mismatch_rejected": immutable_mismatch_rejected})
    check("pending_physical_and_no_device_action",
          manifest.get("physical_status") == "not yet physically tested"
          and manifest.get("device_action") == "none",
          {"physical_status": manifest.get("physical_status"),
           "device_action": manifest.get("device_action")})

    passed = sum(1 for item in checks if item["passed"])
    payload = {
        "candidate": str(CANDIDATE),
        "candidate_sha256": sha256_file(CANDIDATE),
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed,
        "total": len(checks),
        "checks": checks,
        "device_accessed": False,
    }
    REPORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in (
        "candidate", "candidate_sha256", "status", "passed", "total", "device_accessed")},
        indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
