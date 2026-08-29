#!/usr/bin/env python3
"""Offline safety validation for the P14 V5 state-preserving writer."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VARIANT = os.environ.get("Y2_P14_WRITER_VARIANT", "v5")
if VARIANT not in ("v5", "v6", "v7", "v8"):
    raise RuntimeError(f"unsupported P14 writer variant: {VARIANT}")
VARIANT_LABEL = VARIANT.upper()
TOOLS = next((path for path in (
    ROOT.parent / "y2-rbox-toolchains",
    ROOT.parents[1] / "y2-rbox-toolchains") if path.is_dir()),
    ROOT.parent / "y2-rbox-toolchains")
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
BINDING = (ROOT / "00_tools"
           / "run_y2_beta2_p14_boot_presentation_v5_guarded_writer_offline.py")
FLASH = ROOT / {
    "v5": "00_tools/run_y2_beta2_p14_boot_presentation_v5_guarded_flash.py",
    "v6": "00_tools/run_y2_beta2_p14_boot_presentation_v6_guarded_flash.py",
    "v7": "00_tools/run_y2_beta2_p14_boot_presentation_v7_guarded_flash.py",
    "v8": "00_tools/run_y2_beta2_p14_boot_presentation_v8_guarded_flash.py",
}[VARIANT]
PACKAGE = (ROOT / "build-intermediates"
           / f"beta2-p14-boot-presentation-{VARIANT}-p12-base-test.zip")
MANIFEST = (ROOT / "config"
            / f"y2-beta2-p14-boot-presentation-{VARIANT}-guarded-writer-package-manifest.json")
FOCUSED = (ROOT / "build-intermediates"
           / f"beta2-p14-boot-presentation-{VARIANT}-p12-base-focused-validation.json")
RAW = (ROOT / "build-intermediates"
       / f"beta2-p14-boot-presentation-{VARIANT}-system/system.raw.img")
REPORT = (ROOT / "build-intermediates"
          / f"beta2-p14-boot-presentation-{VARIANT}-guarded-writer.json")
PACKAGE_SHA = {
    "v5": "48efd12d0afe50f22a900878cd99a7967c371ebbb61eee3e87905a9014655147",
    "v6": "59449b90b05de4b99344c9f0522c781eb23ef6a9180b549300b700b3a057960f",
    "v7": "6d498baba0ae5a80229c0772ae5ec586553bb02dfbb80228eae4376f718a999a",
    "v8": "3feb37a830a10b9677145b4282415f46a5017f475d69a6629e7848d0be91e689",
}[VARIANT]
MANIFEST_SHA = {
    "v5": "baef4a7812b58ba345fad2b1c59e6141312943da994189cdc1b6ea2389afab8c",
    "v6": "cbaa6d518479a17da87bae1427277a51d8398a71cab44a243ba3e1364f04b6a0",
    "v7": "9922ddc1e60ca3bd71d315173da4a724de5679ffef0a33c2c56ff2682a3972d4",
    "v8": "a65d866cde6d04ec31c1d336085fab6662ca0817b357080c1f8c7c9d49b3bf48",
}[VARIANT]
RAW_SHA = {
    "v5": "4c43651a837d3c5fd37924c7b38a3b2dc2fa7a6405983ce623e5c970d41695c2",
    "v6": "efdd346f4d2bd1e64efa875a3a7619d49c58a88ff05b33b42cc19c579d1702dc",
    "v7": "b651b0ce0196e42bb062302fcb971b52a6a0627fcf968319f524c3f84ab2850f",
    "v8": "d539b740039d5da938098787a60fef28b3609788a7ef60e1cac4749bbdea5deb",
}[VARIANT]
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
          and focused.get("passed") == {"v5": 22, "v6": 24, "v7": 26,
                                          "v8": 27}[VARIANT]
          and focused.get("total") == {"v5": 22, "v6": 24, "v7": 26,
                                         "v8": 27}[VARIANT]
          and focused.get("candidate_sha256", "").lower() == PACKAGE_SHA,
          {"result": f"{focused.get('passed')}/{focused.get('total')}",
           "package": focused.get("candidate_sha256")})

    with zipfile.ZipFile(PACKAGE) as archive:
        members = [{"name": item.filename, "size": item.file_size,
                    "sha256": hashlib.sha256(archive.read(item)).hexdigest()}
                   for item in archive.infolist()]
    expected_manifest = {"output": {"sha256": PACKAGE_SHA,
                                     "member_count": len(members)},
                         "members": members}
    check("immutable_inputs", sha(PACKAGE) == PACKAGE_SHA
          and sha(MANIFEST) == MANIFEST_SHA
          and json.loads(MANIFEST.read_text(encoding="utf-8")) == expected_manifest
          and RAW.stat().st_size == 859832320 and sha(RAW) == RAW_SHA,
          {"package": sha(PACKAGE), "manifest": sha(MANIFEST),
           "raw": sha(RAW), "members": len(members)})

    runs = [subprocess.run([str(PYTHON), "-B", str(FLASH), "--offline"],
                           text=True, capture_output=True, timeout=180)
            for _ in range(2)]
    plan = json.loads(runs[0].stdout) if runs[0].returncode == 0 else {}
    check("repeatable_preflight", all(run.returncode == 0 for run in runs)
          and runs[0].stdout == runs[1].stdout,
          {"returncodes": [run.returncode for run in runs],
           "identical": runs[0].stdout == runs[1].stdout})
    check("state_preserving_write_contract",
          plan.get("write_order") == ORDER and plan.get("write_count") == 5
          and plan.get("auxiliary_resets") == 0
          and plan.get("whole_user_erase") is False
          and plan.get("format_user_before_flash") is False
          and plan.get("format_skippable_partitions") is False
          and plan.get("preloader_target") == "not-written"
          and plan.get("preserved_partitions") == [
              "PRELOADER", "MBR", "EBR1", "SEC_RO", "EBR2", "CACHE", "USRDATA"],
          {key: plan.get(key) for key in (
              "write_order", "write_count", "auxiliary_resets",
              "whole_user_erase", "preloader_target", "preserved_partitions")})
    check("identity_and_range_guards",
          plan.get("protected_range_overlaps") == 0
          and plan.get("accepted_connection_modes") == ["BROM", "PRELOADER"]
          and plan.get("exact_emmc_identity_required", {}).get("cid")
              == "4e58324d15010046e0f5444d42063522"
          and plan.get("prewrite_table_probes") == ["MBR", "EBR1", "EBR2"],
          {key: plan.get(key) for key in (
              "protected_range_overlaps", "accepted_connection_modes",
              "exact_emmc_identity_required", "prewrite_table_probes")})
    check("full_readback_gate",
          plan.get("postwrite_full_readbacks") == ORDER
          and plan.get("android_full_readback_bytes") == 859832320
          and plan.get("android_full_readback_sha256") == RAW_SHA
          and plan.get("focused_final_verifier")
              == f"five-target-full-readback; Android compared to pinned P14 {VARIANT_LABEL} raw image",
          {key: plan.get(key) for key in (
              "postwrite_full_readbacks", "android_full_readback_bytes",
              "android_full_readback_sha256", "focused_final_verifier")})
    parse = subprocess.run([str(PYTHON), "-m", "py_compile", str(BINDING),
                            str(FLASH), str(Path(__file__))],
                           text=True, capture_output=True)
    check("offline_only_validation", parse.returncode == 0
          and plan.get("execution_enabled") is False
          and plan.get("device_accessed") is False
          and plan.get("physical_execution_started") is False,
          {"parse": parse.returncode,
           "execution_enabled": plan.get("execution_enabled"),
           "device_accessed": plan.get("device_accessed")})

    passed = sum(bool(item["passed"]) for item in checks.values())
    report = {"candidate": f"P14 {VARIANT_LABEL} state-preserving guarded writer",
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
