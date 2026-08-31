#!/usr/bin/env python3
"""Offline safety validation for the P15 V3 guarded writer."""

from __future__ import annotations

import hashlib
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS = next((path for path in (
    ROOT.parent / "y2-rbox-toolchains", ROOT.parents[1] / "y2-rbox-toolchains")
              if path.is_dir()), ROOT.parent / "y2-rbox-toolchains")
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
FLASH = (ROOT / "00_tools"
         / "run_y2_beta2_p15_stock_overlay_regression_v3_guarded_flash.py")
PACKAGE = (ROOT / "build-intermediates"
           / "beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip")
MANIFEST = (ROOT / "config"
            / "y2-beta2-p15-stock-overlay-regression-v3-guarded-writer-package-manifest.json")
FOCUSED = (ROOT / "build-intermediates"
           / "beta2-p15-stock-overlay-regression-v3-active-usb-suppression-focused-validation.json")
REPORT = (ROOT / "build-intermediates"
          / "beta2-p15-stock-overlay-regression-v3-guarded-writer.json")
PACKAGE_SHA = "d6c9319550b681db007ca0bd86f0ae4fa998b8b54e57db0d66796deb87983ba5"
MANIFEST_SHA = "d5520f8b27a7a7eaed91d3603f6da7039eaf603c6d0f113208aceb9f4ecb7519"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]


def sha(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> None:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    focused = json.loads(FOCUSED.read_text(encoding="utf-8"))
    check("focused_candidate", focused.get("status") == "PASS"
          and focused.get("passed") == 19 and focused.get("total") == 19
          and focused.get("candidate_sha256", "").lower() == PACKAGE_SHA,
          {"result": f"{focused.get('passed')}/{focused.get('total')}",
           "package": focused.get("candidate_sha256")})

    with zipfile.ZipFile(PACKAGE) as archive:
        members = [{"name": info.filename, "size": info.file_size,
                    "sha256": hashlib.sha256(archive.read(info)).hexdigest()}
                   for info in archive.infolist()]
    expected_manifest = {"output": {"sha256": PACKAGE_SHA,
                                     "member_count": len(members)},
                         "members": members}
    check("immutable_inputs", sha(PACKAGE) == PACKAGE_SHA
          and sha(MANIFEST) == MANIFEST_SHA
          and json.loads(MANIFEST.read_text(encoding="utf-8")) == expected_manifest,
          {"package": sha(PACKAGE), "manifest": sha(MANIFEST),
           "members": len(members)})

    runs = [subprocess.run([str(PYTHON), "-B", str(FLASH), "--offline"],
                           text=True, capture_output=True, timeout=180)
            for _ in range(2)]
    plan = json.loads(runs[0].stdout) if runs[0].returncode == 0 else {}
    check("repeatable_preflight", all(run.returncode == 0 for run in runs)
          and runs[0].stdout == runs[1].stdout,
          {"returncodes": [run.returncode for run in runs],
           "identical": runs[0].stdout == runs[1].stdout,
           "stderr": [run.stderr for run in runs]})
    check("state_preserving_contract", plan.get("write_order") == ORDER
          and plan.get("write_count") == 5
          and plan.get("whole_user_erase") is False
          and plan.get("format_user_before_flash") is False
          and plan.get("preloader_target") == "not-written"
          and plan.get("preserved_partitions") == [
              "PRELOADER", "MBR", "EBR1", "SEC_RO", "EBR2", "CACHE", "USRDATA"],
          {key: plan.get(key) for key in (
              "write_order", "write_count", "whole_user_erase",
              "format_user_before_flash", "preloader_target",
              "preserved_partitions")})
    check("identity_and_full_readback_guards",
          plan.get("accepted_connection_modes") == ["BROM", "PRELOADER"]
          and plan.get("protected_range_overlaps") == 0
          and plan.get("prewrite_table_probes") == ["MBR", "EBR1", "EBR2"]
          and plan.get("postwrite_full_readbacks") == ORDER
          and plan.get("android_full_readback_sha256")
              == "d539b740039d5da938098787a60fef28b3609788a7ef60e1cac4749bbdea5deb",
          {key: plan.get(key) for key in (
              "accepted_connection_modes", "protected_range_overlaps",
              "prewrite_table_probes", "postwrite_full_readbacks",
              "android_full_readback_sha256")})

    passed = sum(bool(item["passed"]) for item in checks.values())
    report = {"candidate": "P15 V3 state-preserving guarded writer",
              "status": "offline-pass-hash-bound" if passed == len(checks) else "fail",
              "passed": passed, "total": len(checks),
              "physical_execution_started": False, "device_accessed": False,
              "package_sha256": PACKAGE_SHA, "offline_plan": plan,
              "checks": checks}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "status", "passed", "total", "package_sha256",
        "physical_execution_started", "device_accessed")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
