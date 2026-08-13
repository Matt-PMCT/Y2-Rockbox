#!/usr/bin/env python3
"""Offline safety gate for the boot-feedback v3 writer and launcher."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT.parent / "y2-rbox-toolchains"
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
PACKAGE = ROOT / "build-intermediates/beta2-01-boot-feedback-v3-focused-test.zip"
MANIFEST = ROOT / "config/y2-beta2-boot-v3-guarded-writer-package-manifest.json"
BINDING = ROOT / "00_tools/run_y2_beta2_boot_v3_guarded_writer_offline.py"
WRAPPER = TOOLS / "run_y2_beta2_boot_v3_guarded_flash.py"
LAUNCHER = TOOLS / "Launch Y2 Beta2 Boot V3 Guarded Flash.command"
REPORT = WORK = ROOT / "build-intermediates/beta2-01-boot-v3-writer-validation.json"
PACKAGE_SHA = "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b"
MANIFEST_SHA = "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c"
BINDING_SHA = "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452"
WRAPPER_SHA = "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca"
LAUNCHER_SHA = "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a"
WRITE_ORDER = ["MBR", "EBR1", "UBOOT", "BOOTIMG", "RECOVERY", "SEC_RO",
               "LOGO", "EBR2", "ANDROID", "CACHE", "USRDATA", "PRELOADER"]


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_wrapper():
    spec = importlib.util.spec_from_file_location("boot_v3_execution", WRAPPER)
    if spec is None or spec.loader is None:
        raise RuntimeError(WRAPPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, evidence: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "evidence": evidence})
        if not passed:
            raise AssertionError(f"{name}: {evidence}")

    check("hash_pins", sha(PACKAGE) == PACKAGE_SHA and sha(MANIFEST) == MANIFEST_SHA
          and sha(BINDING) == BINDING_SHA and sha(WRAPPER) == WRAPPER_SHA
          and sha(LAUNCHER) == LAUNCHER_SHA,
          {"package": sha(PACKAGE), "manifest": sha(MANIFEST),
           "binding": sha(BINDING), "wrapper": sha(WRAPPER),
           "launcher": sha(LAUNCHER)})

    with zipfile.ZipFile(PACKAGE) as archive:
        members = [{"name": item.filename, "size": item.file_size,
                    "sha256": hashlib.sha256(archive.read(item)).hexdigest()}
                   for item in archive.infolist()]
    expected_manifest = {
        "output": {"sha256": PACKAGE_SHA, "member_count": len(members)},
        "members": members,
    }
    check("manifest_exact", json.loads(MANIFEST.read_text()) == expected_manifest,
          {"members": len(members)})

    offline_runs = [
        subprocess.run([str(PYTHON), "-B", str(BINDING), "--offline"],
                       capture_output=True, text=True, timeout=120)
        for _ in range(2)
    ]
    plan = json.loads(offline_runs[0].stdout) if offline_runs[0].returncode == 0 else {}
    check("repeatable_binding", all(run.returncode == 0 for run in offline_runs)
          and offline_runs[0].stdout == offline_runs[1].stdout,
          {"identical": offline_runs[0].stdout == offline_runs[1].stdout})
    check("write_contract", plan.get("write_order") == WRITE_ORDER
          and plan.get("write_count") == 12
          and plan.get("auxiliary_resets") == 0
          and plan.get("whole_user_erase") is False
          and plan.get("format_user_before_flash") is False
          and plan.get("format_skippable_partitions") is False
          and plan.get("protected_range_overlaps") == 0
          and plan.get("preloader_target") == "EMMC_BOOT_1-last",
          {key: plan.get(key) for key in ("write_order", "write_count",
           "auxiliary_resets", "whole_user_erase", "protected_range_overlaps")})
    check("offline_state", plan.get("execution_enabled") is False
          and plan.get("device_accessed") is False
          and plan.get("signed_app_verified") is True,
          {"execution_enabled": plan.get("execution_enabled"),
           "device_accessed": plan.get("device_accessed")})

    execution = load_wrapper()
    wrapper_runs = [
        subprocess.run([str(PYTHON), "-B", str(WRAPPER), "--offline"],
                       capture_output=True, text=True, timeout=120)
        for _ in range(2)
    ]
    wrapper_plan = (json.loads(wrapper_runs[0].stdout)
                    if wrapper_runs[0].returncode == 0 else {})
    check("repeatable_wrapper", all(run.returncode == 0 for run in wrapper_runs)
          and wrapper_runs[0].stdout == wrapper_runs[1].stdout
          and wrapper_plan.get("package_sha256") == PACKAGE_SHA
          and wrapper_plan.get("physical_execution_started") is False,
          {"identical": wrapper_runs[0].stdout == wrapper_runs[1].stdout,
           "physical_execution_started": wrapper_plan.get("physical_execution_started")})

    rejected = []
    for args, phrase in (
        (["--execute"], "approval token required"),
        (["--execute", "--approval-token", "wrong"], "approval token required"),
        (["--offline", "--approval-token", execution.APPROVAL_TOKEN],
         "invalid in offline"),
    ):
        run = subprocess.run([str(PYTHON), "-B", str(WRAPPER), *args],
                             capture_output=True, text=True, timeout=30)
        rejected.append(run.returncode != 0
                        and phrase in (run.stdout + run.stderr).lower())
    check("unapproved_paths_rejected", all(rejected), rejected)

    real_execute = execution.binding.writer.run_execute
    real_plan = execution.binding.offline_plan
    calls = {"count": 0}

    def fake_execute() -> int:
        calls["count"] += 1
        return 73

    try:
        execution.binding.writer.run_execute = fake_execute
        execution.binding.offline_plan = lambda: dict(wrapper_plan)
        result = execution.execute(execution.APPROVAL_TOKEN)
        check("approved_path_mock", result == 73 and calls["count"] == 1,
              {"result": result, "calls": calls["count"],
               "real_writer_called": False})
    finally:
        execution.binding.writer.run_execute = real_execute
        execution.binding.offline_plan = real_plan

    launcher = LAUNCHER.read_text()
    syntax = subprocess.run(["/bin/zsh", "-n", str(LAUNCHER)],
                            capture_output=True, text=True)
    check("launcher_guards", syntax.returncode == 0
          and WRAPPER_SHA in launcher and PACKAGE_SHA in launcher
          and "Type FLASH BOOT V3" in launcher
          and launcher.index('"$PYTHON" -B "$SCRIPT" --offline')
              < launcher.index("Arm the guarded boot-v3 writer?")
              < launcher.index("Type FLASH BOOT V3")
              < launcher.index('"$PYTHON" -B "$SCRIPT" --execute')
          and "Another updater or writer process is already running" in launcher
          and "A MediaTek USB device is already attached" in launcher,
          {"syntax": syntax.returncode, "two_confirmations": True})

    report = {
        "candidate": "Beta 2 boot-feedback v3 guarded writer support",
        "result": "PASS",
        "checks_passed": len(checks),
        "checks": checks,
        "physical_execution_started": False,
        "device_accessed": False,
        "package_sha256": PACKAGE_SHA,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "result", "checks_passed", "package_sha256",
        "physical_execution_started", "device_accessed")}, indent=2))


if __name__ == "__main__":
    main()
