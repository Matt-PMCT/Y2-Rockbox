#!/usr/bin/env python3
"""Offline safety validation for the P14 V1 writer binding."""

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
           / "run_y2_beta2_p14_boot_presentation_v1_guarded_writer_offline.py")
FLASH = ROOT / "00_tools/run_y2_beta2_p14_boot_presentation_v1_guarded_flash.py"
PACKAGE = (ROOT / "build-intermediates"
           / "beta2-p14-boot-presentation-v1-p12-base-test.zip")
MANIFEST = (ROOT / "config"
            / "y2-beta2-p14-boot-presentation-v1-guarded-writer-package-manifest.json")
BINARY = (ROOT / "build-intermediates"
          / "beta2-p14-boot-presentation-v1-p12-base-focused-validation.json")
WRITER = TOOLS / "run_y2_v88_gate_c_flash.py"
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
REPORT = (ROOT / "build-intermediates"
          / "beta2-p14-boot-presentation-v1-guarded-writer.json")
PACKAGE_SHA = "ec9c96eb9f144d3a8c19e3d65dfeb8ce0cdd8b5726684e7be3faf4096e6d7cfc"
MANIFEST_SHA = "57ba9ef0484865d92953677bf63b8a286821bd367e7ac9b44a38d567de10a957"
BINDING_SHA = "f0b10c67e962e685c28bada681b9a38a93a8234cf57749c593c4c0609d899c52"
WRITER_SHA = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
APK_SHA = "efcdcb2ac122fe8f348d473670a83ddc1db544643fe8983904c696c859a2ff16"
ORDER = ["MBR", "EBR1", "UBOOT", "BOOTIMG", "RECOVERY", "SEC_RO",
         "LOGO", "EBR2", "ANDROID", "CACHE", "USRDATA", "PRELOADER"]


def sha(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_binding():
    spec = importlib.util.spec_from_file_location("p14_v1_binding", BINDING)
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
          and binary.get("passed") == 29 and binary.get("total") == 29
          and binary.get("package_sha256", "").lower() == PACKAGE_SHA
          and binary.get("apk_sha256", "").lower() == APK_SHA,
          {"passed": binary.get("passed"),
           "package": binary.get("package_sha256"),
           "apk": binary.get("apk_sha256")})

    binding = load_binding()
    check("binding_constants", sha(BINDING) == BINDING_SHA
          and binding.LOCKED_PACKAGE_SHA256 == PACKAGE_SHA
          and binding.LOCKED_MANIFEST_SHA256 == MANIFEST_SHA
          and binding.SOURCE_WRITER_SHA256 == WRITER_SHA
          and sha(WRITER) == WRITER_SHA,
          {"binding": sha(BINDING), "writer": sha(WRITER)})

    with zipfile.ZipFile(PACKAGE) as archive:
        members = [{"name": item.filename, "size": item.file_size,
                    "sha256": hashlib.sha256(archive.read(item)).hexdigest()}
                   for item in archive.infolist()]
    expected = {"output": {"sha256": PACKAGE_SHA,
                           "member_count": len(members)}, "members": members}
    check("package_manifest", sha(PACKAGE) == PACKAGE_SHA
          and sha(MANIFEST) == MANIFEST_SHA
          and json.loads(MANIFEST.read_text(encoding="utf-8")) == expected,
          {"package": sha(PACKAGE), "manifest": sha(MANIFEST),
           "members": len(members)})

    runs = [subprocess.run(
        [str(PYTHON), "-B", str(BINDING), "--offline"],
        text=True, capture_output=True, timeout=180) for _ in range(2)]
    plan = json.loads(runs[0].stdout) if runs[0].returncode == 0 else {}
    check("repeatable_preflight", all(run.returncode == 0 for run in runs)
          and runs[0].stdout == runs[1].stdout,
          {"identical": runs[0].stdout == runs[1].stdout})
    check("write_contract", plan.get("write_order") == ORDER
          and plan.get("write_count") == 12
          and plan.get("auxiliary_resets") == 0
          and plan.get("whole_user_erase") is False
          and plan.get("format_user_before_flash") is False
          and plan.get("format_skippable_partitions") is False
          and plan.get("protected_range_overlaps") == 0
          and plan.get("preloader_target") == "EMMC_BOOT_1-last",
          {key: plan.get(key) for key in (
              "write_order", "write_count", "whole_user_erase",
              "protected_range_overlaps", "preloader_target")})
    check("offline_state_and_p14_presentation_proof",
          plan.get("execution_enabled") is False
          and plan.get("device_accessed") is False
          and plan.get("signed_app_verified") is True
          and plan.get("apk_system_native_library_identical") is True
          and plan.get("one_second_native_title_handoff_verified") is True
          and plan.get("authenticated_boot_id_title_gate_verified") is True
          and plan.get("stock_route_isolation_verified") is True
          and plan.get("first_haptic_hardware_partitions_retained") is True
          and plan.get("two_builds_byte_identical") is True
          and plan.get("focused_validation") == "29/29",
          {key: plan.get(key) for key in (
              "execution_enabled", "device_accessed", "signed_app_verified",
              "apk_system_native_library_identical",
              "one_second_native_title_handoff_verified",
              "authenticated_boot_id_title_gate_verified",
              "stock_route_isolation_verified",
              "first_haptic_hardware_partitions_retained",
              "two_builds_byte_identical", "focused_validation")})

    wrong = subprocess.run([str(PYTHON), "-B", str(FLASH), "--execute",
                            "--approval-token", "wrong"],
                           text=True, capture_output=True, timeout=30)
    parse = subprocess.run([str(PYTHON), "-m", "py_compile", str(BINDING),
                            str(FLASH), str(Path(__file__))],
                           text=True, capture_output=True)
    check("cli_and_parse_guards", wrong.returncode != 0
          and "approval token required" in wrong.stdout
          and parse.returncode == 0,
          {"wrong_token_returncode": wrong.returncode,
           "parse_error": parse.stderr})

    passed = sum(bool(item["passed"]) for item in checks.values())
    report = {
        "candidate": "P14 boot presentation V1 guarded writer binding",
        "status": "offline-pass-hash-bound" if passed == len(checks) else "fail",
        "passed": passed, "total": len(checks),
        "physical_execution_started": False, "device_accessed": False,
        "package_sha256": PACKAGE_SHA, "offline_plan": plan,
        "checks": checks,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "status", "passed", "total", "package_sha256",
        "physical_execution_started", "device_accessed")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
