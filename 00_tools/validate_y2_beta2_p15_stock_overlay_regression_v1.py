#!/usr/bin/env python3
"""Offline validation for the P15 final Stock-overlay regression candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-p14-boot-presentation-v8-p12-base-test.zip"
STEM = "beta2-p15-stock-overlay-regression-v1-p14-base"
CANDIDATE = WORK / f"{STEM}-test.zip"
REPORT = WORK / f"{STEM}-focused-validation.json"
ACCEPTED = ROOT / "config/y2-beta2-p14-boot-presentation-v8-guarded-writer-package-manifest.json"
BRANCH = "beta2/04-rockbox-stock-overlay-suppression"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
FOCUSED_SCATTER_SHA = "DC2F0769ED4697FE16846FAB092A2D7FD91F6EA117957C9EC4B8EF5ECA83E658"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def load_patcher():
    path = ROOT / "00_tools/build_y2_beta2_integrity_v3.py"
    spec = importlib.util.spec_from_file_location("p15_integrity_tools", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PATCHER


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    required = (BASE, CANDIDATE, ACCEPTED)
    check("required_inputs_present", all(path.is_file() for path in required),
          [str(path) for path in required if not path.is_file()])
    if not all(path.is_file() for path in required):
        raise SystemExit(1)

    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    head = git("rev-parse", "HEAD")
    main_commit = git("rev-parse", "main")
    ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"]
    ).returncode
    submodule = git("rev-parse", "HEAD", cwd=ROOT / "11_rockbox_android/rockbox-y1")
    check("fresh_branch_and_main_baseline",
          branch == BRANCH and ancestry == 0 and submodule == EXPECTED_SUBMODULE,
          {"branch": branch, "head": head, "main": main_commit,
           "main_is_ancestor": ancestry == 0, "submodule": submodule})

    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(CANDIDATE) as candidate_zip:
        base_bad = base_zip.testzip()
        candidate_bad = candidate_zip.testzip()
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name) for name in candidate_zip.namelist()}
    check("package_crc", base_bad is None and candidate_bad is None,
          {"base": base_bad, "candidate": candidate_bad})

    manifest_name = f"{STEM}-test.json"
    manifest = json.loads(candidate[manifest_name])
    build_parent = manifest.get("build_parent_commit", "")
    parent_ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor",
         build_parent, "HEAD"]
    ).returncode if build_parent else 1
    post_build_paths = (git("diff", "--name-only", f"{build_parent}..HEAD").splitlines()
                        if parent_ancestry == 0 else [])
    post_build_docs_only = all(path.startswith("00_project_docs/")
                               for path in post_build_paths)
    check("candidate_identity_and_pending_status",
          manifest.get("priority") == "P15"
          and manifest.get("branch") == BRANCH
          and parent_ancestry == 0
          and post_build_docs_only
          and manifest.get("accepted_main") == main_commit
          and manifest.get("rockbox_submodule_commit") == submodule
          and manifest.get("runtime_delta_from_accepted_p14") == []
          and manifest.get("physical_status") == "not yet physically tested"
          and manifest.get("device_action") == "none",
          {**{key: manifest.get(key) for key in (
              "priority", "branch", "build_parent_commit", "accepted_main",
              "rockbox_submodule_commit", "runtime_delta_from_accepted_p14",
              "physical_status", "device_action")},
           "build_parent_is_ancestor": parent_ancestry == 0,
           "post_build_paths": post_build_paths})

    additions = sorted(set(candidate) - set(base))
    removed = sorted(set(base) - set(candidate))
    changed = sorted(name for name in set(base) & set(candidate)
                     if base[name] != candidate[name])
    check("metadata_only_repackage",
          additions == [
              "BETA2-P15-STOCK-OVERLAY-REGRESSION-V1-READ-ME-FIRST.txt",
              manifest_name,
          ] and not removed and not changed,
          {"added": additions, "removed": removed, "changed": changed})

    accepted = json.loads(ACCEPTED.read_text(encoding="utf-8"))
    accepted_hashes = {item["name"]: item["sha256"].upper()
                       for item in accepted["members"]}
    runtime_hashes = {name: digest(candidate[name]) for name in FIRMWARE_FILES}
    check("accepted_p14_runtime_byte_exact",
          all(runtime_hashes[name] == accepted_hashes[name]
              for name in FIRMWARE_FILES), runtime_hashes)
    check("manifest_payload_hashes_exact",
          manifest.get("image_sha256") == runtime_hashes,
          manifest.get("image_sha256"))

    writer = manifest.get("writer", {})
    check("state_preserving_five_target_writer",
          writer.get("write_order") == [
              "UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"]
          and writer.get("scatter_sha256") == FOCUSED_SCATTER_SHA
          and all(name in writer.get("preserved", [])
                  for name in ("PRELOADER", "CACHE", "USRDATA"))
          and digest(candidate["MT6582_Android_scatter.txt"]) == FOCUSED_SCATTER_SHA,
          writer)

    patcher = load_patcher()
    embedded: dict[str, dict[str, bytes]] = {}
    for image in ("boot.img", "recovery.img"):
        entries, *_ = patcher.ramdisk(candidate[image])
        embedded[image] = {item["name"]: item["data"] for item in entries}
    script_names = ("sbin/y2v36route.sh", "sbin/y2v39usbguard.sh",
                    "sbin/y2v40routeguard.sh", "sbin/y2v54earlydiag.sh")
    check("boot_recovery_route_scripts_exact",
          all(embedded["boot.img"][name] == embedded["recovery.img"][name]
              for name in script_names),
          {name: digest(embedded["boot.img"][name]) for name in script_names})

    usb = embedded["boot.img"]["sbin/y2v39usbguard.sh"].decode("ascii")
    usb_tokens = (
        'BUILD="y2-beta2-overlay-v7-usb-session-latch"',
        "USB_SESSION_LATCHED=0", "DISCONNECT_REARM_CYCLES=5",
        "action=transient-reconfigure-suppressed",
        "action=session-rearmed reason=stable-disconnect",
    )
    check("accepted_overlay_v7_usb_session_contract",
          all(token in usb for token in usb_tokens),
          {token: usb.count(token) for token in usb_tokens})

    route = embedded["boot.img"]["sbin/y2v36route.sh"].decode("ascii")
    guard = embedded["boot.img"]["sbin/y2v40routeguard.sh"].decode("ascii")
    check("current_boot_cross_route_handoff_contract",
          "deferred_stock_isolation=begin" in route
          and 'am start -n "$ROUTER_HOME"' in route
          and "rockbox-complete-final-title" in guard
          and "event=stock-rockbox-isolation-complete" in guard
          and "presentation-timeout" not in guard,
          "P14 authenticated title handoff and Stock isolation retained")

    source = ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
    activity = (source / "RockboxActivity.java").read_text()
    shield = (source / "Y2RouteShieldService.java").read_text()
    provider = (source / "Y2BootRouteProvider.java").read_text()
    fullscreen_tokens = (
        "SYSTEM_UI_FLAG_FULLSCREEN", "SYSTEM_UI_FLAG_HIDE_NAVIGATION",
        "SYSTEM_UI_FLAG_IMMERSIVE_STICKY", "ColorDrawable(Color.BLACK)",
    )
    cleanup_tokens = (
        "Y2RouteShieldService:USB root menu ready;",
        " awaiting hidden Stock cleanup",
        "Y2RouteShieldService:hidden Stock",
        " cleanup confirmed before USB",
        'hideShield("rockbox-root-and-stock-clean")',
    )
    check("fullscreen_and_hidden_stock_cleanup_contract",
          all(token in activity + shield for token in fullscreen_tokens)
          and all(token in shield for token in cleanup_tokens)
          and "usb_cleanup_request" in provider
          and "usb_cleanup_response" in provider,
          {token: (activity + shield + provider).count(token)
           for token in fullscreen_tokens + cleanup_tokens})

    shell_results = {}
    with tempfile.TemporaryDirectory(prefix="y2-p15-shell-") as temp_name:
        for name in script_names:
            path = Path(temp_name) / Path(name).name
            path.write_bytes(embedded["boot.img"][name])
            shell_results[name] = subprocess.run(
                ["sh", "-n", str(path)], capture_output=True
            ).returncode
    check("embedded_shell_scripts_parse",
          all(value == 0 for value in shell_results.values()), shell_results)

    check("no_user_data_or_rejected_fm_delta",
          runtime_hashes["cache.img"] == accepted_hashes["cache.img"]
          and runtime_hashes["userdata.img"] == accepted_hashes["userdata.img"]
          and runtime_hashes["system.img"] == accepted_hashes["system.img"],
          {name: runtime_hashes[name]
           for name in ("cache.img", "userdata.img", "system.img")})
    check("physical_gate_explicitly_pending",
          len(manifest.get("physical_gate", [])) == 6
          and "no reflash is required" in manifest.get("installed_runtime", ""),
          manifest.get("physical_gate"))
    check("no_device_action", True, "offline build and validation only")

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": str(CANDIDATE),
        "candidate_sha256": file_digest(CANDIDATE),
        "passed": passed,
        "total": len(results),
        "checks": results,
        "device_accessed": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
