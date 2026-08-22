#!/usr/bin/env python3
"""Offline safety validation for the P12 volume long-press V2 writer binding."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def find_toolchains() -> Path:
    candidates = (ROOT.parent / "y2-rbox-toolchains",
                  ROOT.parents[1] / "y2-rbox-toolchains")
    return next((path for path in candidates if path.is_dir()), candidates[0])


TOOLS = find_toolchains()
BINDING = (ROOT / "00_tools"
           / "run_y2_beta2_p12_volume_longpress_v2_guarded_writer_offline.py")
PACKAGE = (ROOT / "build-intermediates"
           / "beta2-p12-volume-longpress-v2-p11-base-test.zip")
MANIFEST = (ROOT / "config"
            / "y2-beta2-p12-volume-longpress-v2-guarded-writer-package-manifest.json")
BINARY = (ROOT / "build-intermediates"
          / "beta2-p12-volume-longpress-v2-p11-base-focused-validation.json")
WRITER = TOOLS / "run_y2_v88_gate_c_flash.py"
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
REPORT = (ROOT / "build-intermediates"
          / "beta2-p12-volume-longpress-v2-guarded-writer.json")
PACKAGE_SHA = "d0cfa784ca4b24d67fee5e9bb8d65e9c111db40d0284b2bac3f378e5b2ddfe42"
MANIFEST_SHA = "92f1b2e7d7bd5d3279f4eb101848a841af5cb37a099c5f4eca7799784b95fdac"
BINDING_SHA = "bd62e354bd0e7d677884fc16027fc3e7437b4a6fdf9cf010677a5a5f348f32a5"
WRITER_SHA = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
ORDER = ["MBR", "EBR1", "UBOOT", "BOOTIMG", "RECOVERY", "SEC_RO",
         "LOGO", "EBR2", "ANDROID", "CACHE", "USRDATA", "PRELOADER"]


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_binding():
    spec = importlib.util.spec_from_file_location("p12_v2_binding", BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    binary = json.loads(BINARY.read_text(encoding="utf-8"))
    check("binary_gate", binary.get("all_passed") is True
          and binary.get("passed") == 10
          and binary.get("package_sha256", "").lower() == PACKAGE_SHA,
          {"passed": binary.get("passed"), "sha256": binary.get("package_sha256")})
    binding = load_binding()
    check("binding_constants", sha(BINDING) == BINDING_SHA
          and binding.LOCKED_PACKAGE_SHA256 == PACKAGE_SHA
          and binding.LOCKED_MANIFEST_SHA256 == MANIFEST_SHA
          and binding.SOURCE_WRITER_SHA256 == WRITER_SHA and sha(WRITER) == WRITER_SHA,
          {"binding_sha256": sha(BINDING), "writer_sha256": sha(WRITER)})

    with zipfile.ZipFile(PACKAGE) as archive:
        members = [{"name": item.filename, "size": item.file_size,
                    "sha256": hashlib.sha256(archive.read(item)).hexdigest()}
                   for item in archive.infolist()]
    expected = {"output": {"sha256": PACKAGE_SHA, "member_count": len(members)},
                "members": members}
    check("package_manifest", sha(PACKAGE) == PACKAGE_SHA
          and sha(MANIFEST) == MANIFEST_SHA
          and json.loads(MANIFEST.read_text(encoding="utf-8")) == expected,
          {"package_sha256": sha(PACKAGE), "manifest_sha256": sha(MANIFEST),
           "members": len(members)})

    runs = [subprocess.run([str(PYTHON), "-B", str(BINDING), "--offline"],
                           capture_output=True, text=True, timeout=180)
            for _ in range(2)]
    plan = json.loads(runs[0].stdout) if runs[0].returncode == 0 else {}
    check("repeatable_preflight", all(run.returncode == 0 for run in runs)
          and runs[0].stdout == runs[1].stdout,
          {"identical": runs[0].stdout == runs[1].stdout})
    check("write_contract", plan.get("write_order") == ORDER
          and plan.get("write_count") == 12 and plan.get("auxiliary_resets") == 0
          and plan.get("whole_user_erase") is False
          and plan.get("format_user_before_flash") is False
          and plan.get("format_skippable_partitions") is False
          and plan.get("protected_range_overlaps") == 0
          and plan.get("preloader_target") == "EMMC_BOOT_1-last",
          {key: plan.get(key) for key in ("write_order", "write_count",
           "auxiliary_resets", "whole_user_erase", "protected_range_overlaps")})
    check("offline_state", plan.get("execution_enabled") is False
          and plan.get("device_accessed") is False
          and plan.get("signed_app_verified") is True
          and plan.get("next_authority_required") == "separate explicit physical approval",
          {"execution_enabled": plan.get("execution_enabled"),
           "device_accessed": plan.get("device_accessed")})

    wrong = subprocess.run([str(PYTHON), "-B", str(BINDING)],
                           capture_output=True, text=True, timeout=30)
    parse = subprocess.run([str(PYTHON), "-m", "py_compile", str(BINDING),
                            str(Path(__file__))], capture_output=True, text=True)
    check("cli_and_parse_guards", wrong.returncode != 0
          and "required" in wrong.stderr.lower() and parse.returncode == 0,
          {"wrong_mode_returncode": wrong.returncode, "parse": parse.stderr})

    passed = sum(item["passed"] for item in checks.values())
    report = {
        "candidate": "P12 volume long-press V2 guarded writer binding",
        "status": "offline-pass-explicit-physical-approval-required"
            if passed == len(checks) else "fail",
        "passed": passed, "total": len(checks),
        "physical_execution_started": False, "device_accessed": False,
        "package_sha256": PACKAGE_SHA, "offline_plan": plan, "checks": checks,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in
                      ("status", "passed", "total", "package_sha256",
                       "physical_execution_started", "device_accessed")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
