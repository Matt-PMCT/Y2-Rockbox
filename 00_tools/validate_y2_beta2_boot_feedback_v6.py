#!/usr/bin/env python3
"""Validate the boot-feedback v6 recovery package without device access."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-01-boot-feedback-v4-focused-test.zip"
CANDIDATE = WORK / "beta2-01-boot-feedback-v6-recovery-test.zip"
BASE_SHA256 = "E8CE2B5C7E0A4DDA6D5C773CA0318216156BEA58558C564CFA4F588D4B4FB59D"
EXPECTED_PACKAGE_SHA256 = "B1872735240584535393BE1ADA8201213186347940EFE4F03A273AC51A3F2D4A"
REPORT = WORK / "beta2-01-boot-feedback-v6-offline-validation.json"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v4 = load("beta2_boot_v6_validator_v4", ROOT / "00_tools" / "build_y2_beta2_boot_feedback_v4.py")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    return digest(path.read_bytes())


def ramdisk_members(image: bytes) -> tuple[dict[str, bytes], bytes, str]:
    entries, parts, _, label = v4.PATCHER.ramdisk(image)
    return {entry["name"]: entry["data"] for entry in entries}, parts["kernel"], label


def main() -> None:
    checks: dict[str, dict[str, object]] = {}
    checks["required_artifacts"] = {
        "passed": BASE.is_file() and CANDIDATE.is_file(),
        "detail": "base and candidate present",
    }
    checks["pinned_identities"] = {
        "passed": file_digest(BASE) == BASE_SHA256
        and file_digest(CANDIDATE) == EXPECTED_PACKAGE_SHA256,
        "detail": {"base": file_digest(BASE), "candidate": file_digest(CANDIDATE)},
    }
    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(CANDIDATE) as candidate_zip:
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name) for name in candidate_zip.namelist()}
        checks["zip_crc"] = {
            "passed": base_zip.testzip() is None and candidate_zip.testzip() is None,
            "detail": "both ZIP CRC checks passed",
        }
    ignored_base = {
        "BETA2-01-BOOT-V4-READ-ME-FIRST.txt",
        "beta2-01-boot-feedback-v4-focused-test.json",
    }
    ignored_candidate = {
        "BETA2-01-BOOT-V6-READ-ME-FIRST.txt",
        "beta2-01-boot-feedback-v6-recovery-test.json",
    }
    payload_names = sorted(set(base) - ignored_base)
    candidate_payload_names = sorted(set(candidate) - ignored_candidate)
    changed = [name for name in payload_names if digest(base[name]) != digest(candidate[name])]
    checks["bounded_package_scope"] = {
        "passed": payload_names == candidate_payload_names
        and changed == ["boot.img", "recovery.img"],
        "detail": {"changed_from_v4": changed},
    }
    immutable = [name for name in payload_names if name not in ("boot.img", "recovery.img")]
    checks["v4_system_and_firmware_immutable"] = {
        "passed": all(base[name] == candidate[name] for name in immutable),
        "detail": {name: digest(candidate[name]) for name in immutable},
    }
    boot_details = {}
    boot_ok = True
    for image_name in ("boot.img", "recovery.img"):
        base_ramdisk, base_kernel, base_label = ramdisk_members(base[image_name])
        new_ramdisk, new_kernel, new_label = ramdisk_members(candidate[image_name])
        changed_entries = sorted(
            name for name in set(base_ramdisk) | set(new_ramdisk)
            if base_ramdisk.get(name) != new_ramdisk.get(name)
        )
        route_unchanged = (
            base_ramdisk[v4.ROUTE_SCRIPT] == new_ramdisk[v4.ROUTE_SCRIPT]
        )
        guard = new_ramdisk[v4.ROUTE_GUARD].decode("ascii")
        tokens = (
            'BUILD="y2-beta2-boot-v6-presentation-fail-open"',
            "NATIVE_RELEASE_FAILSAFE_CYCLES=75",
            "native_presentation_release_watcher",
            "presentation-timeout-fail-open-$WATCH_ROUTE",
            "physical-route-changed-fail-open",
            "launch_owner=unchanged-v4",
            "hard_fail_open_seconds=$NATIVE_RELEASE_FAILSAFE_CYCLES",
        )
        image_ok = (
            changed_entries == [v4.ROUTE_GUARD]
            and route_unchanged
            and base_kernel == new_kernel
            and base_label == new_label
            and all(token in guard for token in tokens)
            and "coordinate_native_bootanimation" not in guard
        )
        boot_ok &= image_ok
        boot_details[image_name] = {
            "passed": image_ok,
            "changed_ramdisk_entries": changed_entries,
            "route_script_unchanged": route_unchanged,
            "kernel_sha256": digest(new_kernel),
        }
    checks["launch_independent_bounded_presentation"] = {
        "passed": boot_ok,
        "detail": boot_details,
    }
    manifest = json.loads(candidate["beta2-01-boot-feedback-v6-recovery-test.json"])
    checks["manifest_contract"] = {
        "passed": manifest.get("changed_from_v4") == ["boot.img", "recovery.img"]
        and "cannot decide whether Rockbox launches" in manifest.get("safety_rule", "")
        and "75-second fail-open" in candidate[
            "BETA2-01-BOOT-V6-READ-ME-FIRST.txt"].decode("utf-8"),
        "detail": manifest.get("safety_rule"),
    }
    all_passed = all(item["passed"] for item in checks.values())
    report = {
        "candidate": "beta2-01-boot-feedback-v6-recovery-test",
        "status": "offline-pass-physical-test-required" if all_passed else "FAIL",
        "passed": sum(1 for item in checks.values() if item["passed"]),
        "total": len(checks),
        "all_passed": all_passed,
        "package_sha256": file_digest(CANDIDATE),
        "checks": checks,
        "device_accessed": False,
        "physical_execution_started": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
