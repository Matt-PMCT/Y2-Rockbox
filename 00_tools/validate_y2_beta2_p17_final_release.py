#!/usr/bin/env python3
"""Final offline evidence gate for the physically accepted Beta V2 runtime."""

from __future__ import annotations

import hashlib
import json
import filecmp
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
CANDIDATE = WORK / "beta2-p17-centre-context-v1-test.zip"
EXPECTED_SHA256 = "b9f0a4459b3c3de0e9f5a6c99ec2f3246492ea065e43ff5996a5beb0777d026e"
EXPECTED_BYTES = 362410130
EXPECTED_SUBMODULE = "5073cc9d380f8d01016ace6dceea89e0684038c1"
EXPECTED_RAW_ANDROID = "805ed8a23e1df13867c5ee789117ca90c6680779d20dd8884ad413ddd98fb00c"
EXPECTED_FLASH_LOG = "988878d232894558a84fe471e711f3547f79d81fcbf081dfb857dfeaa4333247"
EXPECTED_CE = "22195ab5ef775585d73929c05b2fed28bb497c150705a91cc484a02308eb2a46"
EXPECTED_CE_BYTES = 370911657
BRANCH = "beta2/16-final-release-evidence"
REPORT_DIR = ROOT / "Progress logs/p17-final-release-evidence"
REPORT = REPORT_DIR / "offline-validation.json"
EVIDENCE = REPORT_DIR / "evidence-summary.md"
FLASH_LOG = REPORT_DIR / "p17-centre-context-v1-flash.log"
CE_A = WORK / "p17-centre-context-v1-public/repeat-a/rom_y2.zip"
CE_B = WORK / "p17-centre-context-v1-public/repeat-b/rom_y2.zip"
CE_MANIFEST = WORK / "p17-centre-context-v1-public/repeat-a/rom_y2.manifest.json"
P16_EVIDENCE = ROOT / "Progress logs/p16-v2-physical-pass/evidence-summary.md"
BASELINE_LOCK = ROOT / "config/y2-beta2-current-accepted-baseline.json"
TOOLCHAIN_PYTHON = (
    ROOT.parents[1]
    / "y2-rbox-toolchains/innioasis-readback-venv/bin/python"
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def main() -> None:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    branch = git("branch", "--show-current")
    head = git("rev-parse", "HEAD")
    main_head = git("rev-parse", "main")
    ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"]
    ).returncode == 0
    submodule_root = ROOT / "11_rockbox_android/rockbox-y1"
    submodule = git("rev-parse", "HEAD", cwd=submodule_root)
    check(
        "accepted_source_boundary",
        branch == BRANCH and ancestry and submodule == EXPECTED_SUBMODULE,
        {"branch": branch, "head": head, "main": main_head,
         "main_is_ancestor": ancestry, "submodule": submodule},
    )

    baseline = json.loads(BASELINE_LOCK.read_text(encoding="utf-8"))
    check(
        "accepted_baseline_lock",
        baseline.get("baseline_id") == "y2-beta2-p17-centre-context-v1"
        and baseline.get("status") == "physically-accepted-release-candidate"
        and baseline.get("package", {}).get("sha256") == EXPECTED_SHA256
        and baseline.get("rockbox_android_submodule_commit") == EXPECTED_SUBMODULE
        and baseline.get("system", {}).get("raw_sha256") == EXPECTED_RAW_ANDROID
        and baseline.get("updater_ce", {}).get("sha256") == EXPECTED_CE
        and baseline.get("physical_validation", {}).get("result") == "passed",
        {"baseline_id": baseline.get("baseline_id"),
         "status": baseline.get("status"),
         "package": baseline.get("package", {}).get("sha256"),
         "updater_ce": baseline.get("updater_ce", {}).get("sha256")},
    )

    candidate_present = CANDIDATE.is_file()
    candidate_sha = sha256_file(CANDIDATE) if candidate_present else None
    check(
        "candidate_exact_bytes",
        candidate_present and CANDIDATE.stat().st_size == EXPECTED_BYTES
        and candidate_sha == EXPECTED_SHA256,
        {"path": str(CANDIDATE.relative_to(ROOT)), "bytes":
         CANDIDATE.stat().st_size if candidate_present else None,
         "sha256": candidate_sha},
    )
    if not candidate_present:
        raise SystemExit(1)
    with zipfile.ZipFile(CANDIDATE) as archive:
        bad_member = archive.testzip()
        names = archive.namelist()
        embedded = json.loads(archive.read("beta2-p17-centre-context-v1-test.json"))
    check(
        "candidate_crc_and_embedded_identity",
        bad_member is None and len(names) == len(set(names))
        and embedded.get("rockbox_submodule_commit") == EXPECTED_SUBMODULE
        and embedded.get("changed_partitions_from_accepted_p15") == ["system.img"],
        {"crc_error": bad_member, "member_count": len(names),
         "changed_partitions": embedded.get("changed_partitions_from_accepted_p15")},
    )

    focused = subprocess.run(
        [str(TOOLCHAIN_PYTHON), "-B",
         str(ROOT / "00_tools/validate_y2_beta2_p17_centre_context_v1.py")],
        capture_output=True, text=True, timeout=300,
    )
    focused_payload = json.loads(focused.stdout) if focused.returncode == 0 else {}
    check(
        "focused_offline_18_of_18",
        focused.returncode == 0 and focused_payload.get("passed") == 18
        and focused_payload.get("total") == 18
        and focused_payload.get("repeat_build_byte_exact") is True,
        {"returncode": focused.returncode, "summary": focused_payload,
         "stderr": focused.stderr},
    )

    writer_script = ROOT / "00_tools/run_y2_beta2_p17_centre_context_v1_guarded_writer_offline.py"
    writer_runs = [subprocess.run(
        [str(TOOLCHAIN_PYTHON), "-B", str(writer_script)], capture_output=True,
        text=True, timeout=180,
    ) for _ in range(2)]
    writer = json.loads(writer_runs[0].stdout) if writer_runs[0].returncode == 0 else {}
    expected_order = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
    check(
        "repeatable_guarded_writer_5_of_5",
        all(run.returncode == 0 for run in writer_runs)
        and writer_runs[0].stdout == writer_runs[1].stdout
        and writer.get("package_sha256") == EXPECTED_SHA256
        and writer.get("write_order") == expected_order
        and writer.get("postwrite_full_readbacks") == expected_order
        and writer.get("protected_range_overlaps") == 0
        and writer.get("whole_user_erase") is False,
        {"returncodes": [run.returncode for run in writer_runs],
         "identical": writer_runs[0].stdout == writer_runs[1].stdout,
         "write_order": writer.get("write_order"),
         "readbacks": writer.get("postwrite_full_readbacks"),
         "protected_range_overlaps": writer.get("protected_range_overlaps")},
    )

    evidence = EVIDENCE.read_text(encoding="utf-8") if EVIDENCE.is_file() else ""
    physical_tokens = (
        "physical pass; corrected P17 candidate accepted for Beta V2",
        "STEP:DONE",
        "PROGRESS:100",
        EXPECTED_RAW_ANDROID.upper(),
        "standard context menu once",
        "clean responsive Rockbox root in 28 seconds",
    )
    check(
        "recorded_physical_acceptance",
        all(token in evidence for token in physical_tokens),
        {token: evidence.count(token) for token in physical_tokens},
    )
    if FLASH_LOG.is_file():
        flash_log_sha = sha256_file(FLASH_LOG)
        flash_log_text = FLASH_LOG.read_text(encoding="utf-8", errors="replace")
        flash_log_pass = (
            flash_log_sha == EXPECTED_FLASH_LOG
            and "full readback passed: ANDROID " + EXPECTED_RAW_ANDROID in flash_log_text
            and "final verification passed: full readback of all five targets" in flash_log_text
        )
    else:
        flash_log_sha = None
        flash_log_pass = EXPECTED_FLASH_LOG.upper() in evidence
    check(
        "hash_bound_flash_log",
        flash_log_pass,
        {"private_log_present": FLASH_LOG.is_file(), "sha256": flash_log_sha,
         "published_hash": EXPECTED_FLASH_LOG},
    )

    p16 = P16_EVIDENCE.read_text(encoding="utf-8") if P16_EVIDENCE.is_file() else ""
    check(
        "recovery_and_protected_state_evidence",
        "pass-byte-identical-protected-ranges" in p16
        and "Final focused validation rerun: `PASS 16/16`" in p16
        and "Three consecutive powered-off Volume-Down boots" in p16,
        {"p16_evidence_present": P16_EVIDENCE.is_file()},
    )

    ce_present = CE_A.is_file() and CE_B.is_file() and CE_MANIFEST.is_file()
    ce_a_sha = sha256_file(CE_A) if CE_A.is_file() else None
    ce_b_sha = sha256_file(CE_B) if CE_B.is_file() else None
    ce_manifest = json.loads(CE_MANIFEST.read_text()) if CE_MANIFEST.is_file() else {}
    transformations = {
        item["member"]: item for item in ce_manifest.get("transformations", [])
    }
    check(
        "updater_ce_repeat_build_and_physical_binding",
        ce_present and ce_a_sha == EXPECTED_CE and ce_b_sha == EXPECTED_CE
        and CE_A.stat().st_size == EXPECTED_CE_BYTES
        and filecmp.cmp(CE_A, CE_B, shallow=False)
        and transformations.get("system.img", {}).get("raw_sha256") == EXPECTED_RAW_ANDROID
        and ce_manifest.get("firmware_source", {}).get("sha256") == EXPECTED_SHA256,
        {"repeat_a": ce_a_sha, "repeat_b": ce_b_sha,
         "bytes": CE_A.stat().st_size if CE_A.is_file() else None,
         "raw_system": transformations.get("system.img", {}).get("raw_sha256")},
    )

    passed = sum(1 for item in checks.values() if item["passed"])
    payload = {
        "candidate": str(CANDIDATE.relative_to(ROOT)),
        "candidate_sha256": EXPECTED_SHA256,
        "updater_ce_sha256": EXPECTED_CE,
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed,
        "total": len(checks),
        "validator_device_accessed": False,
        "validator_physical_execution_started": False,
        "source": {"branch": branch, "head": head, "main": main_head,
                   "rockbox_submodule": submodule},
        "checks": checks,
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in (
        "candidate", "candidate_sha256", "updater_ce_sha256", "status",
        "passed", "total", "validator_device_accessed",
        "validator_physical_execution_started")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
