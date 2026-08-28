#!/usr/bin/env python3
"""Offline safety validation for the P14 V4 guarded-writer binding."""

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS = next((path for path in (
    ROOT.parent / "y2-rbox-toolchains",
    ROOT.parents[1] / "y2-rbox-toolchains") if path.is_dir()),
    ROOT.parent / "y2-rbox-toolchains")
BINDING = (ROOT / "00_tools"
           / "run_y2_beta2_p14_boot_presentation_v4_guarded_writer_offline.py")
FLASH = ROOT / "00_tools/run_y2_beta2_p14_boot_presentation_v4_guarded_flash.py"
PACKAGE = (ROOT / "build-intermediates"
           / "beta2-p14-boot-presentation-v4-p12-base-test.zip")
MANIFEST = (ROOT / "config"
            / "y2-beta2-p14-boot-presentation-v4-guarded-writer-package-manifest.json")
BINARY = (ROOT / "build-intermediates"
          / "beta2-p14-boot-presentation-v4-p12-base-focused-validation.json")
PYTHON = TOOLS / "innioasis-readback-venv/bin/python"
REPORT = (ROOT / "build-intermediates"
          / "beta2-p14-boot-presentation-v4-guarded-writer.json")
PACKAGE_SHA = "adfe9551b2224d65ceb7eadf6bafc70a4274dc700f96d455546ec43ef1b2c345"
MANIFEST_SHA = "f7599f991c6d2d3ed143dbdb6472118a650ba76230e2f0b123dde2c422054c68"
APK_SHA = "bb393731e6209f11f995f8d8870bde43a5e5631ecc554ac85a71b684d4e3794b"
ORDER = ["MBR", "EBR1", "UBOOT", "BOOTIMG", "RECOVERY", "SEC_RO",
         "LOGO", "EBR2", "ANDROID", "CACHE", "USRDATA", "PRELOADER"]


def sha(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def load_binding():
    spec = importlib.util.spec_from_file_location("p14_v4_writer", BINDING)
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
          and binary.get("passed") == 26 and binary.get("total") == 26
          and binary.get("package_sha256", "").lower() == PACKAGE_SHA
          and binary.get("apk_sha256", "").lower() == APK_SHA,
          {"focused": f"{binary.get('passed')}/{binary.get('total')}",
           "package": binary.get("package_sha256"),
           "apk": binary.get("apk_sha256")})

    binding = load_binding()
    check("binding_constants",
          binding.PACKAGE_SHA == PACKAGE_SHA
          and binding.MANIFEST_SHA == MANIFEST_SHA
          and binding.writer.LOCKED_PACKAGE_SHA256 == PACKAGE_SHA
          and binding.writer.LOCKED_MANIFEST_SHA256 == MANIFEST_SHA,
          {"package": binding.writer.LOCKED_PACKAGE_SHA256,
           "manifest": binding.writer.LOCKED_MANIFEST_SHA256})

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
    check("offline_v4_proof", plan.get("execution_enabled") is False
          and plan.get("device_accessed") is False
          and plan.get("signed_app_verified") is True
          and plan.get("final_pre_root_title_handoff_verified") is True
          and plan.get("boot_id_bound_provider_handoff_verified") is True
          and plan.get("unsupported_toolbox_usleep_absent") is True
          and plan.get("bounded_provider_query_verified") is True
          and plan.get("acknowledged_direct_home_dispatch_verified") is True
          and plan.get("prelaunch_rockbox_package_settle_verified") is True
          and plan.get("postlaunch_rockbox_mutation_absent") is True
          and plan.get("one_shot_root_haptic_verified") is True
          and plan.get("focused_validation") == "26/26",
          {key: plan.get(key) for key in (
              "execution_enabled", "device_accessed",
              "final_pre_root_title_handoff_verified",
              "boot_id_bound_provider_handoff_verified",
              "unsupported_toolbox_usleep_absent",
              "bounded_provider_query_verified",
              "acknowledged_direct_home_dispatch_verified",
              "prelaunch_rockbox_package_settle_verified",
              "postlaunch_rockbox_mutation_absent",
              "one_shot_root_haptic_verified", "focused_validation")})
    parse = subprocess.run([str(PYTHON), "-m", "py_compile", str(BINDING),
                            str(FLASH), str(Path(__file__))],
                           text=True, capture_output=True)
    offline_flash = subprocess.run(
        [str(PYTHON), "-B", str(FLASH), "--offline"],
        text=True, capture_output=True, timeout=180)
    check("cli_and_parse_guards", parse.returncode == 0
          and offline_flash.returncode == 0
          and json.loads(offline_flash.stdout).get("execution_enabled") is False,
          {"parse": parse.returncode, "offline": offline_flash.returncode})

    passed = sum(bool(item["passed"]) for item in checks.values())
    report = {
        "candidate": "P14 boot presentation V4 guarded writer binding",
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
