#!/usr/bin/env python3
"""Final offline evidence gate for the exact Beta V2 release candidate."""

from __future__ import annotations

import hashlib
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
CANDIDATE = WORK / "beta2-p17-final-release-candidate.zip"
EXPECTED_SHA256 = "d6c9319550b681db007ca0bd86f0ae4fa998b8b54e57db0d66796deb87983ba5"
EXPECTED_BYTES = 362416571
PACKAGE_MANIFEST = (
    ROOT / "config/y2-beta2-p15-stock-overlay-regression-v3-guarded-writer-package-manifest.json"
)
PACKAGE_MANIFEST_SHA256 = "d5520f8b27a7a7eaed91d3603f6da7039eaf603c6d0f113208aceb9f4ecb7519"
P16_EVIDENCE = ROOT / "Progress logs/p16-v2-physical-pass/evidence-summary.md"
P16_CONTROL = (
    ROOT.parent / "P15-stock-rollback-recovery/build-intermediates"
    / "beta2-p16-stock-rollback-recovery-v2-control-test.zip"
)
P16_CONTROL_SHA256 = "52c3b0a6c18f64505266a91340f3dacc08140c801ad69c33575996be7fb2d6bc"
REPORT_DIR = ROOT / "Progress logs/p17-final-release-evidence"
REPORT = REPORT_DIR / "offline-validation.json"
BRANCH = "beta2/16-final-release-evidence"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
CANDIDATE_LABEL = "build-intermediates/beta2-p17-final-release-candidate.zip"
MANIFEST_LABEL = (
    "config/y2-beta2-p15-stock-overlay-regression-v3-guarded-writer-package-manifest.json"
)
P16_CONTROL_LABEL = "beta2-p16-stock-rollback-recovery-v2-control-test.zip"


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def main() -> None:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    head = git("rev-parse", "HEAD")
    main_head = git("rev-parse", "main")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"]
    ).returncode == 0
    submodule = git("rev-parse", "HEAD", cwd=ROOT / "11_rockbox_android/rockbox-y1")
    check("accepted_source_boundary",
          branch == BRANCH and ancestry and submodule == EXPECTED_SUBMODULE,
          {"branch": branch, "head": head, "main": main_head,
           "main_is_ancestor": ancestry, "submodule": submodule})

    present = CANDIDATE.is_file() and PACKAGE_MANIFEST.is_file()
    check("required_inputs_present", present,
          {"candidate": CANDIDATE_LABEL, "manifest": MANIFEST_LABEL})
    if not present:
        raise SystemExit(1)
    candidate_sha = sha256_file(CANDIDATE)
    check("candidate_exact_physically_accepted_bytes",
          candidate_sha == EXPECTED_SHA256 and CANDIDATE.stat().st_size == EXPECTED_BYTES,
          {"sha256": candidate_sha, "bytes": CANDIDATE.stat().st_size})

    with zipfile.ZipFile(CANDIDATE) as archive:
        bad = archive.testzip()
        members = [{"name": info.filename, "size": info.file_size,
                    "sha256": hashlib.sha256(archive.read(info)).hexdigest()}
                   for info in archive.infolist()]
    expected_manifest = {
        "output": {"sha256": EXPECTED_SHA256, "member_count": len(members)},
        "members": members,
    }
    manifest_json = json.loads(PACKAGE_MANIFEST.read_text(encoding="utf-8"))
    check("package_crc_and_hash_manifest",
          bad is None and sha256_file(PACKAGE_MANIFEST) == PACKAGE_MANIFEST_SHA256
          and manifest_json == expected_manifest,
          {"crc_error": bad, "members": len(members),
           "manifest_sha256": sha256_file(PACKAGE_MANIFEST)})

    writer_script = ROOT / "00_tools/run_y2_beta2_p16_accepted_runtime_v1_guarded_writer_offline.py"
    writer_runs = [subprocess.run(
        ["python3", "-B", str(writer_script)], text=True,
        capture_output=True, timeout=180,
    ) for _ in range(2)]
    writer_plan = json.loads(writer_runs[0].stdout) if writer_runs[0].returncode == 0 else {}
    expected_order = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
    check("repeatable_guarded_writer_preflight",
          all(run.returncode == 0 for run in writer_runs)
          and writer_runs[0].stdout == writer_runs[1].stdout,
          {"returncodes": [run.returncode for run in writer_runs],
           "identical": writer_runs[0].stdout == writer_runs[1].stdout,
           "stderr": [run.stderr for run in writer_runs]})
    check("state_preserving_full_readback_contract",
          writer_plan.get("package_sha256") == EXPECTED_SHA256
          and writer_plan.get("write_order") == expected_order
          and writer_plan.get("write_count") == 5
          and writer_plan.get("postwrite_full_readbacks") == expected_order
          and writer_plan.get("protected_range_overlaps") == 0
          and writer_plan.get("whole_user_erase") is False
          and writer_plan.get("format_user_before_flash") is False
          and writer_plan.get("preloader_target") == "not-written"
          and "USRDATA" in writer_plan.get("preserved_partitions", [])
          and "CACHE" in writer_plan.get("preserved_partitions", []),
          {key: writer_plan.get(key) for key in (
              "package_sha256", "write_order", "write_count",
              "postwrite_full_readbacks", "protected_range_overlaps",
              "whole_user_erase", "format_user_before_flash",
              "preloader_target", "preserved_partitions")})

    evidence = P16_EVIDENCE.read_text(encoding="utf-8") if P16_EVIDENCE.is_file() else ""
    evidence_tokens = (
        "physical pass; P16 accepted for Beta V2",
        "pass-byte-identical-protected-ranges",
        "No-button cold boot reached a clean, responsive Rockbox root in 28 seconds.",
        "Three consecutive powered-off Volume-Down boots reached Boot Settings",
        "P16 is passed and may be merged.",
    )
    check("recovery_control_hash_and_recorded_16_of_16",
          P16_CONTROL.is_file()
          and sha256_file(P16_CONTROL) == P16_CONTROL_SHA256
          and "Final focused validation rerun: `PASS 16/16`, `device_accessed: false`." in evidence,
          {"control": P16_CONTROL_LABEL,
           "sha256": sha256_file(P16_CONTROL) if P16_CONTROL.is_file() else None,
           "expected": P16_CONTROL_SHA256,
           "recorded_16_of_16":
               "Final focused validation rerun: `PASS 16/16`, `device_accessed: false`." in evidence})
    check("exact_hash_physical_and_recovery_evidence",
          all(token in evidence for token in evidence_tokens),
          {token: evidence.count(token) for token in evidence_tokens})

    passed = sum(1 for item in checks.values() if item["passed"])
    payload = {
        "candidate": CANDIDATE_LABEL,
        "candidate_sha256": candidate_sha,
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed,
        "total": len(checks),
        "device_accessed": False,
        "physical_execution_started": False,
        "source": {"branch": branch, "head": head, "main": main_head,
                   "rockbox_submodule": submodule},
        "checks": checks,
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in (
        "candidate", "candidate_sha256", "status", "passed", "total",
        "device_accessed", "physical_execution_started")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
