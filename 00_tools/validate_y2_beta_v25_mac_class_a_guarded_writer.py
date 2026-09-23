#!/usr/bin/env python3
"""Offline validation for the frozen Beta V2.5 Mac Class A route."""

from __future__ import annotations

import hashlib
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT.parents[1] / "y2-rbox-toolchains/innioasis-readback-venv/bin/python"
PACKAGE = ROOT / "build-intermediates/beta-v2.5-class-a-candidate-rc6/Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
RAW = ROOT / "build-intermediates/beta-v2.5-stock-3.2.0-baseline-v2/system/system.raw.img"
MANIFEST = ROOT / "config/y2-beta-v2.5-mac-class-a-rc6-writer-manifest.json"
BINDING = ROOT / "00_tools/run_y2_beta_v25_mac_class_a_guarded_writer_offline.py"
WRAPPER = ROOT / "00_tools/run_y2_beta_v25_mac_class_a_guarded_flash.py"
LAUNCHER = ROOT / "00_tools/Launch Y2 Beta V2.5 Mac Class A Guarded Flash.command"
REPORT = ROOT / "build-intermediates/beta-v2.5-mac-class-a-validation/validation.json"

PACKAGE_SHA = "8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54"
RAW_SHA = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
MANIFEST_SHA = "98ad9cb710a333e7e680f77640b635b272331af087a6077b1f62b3bd67282738"
ORDER = ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
MEMBERS = ["MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img",
           "logo.bin", "system.img", "UPDATE-MANIFEST.json", "SHA256SUMS.txt"]
DENIED = {"preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2",
          "secro.img", "cache.img", "userdata.img"}


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> int:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    check("locked_inputs",
          sha256_file(PACKAGE) == PACKAGE_SHA
          and sha256_file(RAW) == RAW_SHA and RAW.stat().st_size == 859832320
          and sha256_file(MANIFEST) == MANIFEST_SHA,
          {"package": sha256_file(PACKAGE), "raw": sha256_file(RAW),
           "manifest": sha256_file(MANIFEST)})

    sidecar = json.loads(MANIFEST.read_text("utf-8"))
    with zipfile.ZipFile(PACKAGE) as archive:
        infos = archive.infolist()
        names = [item.filename for item in infos]
        bad = archive.testzip()
        hashes = {item.filename: hashlib.sha256(archive.read(item)).hexdigest()
                  for item in infos}
        embedded = json.loads(archive.read("UPDATE-MANIFEST.json"))
    check("class_a_inventory",
          bad is None and names == MEMBERS and len(names) == len(set(names))
          and DENIED.isdisjoint(names),
          {"members": names, "denied_present": sorted(DENIED & set(names)),
           "crc_failure": bad})
    check("sidecar_matches_archive",
          sidecar["output"] == {"sha256": PACKAGE_SHA, "member_count": 8}
          and all(item["sha256"] == hashes[item["name"]]
                  and item["size"] == next(info.file_size for info in infos
                                           if info.filename == item["name"])
                  for item in sidecar["members"]),
          sidecar["output"])
    contract = embedded.get("installer_contract", {})
    check("embedded_update_only_contract",
          contract.get("class") == "state-preserving update-only"
          and contract.get("format_all_permitted") is False
          and contract.get("erase_omitted_partitions_permitted") is False
          and contract.get("post_write_verification_required") is True
          and set(embedded.get("enabled_partitions", {})) == set(ORDER),
          {"installer_contract": contract,
           "enabled_partitions": list(embedded.get("enabled_partitions", {}))})

    runs = [subprocess.run([str(PYTHON), "-B", str(WRAPPER), "--offline"],
                           text=True, capture_output=True, timeout=180)
            for _ in range(2)]
    plan = json.loads(runs[0].stdout) if runs[0].returncode == 0 else {}
    check("repeatable_preflight",
          all(run.returncode == 0 for run in runs)
          and runs[0].stdout == runs[1].stdout,
          {"returncodes": [run.returncode for run in runs],
           "identical": runs[0].stdout == runs[1].stdout})
    check("five_target_preserving_plan",
          plan.get("write_order") == ORDER and plan.get("write_count") == 5
          and plan.get("postwrite_full_readbacks") == ORDER
          and plan.get("prewrite_table_probes") == ["MBR", "EBR1", "EBR2"]
          and plan.get("auxiliary_resets") == 0
          and plan.get("whole_user_erase") is False
          and plan.get("format_user_before_flash") is False
          and plan.get("format_skippable_partitions") is False
          and plan.get("preloader_target") == "not-written"
          and plan.get("protected_range_overlaps") == 0
          and plan.get("android_full_readback_sha256") == RAW_SHA,
          {key: plan.get(key) for key in ("write_order", "postwrite_full_readbacks",
              "prewrite_table_probes", "auxiliary_resets", "whole_user_erase",
              "format_user_before_flash", "preloader_target",
              "protected_range_overlaps", "android_full_readback_sha256")})
    check("publication_and_device_blocked",
          plan.get("physical_tested") is False
          and plan.get("publication_authorized") is False
          and plan.get("device_accessed") is False,
          {key: plan.get(key) for key in
           ("physical_tested", "publication_authorized", "device_accessed")})

    wrong = subprocess.run([str(PYTHON), "-B", str(WRAPPER), "--execute",
                            "--approval-token", "WRONG"],
                           text=True, capture_output=True, timeout=30)
    syntax = subprocess.run(["/bin/zsh", "-n", str(LAUNCHER)],
                            text=True, capture_output=True, timeout=30)
    check("execution_boundaries",
          wrong.returncode == 1
          and "exact physical approval token required" in wrong.stdout
          and syntax.returncode == 0,
          {"wrong_token_returncode": wrong.returncode,
           "launcher_syntax_returncode": syntax.returncode})

    passed = sum(item["passed"] for item in checks.values())
    result = {"status": "PASS" if passed == len(checks) else "FAIL",
              "passed": passed, "total": len(checks),
              "package_sha256": PACKAGE_SHA, "device_accessed": False,
              "physical_execution_started": False, "offline_plan": plan,
              "checks": checks}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in
                      ("status", "passed", "total", "package_sha256",
                       "device_accessed", "physical_execution_started")}, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
