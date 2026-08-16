#!/usr/bin/env python3
"""Offline validation for the V97 binding of the guarded Gate C writer."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLCHAINS = ROOT.parent / "y2-rbox-toolchains"
BINDING_PATH = ROOT / "00_tools" / "run_y2_v97_guarded_writer_offline.py"
PACKAGE = ROOT / "build-intermediates" / "y2-v97-integrated-fixes-innioasis-full.zip"
MANIFEST = ROOT / "config" / "y2-v97-guarded-writer-package-manifest.json"
PACKAGE_VALIDATION = (
    ROOT / "Progress logs" / "v97-package-offline-validation"
    / "validation.json"
)
DEDICATED_PYTHON = TOOLCHAINS / "innioasis-readback-venv" / "bin" / "python"
SOURCE_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
SOURCE_WRITER_SHA256 = (
    "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
)
PACKAGE_SHA256 = (
    "76519ef0042369589481b8a031ad45a843a54f6c0cbf7baec0a54755edd6e50b"
)
MANIFEST_SHA256 = (
    "cf10791c3d1b4384c990b31df894948eaafae4cff60c329e4c84053486815816"
)
LOG_DIR = ROOT / "Progress logs" / "v97-guarded-writer-offline-validation"
REPORT_DIR = ROOT / "build-intermediates" / "y2-v97-guarded-writer"
EXPECTED_ORDER = [
    "MBR", "EBR1", "UBOOT", "BOOTIMG", "RECOVERY", "SEC_RO",
    "LOGO", "EBR2", "ANDROID", "CACHE", "USRDATA", "PRELOADER",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_binding():
    spec = importlib.util.spec_from_file_location("y2_v97_binding", BINDING_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    package_gate = json.loads(PACKAGE_VALIDATION.read_text(encoding="utf-8"))
    check(
        "v97_package_gate",
        package_gate.get("status") == "pass"
        and package_gate.get("passed") == 13
        and package_gate.get("package", {}).get("sha256", "").lower()
            == PACKAGE_SHA256,
        {
            "status": package_gate.get("status"),
            "passed": package_gate.get("passed"),
            "package_sha256": package_gate.get("package", {}).get("sha256"),
        },
    )

    binding = load_binding()
    check(
        "exact_binding_constants",
        sha256(BINDING_PATH) == binding.sha256_file(BINDING_PATH)
        and binding.V97_PACKAGE_SHA256 == PACKAGE_SHA256
        and binding.V97_MANIFEST_SHA256 == MANIFEST_SHA256
        and binding.V88_WRITER_SHA256 == SOURCE_WRITER_SHA256
        and sha256(SOURCE_WRITER) == SOURCE_WRITER_SHA256,
        {
            "binding_sha256": sha256(BINDING_PATH),
            "source_writer_sha256": sha256(SOURCE_WRITER),
        },
    )

    with zipfile.ZipFile(PACKAGE) as archive:
        members = [
            {
                "name": info.filename,
                "size": info.file_size,
                "sha256": hashlib.sha256(archive.read(info)).hexdigest(),
            }
            for info in archive.infolist()
        ]
    expected_manifest = {
        "output": {"sha256": PACKAGE_SHA256, "member_count": len(members)},
        "members": members,
    }
    actual_manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    check(
        "exact_package_and_member_manifest",
        sha256(PACKAGE) == PACKAGE_SHA256
        and sha256(MANIFEST) == MANIFEST_SHA256
        and actual_manifest == expected_manifest,
        {
            "package_sha256": sha256(PACKAGE),
            "manifest_sha256": sha256(MANIFEST),
            "member_count": len(members),
        },
    )

    runs = [
        subprocess.run(
            [str(DEDICATED_PYTHON), "-B", str(BINDING_PATH), "--offline"],
            capture_output=True, text=True, timeout=120,
        )
        for _ in range(2)
    ]
    plans = [
        json.loads(run.stdout) if run.returncode == 0 else {}
        for run in runs
    ]
    plan = plans[0]
    check(
        "repeatable_offline_preflight",
        all(run.returncode == 0 for run in runs)
        and runs[0].stdout == runs[1].stdout,
        {
            "identical": runs[0].stdout == runs[1].stdout,
            "normalized_sha256": hashlib.sha256(
                runs[0].stdout.encode("utf-8")).hexdigest(),
        },
    )
    check(
        "guarded_write_contract",
        plan.get("write_order") == EXPECTED_ORDER
        and plan.get("write_count") == 12
        and plan.get("auxiliary_resets") == 0
        and plan.get("whole_user_erase") is False
        and plan.get("format_user_before_flash") is False
        and plan.get("format_skippable_partitions") is False
        and plan.get("protected_range_overlaps") == 0
        and plan.get("preloader_target") == "EMMC_BOOT_1-last",
        {key: plan.get(key) for key in (
            "write_order", "write_count", "auxiliary_resets",
            "whole_user_erase", "protected_range_overlaps",
            "preloader_target",
        )},
    )
    check(
        "offline_only_state",
        plan.get("execution_enabled") is False
        and plan.get("device_accessed") is False
        and plan.get("signed_app_verified") is True
        and plan.get("next_authority_required")
            == "separate explicit physical approval",
        {
            "execution_enabled": plan.get("execution_enabled"),
            "device_accessed": plan.get("device_accessed"),
            "next_authority_required": plan.get("next_authority_required"),
        },
    )

    writer_source = SOURCE_WRITER.read_text(encoding="utf-8")
    required_guards = (
        "EXPECTED_CID", "EXPECTED_USER_SIZE", "EXPECTED_BOOT_SIZE",
        "EXPECTED_FINAL_ORDER", "EXPECTED_AUXILIARY_RESETS",
        "protected_range_overlaps", "validate_extracted_payload",
        "single-process-direct-mtk-core",
    )
    absent_guards = [token for token in required_guards if token not in writer_source]
    check(
        "proven_writer_guard_surface_retained",
        not absent_guards,
        absent_guards or "identity, order, reset, range and rehash guards present",
    )

    wrong_mode = subprocess.run(
        [str(DEDICATED_PYTHON), "-B", str(BINDING_PATH)],
        capture_output=True, text=True, timeout=30,
    )
    check(
        "binding_rejects_non_offline_cli",
        wrong_mode.returncode != 0 and "required" in wrong_mode.stderr.lower(),
        (wrong_mode.stdout + wrong_mode.stderr).strip(),
    )

    parse = subprocess.run(
        ["python3", "-m", "py_compile", str(BINDING_PATH), str(Path(__file__))],
        capture_output=True, text=True,
    )
    check("tools_parse", parse.returncode == 0, parse.stderr)

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "candidate": "V97 guarded writer binding",
        "status": "offline-pass-explicit-physical-approval-required"
        if passed == total else "fail",
        "passed": passed,
        "total": total,
        "physical_execution_started": False,
        "device_accessed": False,
        "package_sha256": PACKAGE_SHA256,
        "offline_plan": plan,
        "checks": checks,
    }
    report_text = json.dumps(report, indent=2) + "\n"
    (REPORT_DIR / "offline-preflight.json").write_text(
        report_text, encoding="utf-8")
    (LOG_DIR / "validation.json").write_text(report_text, encoding="utf-8")
    summary = [
        "# V97 Guarded-Writer Offline Validation", "",
        f"Result: **{passed}/{total} checks passed**",
        f"Status: `{report['status']}`",
        "Physical execution started: `false`",
        "Device accessed: `false`", "",
    ]
    for name, item in checks.items():
        summary.append(
            f"- [{'x' if item['passed'] else ' '}] `{name}`: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(summary) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"], "passed": passed, "total": total,
        "package_sha256": PACKAGE_SHA256,
        "execution_enabled": False, "device_accessed": False,
    }, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
