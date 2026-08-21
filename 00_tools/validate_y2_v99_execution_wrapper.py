#!/usr/bin/env python3
"""Offline gate for the execution-capable V99 wrapper and launcher."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def find_toolchains() -> Path:
    """Resolve the shared toolchains beside either a repo or its worktree parent."""
    candidates = (
        ROOT.parent / "y2-rbox-toolchains",
        ROOT.parents[1] / "y2-rbox-toolchains",
    )
    return next((path for path in candidates if path.is_dir()), candidates[0])


TOOLS = find_toolchains()
WRAPPER = TOOLS / "run_y2_v99_guarded_flash.py"
LAUNCHER = TOOLS / "Launch Y2 V99 Guarded Flash.command"
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
BINDING_VALIDATOR = ROOT / "00_tools/validate_y2_v99_guarded_writer.py"
WRAPPER_SHA = "59632d814edc4ac73570615be2d991c84b9bdf7a72998d3790992a8d33d46899"
LAUNCHER_SHA = "288b536080963cd196372ae841a93c2a7a628a4b7985b525911e72aff20c1598"
PACKAGE_SHA = "259cfe66b178b90c405bf2408c4cec92a90bde8c6014e66e39139e27be59eb81"
LOG_DIR = ROOT / "Progress logs/v99-execution-wrapper-offline-validation"
REPORT_DIR = ROOT / "build-intermediates/y2-v99-execution-wrapper"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_wrapper():
    spec = importlib.util.spec_from_file_location("v99_execution", WRAPPER)
    if spec is None or spec.loader is None:
        raise RuntimeError(WRAPPER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    checks = {}
    def check(name, passed, detail): checks[name] = {"passed": bool(passed), "detail": detail}

    gate = subprocess.run(["python3", str(BINDING_VALIDATOR)], capture_output=True,
                          text=True, timeout=180)
    check("binding_gate", gate.returncode == 0 and '"passed": 7' in gate.stdout,
          gate.stdout.strip())
    execution = load_wrapper()
    check("hash_pins", sha(WRAPPER) == WRAPPER_SHA and sha(LAUNCHER) == LAUNCHER_SHA
          and execution.LOCKED_PACKAGE_SHA256 == PACKAGE_SHA,
          {"wrapper": sha(WRAPPER), "launcher": sha(LAUNCHER)})

    runs = [subprocess.run([str(PYTHON), "-B", str(WRAPPER), "--offline"],
                           capture_output=True, text=True, timeout=120) for _ in range(2)]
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
                         (["--execute", "--approval-token", "wrong"], "approval token required"),
                         (["--offline", "--approval-token", execution.APPROVAL_TOKEN], "invalid in offline")):
        run = subprocess.run([str(PYTHON), "-B", str(WRAPPER), *args],
                             capture_output=True, text=True, timeout=30)
        rejected.append(run.returncode != 0 and phrase in (run.stdout + run.stderr).lower())
    check("unapproved_paths_rejected", all(rejected), rejected)

    real_run, real_plan = execution.binding.writer.run_execute, execution.binding.offline_plan
    calls = {"count": 0}
    def fake(): calls["count"] += 1; return 73
    try:
        execution.binding.writer.run_execute = fake
        execution.binding.offline_plan = lambda: dict(plan)
        result = execution.execute(execution.APPROVAL_TOKEN)
        check("approved_path_mock", result == 73 and calls["count"] == 1,
              {"return": result, "calls": calls["count"], "real_writer_called": False})
    finally:
        execution.binding.writer.run_execute, execution.binding.offline_plan = real_run, real_plan

    launcher = LAUNCHER.read_text()
    syntax = subprocess.run(["/bin/zsh", "-n", str(LAUNCHER)], capture_output=True, text=True)
    check("launcher_guards", syntax.returncode == 0 and WRAPPER_SHA in launcher
          and PACKAGE_SHA in launcher and "Type FLASH V99" in launcher
          and launcher.index('"$PYTHON" -B "$SCRIPT" --offline')
              < launcher.index("Arm the guarded V99 writer?")
              < launcher.index("Type FLASH V99")
              < launcher.index('"$PYTHON" -B "$SCRIPT" --execute')
          and "Another updater or writer process is already running" in launcher
          and "A MediaTek USB device is already attached" in launcher,
          {"syntax": syntax.returncode, "two_confirmations": True})

    processes = subprocess.run(["pgrep", "-fl",
        "InnioasisUpdater|SP.?Flash|flash_tool|run_y2_v(88|96|97|98|99).*flash"],
        capture_output=True, text=True)
    usb = execution.binding.writer.mtk_usb_present()
    check("no_execution_or_device", processes.returncode != 0 and not usb,
          {"processes": processes.stdout.strip(), "mediatek_usb": usb,
           "physical_execution_started": False, "device_accessed": False})

    passed = sum(item["passed"] for item in checks.values())
    report = {"candidate": "V99 guarded execution wrapper and launcher",
              "status": "offline-pass-explicit-physical-approval-required"
              if passed == len(checks) else "fail", "passed": passed,
              "total": len(checks), "physical_execution_started": False,
              "device_accessed": False, "package_sha256": PACKAGE_SHA, "checks": checks}
    text = json.dumps(report, indent=2) + "\n"
    (REPORT_DIR / "offline-preflight.json").write_text(text)
    (LOG_DIR / "validation.json").write_text(text)
    (LOG_DIR / "validation-summary.txt").write_text(
        f"V99 execution-wrapper offline validation: {passed}/{len(checks)} passed\n")
    print(json.dumps({key: report[key] for key in ("status", "passed", "total",
          "physical_execution_started", "device_accessed")}, indent=2))
    if passed != len(checks): raise SystemExit(1)


if __name__ == "__main__": main()
