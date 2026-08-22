#!/usr/bin/env python3
"""Offline gate for the P11 PictureFlow V7 execution wrapper."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def find_toolchains() -> Path:
    candidates = (ROOT.parent / "y2-rbox-toolchains",
                  ROOT.parents[1] / "y2-rbox-toolchains")
    return next((path for path in candidates if path.is_dir()), candidates[0])


TOOLS = find_toolchains()
WRAPPER = (ROOT / "00_tools"
           / "run_y2_beta2_p11_pictureflow_v7_guarded_flash.py")
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
BINDING_VALIDATOR = (ROOT / "00_tools"
                     / "validate_y2_beta2_p11_pictureflow_v7_guarded_writer.py")
EXPECTED_WRAPPER_SHA = "0ae5b6007dd9c94a76bcf360c660ea8fadd335154f3ed2cd2a0e67379593aada"
PACKAGE_SHA = "f623edad471b2014800ccc1ffa4a38f6bfff281bf6404cb0e81306d08494d1b3"
REPORT = (ROOT / "build-intermediates"
          / "beta2-p11-pictureflow-v7-execution-validation.json")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_wrapper():
    spec = importlib.util.spec_from_file_location("p11_v7_execution", WRAPPER)
    if spec is None or spec.loader is None:
        raise RuntimeError(WRAPPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    gate = subprocess.run([str(PYTHON), "-B", str(BINDING_VALIDATOR)],
                          capture_output=True, text=True, timeout=240)
    check("binding_gate", gate.returncode == 0 and '"passed": 7' in gate.stdout,
          gate.stdout.strip())
    execution = load_wrapper()
    check("hash_pins", sha(WRAPPER) == EXPECTED_WRAPPER_SHA
          and execution.binding.LOCKED_PACKAGE_SHA256 == PACKAGE_SHA,
          {"wrapper": sha(WRAPPER),
           "package": execution.binding.LOCKED_PACKAGE_SHA256})

    runs = [subprocess.run([str(PYTHON), "-B", str(WRAPPER), "--offline"],
                           capture_output=True, text=True, timeout=180)
            for _ in range(2)]
    plan = json.loads(runs[0].stdout) if runs[0].returncode == 0 else {}
    check("repeatable_offline", all(run.returncode == 0 for run in runs)
          and runs[0].stdout == runs[1].stdout
          and plan.get("package_sha256") == PACKAGE_SHA
          and plan.get("write_count") == 12 and plan.get("auxiliary_resets") == 0
          and plan.get("physical_execution_started") is False,
          {"identical": runs[0].stdout == runs[1].stdout,
           "physical_execution_started": plan.get("physical_execution_started")})

    rejected = []
    for args, phrase in ((["--execute"], "approval token required"),
                         (["--execute", "--approval-token", "wrong"],
                          "approval token required"),
                         (["--offline", "--approval-token", execution.APPROVAL_TOKEN],
                          "invalid in offline")):
        run = subprocess.run([str(PYTHON), "-B", str(WRAPPER), *args],
                             capture_output=True, text=True, timeout=30)
        rejected.append(run.returncode != 0
                        and phrase in (run.stdout + run.stderr).lower())
    check("unapproved_paths_rejected", all(rejected), rejected)

    real_run = execution.binding.writer.run_execute
    real_plan = execution.binding.offline_plan
    calls = {"count": 0}

    def fake() -> int:
        calls["count"] += 1
        return 73

    try:
        execution.binding.writer.run_execute = fake
        execution.binding.offline_plan = lambda: dict(plan)
        result = execution.execute(execution.APPROVAL_TOKEN)
        check("approved_path_mock", result == 73 and calls["count"] == 1,
              {"return": result, "calls": calls["count"],
               "real_writer_called": False})
    finally:
        execution.binding.writer.run_execute = real_run
        execution.binding.offline_plan = real_plan

    parse = subprocess.run([str(PYTHON), "-m", "py_compile", str(WRAPPER),
                            str(Path(__file__))], capture_output=True, text=True)
    check("wrapper_contract", parse.returncode == 0
          and "Y2-P11-PICTUREFLOW-V7-F623EDAD" in WRAPPER.read_text()
          and "--approval-token" in WRAPPER.read_text(),
          {"parse": parse.returncode, "approval_gated": True})

    processes = subprocess.run([
        "pgrep", "-fl", "InnioasisUpdater|SP.?Flash|flash_tool|run_y2_.*flash.*--execute"
    ], capture_output=True, text=True)
    usb = execution.binding.writer.mtk_usb_present()
    check("no_execution_or_device", processes.returncode != 0 and not usb,
          {"processes": processes.stdout.strip(), "mediatek_usb": usb,
           "physical_execution_started": False, "device_accessed": False})

    passed = sum(item["passed"] for item in checks.values())
    report = {
        "candidate": "P11 PictureFlow V7 guarded execution wrapper",
        "status": "offline-pass-explicit-physical-approval-required"
            if passed == len(checks) else "fail",
        "passed": passed, "total": len(checks),
        "physical_execution_started": False, "device_accessed": False,
        "package_sha256": PACKAGE_SHA, "checks": checks,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in
                      ("status", "passed", "total",
                       "physical_execution_started", "device_accessed")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
