#!/usr/bin/env python3
"""Offline validation for the execution-capable V96 writer wrapper/launcher."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLCHAINS = ROOT.parent / "y2-rbox-toolchains"
WRAPPER = TOOLCHAINS / "run_y2_v96_guarded_flash.py"
WRAPPER_SHA256 = (
    "f79df24647894627d17fb20432acde4eb7a4bb124ca1691f1734f0a48bd9d09f"
)
LAUNCHER = TOOLCHAINS / "Launch Y2 V96 Guarded Flash.command"
LAUNCHER_SHA256 = (
    "06fdf62c5118443da2fbbac304b00de2fc22bd19b3ae076388ce747468842677"
)
BINDING_VALIDATOR = ROOT / "00_tools" / "validate_y2_v96_guarded_writer.py"
REPORT_DIR = ROOT / "build-intermediates" / "y2-v96-execution-wrapper"
LOG_DIR = ROOT / "Progress logs" / "v96-execution-wrapper-offline-validation"
DEDICATED_PYTHON = TOOLCHAINS / "innioasis-readback-venv" / "bin" / "python"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


execution = load("y2_v96_execution_wrapper", WRAPPER)


def expect_execution_guard(callable_object, contains: str) -> str:
    try:
        callable_object()
    except execution.V96ExecutionGuardError as exc:
        message = str(exc)
        if contains not in message:
            raise AssertionError(
                f"execution guard did not contain {contains!r}: {message}")
        return message
    raise AssertionError(
        f"expected V96ExecutionGuardError containing {contains!r}")


def main() -> None:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    binding_gate = subprocess.run(
        ["python3", str(BINDING_VALIDATOR)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    check(
        "offline_binding_gate",
        binding_gate.returncode == 0
        and '"passed": 10' in binding_gate.stdout
        and '"execution_enabled": false' in binding_gate.stdout,
        binding_gate.stdout.strip(),
    )

    check(
        "execution_artifacts_hash_pinned",
        sha256(WRAPPER) == WRAPPER_SHA256
        and sha256(LAUNCHER) == LAUNCHER_SHA256
        and execution.OFFLINE_BINDING_SHA256
        == execution.binding.sha256_file(execution.OFFLINE_BINDING)
        and execution.LOCKED_PACKAGE_SHA256
        == execution.binding.V96_PACKAGE_SHA256
        and execution.LOCKED_MANIFEST_SHA256
        == execution.binding.V96_MANIFEST_SHA256,
        {
            "wrapper_sha256": sha256(WRAPPER),
            "launcher_sha256": sha256(LAUNCHER),
            "binding_sha256": execution.OFFLINE_BINDING_SHA256,
            "package_sha256": execution.LOCKED_PACKAGE_SHA256,
        },
    )

    wrapper_source = WRAPPER.read_text(encoding="utf-8")
    approval_index = wrapper_source.index(
        "if approval_token != APPROVAL_TOKEN:")
    plan_index = wrapper_source.index("validated_plan()", approval_index)
    execute_index = wrapper_source.index(
        "return binding.writer.run_execute()", plan_index)
    check(
        "wrapper_orders_approval_plan_then_writer",
        approval_index < plan_index < execute_index
        and wrapper_source.count("binding.writer.run_execute()") == 1
        and "FlashWorker(" not in wrapper_source
        and "subprocess" not in wrapper_source,
        "approval token -> complete validated plan -> exact in-process writer",
    )

    offline_runs = [
        subprocess.run(
            [str(DEDICATED_PYTHON), "-B", str(WRAPPER), "--offline"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        for _ in range(2)
    ]
    plans = [
        json.loads(result.stdout) if result.returncode == 0 else {}
        for result in offline_runs
    ]
    plan = plans[0]
    check(
        "repeated_execution_wrapper_offline_preflight",
        all(result.returncode == 0 for result in offline_runs)
        and offline_runs[0].stdout == offline_runs[1].stdout
        and plan.get("package_sha256") == execution.LOCKED_PACKAGE_SHA256
        and plan.get("write_count") == 12
        and plan.get("auxiliary_resets") == 0
        and plan.get("whole_user_erase") is False
        and plan.get("protected_range_overlaps") == 0
        and plan.get("signed_app_verified") is True
        and plan.get("physical_execution_started") is False,
        {
            "identical": offline_runs[0].stdout == offline_runs[1].stdout,
            "normalized_sha256": hashlib.sha256(
                offline_runs[0].stdout.encode("utf-8")).hexdigest(),
            "physical_execution_started": plan.get("physical_execution_started"),
        },
    )

    rejected: dict[str, object] = {}
    for name, arguments, expected in (
        ("missing_token", ["--execute"], "approval token required"),
        (
            "wrong_token",
            ["--execute", "--approval-token", "wrong"],
            "approval token required",
        ),
        (
            "offline_token",
            ["--offline", "--approval-token", execution.APPROVAL_TOKEN],
            "invalid in offline mode",
        ),
    ):
        result = subprocess.run(
            [str(DEDICATED_PYTHON), "-B", str(WRAPPER), *arguments],
            capture_output=True,
            text=True,
            timeout=30,
        )
        rejected[name] = {
            "returncode": result.returncode,
            "output": (result.stdout + result.stderr).strip(),
            "passed": result.returncode != 0
            and expected in (result.stdout + result.stderr).lower(),
        }
    check(
        "execution_cli_rejects_unapproved_paths",
        all(item["passed"] for item in rejected.values()),
        rejected,
    )

    actual_run_execute = execution.binding.writer.run_execute
    actual_offline_plan = execution.binding.offline_plan
    delegation = {"calls": 0}

    def fake_run_execute() -> int:
        delegation["calls"] += 1
        return 73

    try:
        execution.binding.writer.run_execute = fake_run_execute
        execution.binding.offline_plan = lambda: dict(plan)
        result = execution.execute(execution.APPROVAL_TOKEN)
        check(
            "approved_path_mock_delegates_once",
            result == 73 and delegation["calls"] == 1,
            {
                "mock_return": result,
                "mock_calls": delegation["calls"],
                "real_writer_called": False,
            },
        )

        drifted_plan = dict(plan)
        drifted_plan["auxiliary_resets"] = 1
        execution.binding.offline_plan = lambda: drifted_plan
        before = delegation["calls"]
        drift_message = expect_execution_guard(
            lambda: execution.execute(execution.APPROVAL_TOKEN),
            "guarded plan drifted",
        )
        check(
            "approved_path_still_rejects_plan_drift",
            delegation["calls"] == before,
            {
                "guard": drift_message,
                "mock_calls_before": before,
                "mock_calls_after": delegation["calls"],
            },
        )
    finally:
        execution.binding.writer.run_execute = actual_run_execute
        execution.binding.offline_plan = actual_offline_plan

    launcher = LAUNCHER.read_text(encoding="utf-8")
    launcher_offline = launcher.index('"$PYTHON" -B "$SCRIPT" --offline')
    launcher_prompt = launcher.index("Arm the guarded V96 writer?")
    launcher_phrase = launcher.index("Type FLASH V96")
    launcher_execute = launcher.index(
        '"$PYTHON" -B "$SCRIPT" --execute --approval-token')
    launcher_syntax = subprocess.run(
        ["/bin/zsh", "-n", str(LAUNCHER)],
        capture_output=True,
        text=True,
    )
    check(
        "launcher_is_pinned_and_fail_closed",
        launcher_syntax.returncode == 0
        and WRAPPER_SHA256 in launcher
        and execution.LOCKED_PACKAGE_SHA256 in launcher
        and execution.APPROVAL_TOKEN in launcher
        and launcher_offline < launcher_prompt < launcher_phrase < launcher_execute
        and "Another updater or writer process is already running" in launcher
        and "A MediaTek USB device is already attached" in launcher
        and "open -a" not in launcher
        and "format-download" not in launcher,
        {
            "syntax": launcher_syntax.returncode,
            "offline_before_prompt": launcher_offline < launcher_prompt,
            "two_confirmations_before_execute": (
                launcher_prompt < launcher_phrase < launcher_execute),
        },
    )

    processes = subprocess.run(
        [
            "pgrep", "-fl",
            "InnioasisUpdater|SP.?Flash|flash_tool|run_y2_v96.*flash",
        ],
        capture_output=True,
        text=True,
    )
    usb_present = execution.binding.writer.mtk_usb_present()
    check(
        "no_real_execution_or_device_access",
        processes.returncode != 0 and not usb_present,
        {
            "matching_processes": processes.stdout.strip(),
            "mediatek_usb_present": usb_present,
            "real_writer_called": False,
            "updater_called": False,
            "device_accessed": False,
        },
    )

    parse = subprocess.run(
        ["python3", "-m", "py_compile", str(WRAPPER), str(Path(__file__))],
        capture_output=True,
        text=True,
    )
    check("execution_tools_parse", parse.returncode == 0, parse.stderr)

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "candidate": "V96 guarded execution wrapper and launcher",
        "status": "offline-pass-explicit-physical-approval-required"
        if passed == total else "fail",
        "passed": passed,
        "total": total,
        "execution_capable": True,
        "physical_execution_started": False,
        "device_accessed": False,
        "package_sha256": execution.LOCKED_PACKAGE_SHA256,
        "binding_sha256": execution.OFFLINE_BINDING_SHA256,
        "wrapper_sha256": WRAPPER_SHA256,
        "launcher_sha256": LAUNCHER_SHA256,
        "offline_plan": plan,
        "checks": checks,
    }
    report_text = json.dumps(report, indent=2) + "\n"
    (REPORT_DIR / "offline-preflight.json").write_text(
        report_text, encoding="utf-8")
    (LOG_DIR / "validation.json").write_text(report_text, encoding="utf-8")
    summary = [
        "# V96 Execution-Wrapper Offline Validation",
        "",
        f"Result: **{passed}/{total} checks passed**",
        f"Status: `{report['status']}`",
        f"Wrapper SHA-256: `{WRAPPER_SHA256.upper()}`",
        f"Launcher SHA-256: `{LAUNCHER_SHA256.upper()}`",
        "Physical execution started: `false`",
        "Device accessed: `false`",
        "",
    ]
    for name, item in checks.items():
        mark = "x" if item["passed"] else " "
        summary.append(f"- [{mark}] `{name}`: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(summary) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "passed": passed,
        "total": total,
        "execution_capable": True,
        "physical_execution_started": False,
        "device_accessed": False,
        "wrapper_sha256": WRAPPER_SHA256,
        "launcher_sha256": LAUNCHER_SHA256,
        "report": str(REPORT_DIR / "offline-preflight.json"),
    }, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
