#!/usr/bin/env python3
"""Focused offline validation for P15 V2 persistent USB cleanup brokerage."""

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
STEM = "beta2-p15-stock-overlay-regression-v2-p14-base"
CANDIDATE = WORK / f"{STEM}-test.zip"
REPORT = WORK / f"{STEM}-focused-validation.json"
BRANCH = "beta2/04-rockbox-stock-overlay-suppression"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
P14_ACCEPTED_SHA = "3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689"
P14_ACCEPTED_MANIFEST = (
    ROOT
    / "config/y2-beta2-p14-boot-presentation-v8-guarded-writer-package-manifest.json"
)
FOCUSED_SCATTER_SHA = "DC2F0769ED4697FE16846FAB092A2D7FD91F6EA117957C9EC4B8EF5ECA83E658"
ROUTE_SCRIPT = "sbin/y2v36route.sh"
USB_GUARD_SCRIPT = "sbin/y2v39usbguard.sh"
PRESENTATION_GUARD_SCRIPT = "sbin/y2v40routeguard.sh"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load_patcher():
    path = ROOT / "00_tools/build_y2_beta2_integrity_v3.py"
    spec = importlib.util.spec_from_file_location("p15_v2_validation_tools", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PATCHER


PATCHER = load_patcher()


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


def ramdisk(image: bytes) -> tuple[dict[str, bytes], dict[str, object], bytes, str]:
    entries, header, tail, compression = PATCHER.ramdisk(image)
    return ({entry["name"]: entry["data"] for entry in entries},
            header, tail, compression)


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    check("required_inputs_present", BASE.is_file() and CANDIDATE.is_file(),
          {"base": str(BASE), "candidate": str(CANDIDATE)})
    if not BASE.is_file() or not CANDIDATE.is_file():
        raise SystemExit(1)

    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    head = git("rev-parse", "HEAD")
    main_commit = git("rev-parse", "main")
    ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"]
    ).returncode == 0
    submodule = git("rev-parse", "HEAD",
                    cwd=ROOT / "11_rockbox_android/rockbox-y1")
    check("current_branch_main_and_submodule",
          branch == BRANCH and ancestry and submodule == EXPECTED_SUBMODULE,
          {"branch": branch, "head": head, "main": main_commit,
           "main_is_ancestor": ancestry, "submodule": submodule})
    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(CANDIDATE) as candidate_zip:
        base_bad = base_zip.testzip()
        candidate_bad = candidate_zip.testzip()
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {
            name: candidate_zip.read(name) for name in candidate_zip.namelist()
        }
    check("package_crc", base_bad is None and candidate_bad is None,
          {"base": base_bad, "candidate": candidate_bad})

    accepted = json.loads(P14_ACCEPTED_MANIFEST.read_text(encoding="utf-8"))
    accepted_hashes = {item["name"]: item["sha256"].upper()
                       for item in accepted["members"]}
    accepted_runtime = all(
        digest(base[name]) == accepted_hashes[name] for name in FIRMWARE_FILES)
    check("fresh_base_runtime_is_exact_accepted_p14",
          accepted_runtime,
          {name: digest(base[name]) for name in FIRMWARE_FILES})

    manifest_name = f"{STEM}-test.json"
    manifest = json.loads(candidate[manifest_name])
    check("candidate_identity_pending_and_bound",
          manifest.get("priority") == "P15"
          and manifest.get("branch") == BRANCH
          and manifest.get("accepted_main") == main_commit
          and manifest.get("rockbox_submodule_commit") == submodule
          and manifest.get("accepted_p14_physical_package_sha256")
              == P14_ACCEPTED_SHA
          and manifest.get("fresh_current_branch_p14_package", {}).get("sha256")
              == file_digest(BASE)
          and manifest.get("fresh_current_branch_p14_package", {}).get(
              "runtime_delta_from_accepted_p14") == []
          and manifest.get("physical_status") == "not yet physically tested"
          and manifest.get("device_action") == "none",
          {key: manifest.get(key) for key in (
              "priority", "branch", "build_parent_commit", "accepted_main",
              "rockbox_submodule_commit", "accepted_p14_physical_package_sha256",
              "physical_status", "device_action")})

    additions = sorted(set(candidate) - set(base))
    removals = sorted(set(base) - set(candidate))
    changed = sorted(name for name in set(base) & set(candidate)
                     if base[name] != candidate[name])
    check("package_delta_is_two_images_plus_metadata",
          additions == [
              "BETA2-P15-STOCK-OVERLAY-REGRESSION-V2-READ-ME-FIRST.txt",
              manifest_name,
          ] and not removals and changed == ["boot.img", "recovery.img"],
          {"added": additions, "removed": removals, "changed": changed})

    changed_partitions = [
        name for name in FIRMWARE_FILES if candidate[name] != base[name]
    ]
    check("only_boot_and_recovery_partitions_change",
          changed_partitions == ["boot.img", "recovery.img"],
          changed_partitions)
    check("state_and_stock_payloads_are_exact_p14",
          all(candidate[name] == base[name] for name in (
              "system.img", "cache.img", "userdata.img", "lk.bin", "logo.bin",
              "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2",
              "secro.img")),
          {name: digest(candidate[name]) for name in (
              "system.img", "cache.img", "userdata.img", "lk.bin", "logo.bin")})
    check("focused_five_target_scatter_retained",
          digest(candidate["MT6582_Android_scatter.txt"]) == FOCUSED_SCATTER_SHA,
          digest(candidate["MT6582_Android_scatter.txt"]))

    parsed: dict[str, dict[str, object]] = {}
    for image in ("boot.img", "recovery.img"):
        base_entries, base_header, base_tail, base_compression = ramdisk(base[image])
        new_entries, new_header, new_tail, new_compression = ramdisk(candidate[image])
        entry_delta = sorted(
            name for name in set(base_entries) | set(new_entries)
            if base_entries.get(name) != new_entries.get(name)
        )
        parsed[image] = {
            "base": base_entries,
            "new": new_entries,
            "entry_delta": entry_delta,
            "kernel_equal": base_header["kernel"] == new_header["kernel"],
            "second_equal": base_header["second"] == new_header["second"],
            "dt_equal": base_header["dt"] == new_header["dt"],
            # MediaTek's 512-byte ramdisk footer stores the compressed length
            # at bytes 4..7. The guard grows the ramdisk, so only that encoded
            # length may change; the footer identity and remaining bytes must
            # stay exact.
            "tail_metadata_preserved": (
                base_tail[:4] == new_tail[:4]
                and base_tail[8:] == new_tail[8:]
            ),
            "compression_equal": base_compression == new_compression,
        }
    check("ramdisk_delta_is_guard_only",
          all(item["entry_delta"] == [PRESENTATION_GUARD_SCRIPT]
              for item in parsed.values()),
          {name: item["entry_delta"] for name, item in parsed.items()})
    check("boot_kernels_and_trailers_preserved",
          all(item["kernel_equal"] and item["second_equal"]
                  and item["dt_equal"] and item["tail_metadata_preserved"]
                  and item["compression_equal"]
              for item in parsed.values()),
          {name: {key: item[key] for key in (
              "kernel_equal", "second_equal", "dt_equal",
              "tail_metadata_preserved",
              "compression_equal")}
           for name, item in parsed.items()})

    boot_new = parsed["boot.img"]["new"]
    recovery_new = parsed["recovery.img"]["new"]
    check("boot_recovery_scripts_are_identical",
          all(boot_new[name] == recovery_new[name] for name in (
              ROUTE_SCRIPT, USB_GUARD_SCRIPT, PRESENTATION_GUARD_SCRIPT)),
          {name: digest(boot_new[name]) for name in (
              ROUTE_SCRIPT, USB_GUARD_SCRIPT, PRESENTATION_GUARD_SCRIPT)})
    check("p14_route_and_overlay_v7_usb_guard_are_unchanged",
          boot_new[ROUTE_SCRIPT] == parsed["boot.img"]["base"][ROUTE_SCRIPT]
          and boot_new[USB_GUARD_SCRIPT]
              == parsed["boot.img"]["base"][USB_GUARD_SCRIPT],
          {"route": digest(boot_new[ROUTE_SCRIPT]),
           "usb_guard": digest(boot_new[USB_GUARD_SCRIPT])})

    usb = boot_new[USB_GUARD_SCRIPT].decode("ascii")
    check("overlay_v7_session_latch_contract_retained",
          all(token in usb for token in (
              'BUILD="y2-beta2-overlay-v7-usb-session-latch"',
              "USB_SESSION_LATCHED=0", "DISCONNECT_REARM_CYCLES=5",
              "action=transient-reconfigure-suppressed",
              "action=session-rearmed reason=stable-disconnect")),
          "same-cable reconfigure suppression and stable-unplug rearm present")

    guard = boot_new[PRESENTATION_GUARD_SCRIPT].decode("ascii")
    broker_tokens = (
        'BROKER_HELPER="/system/etc/y2_boot_route_broker.sh"',
        "run_system_broker() {",
        '"$SYSTEM_SHELL" "$BROKER_HELPER" ready',
        '"$SYSTEM_SHELL" "$BROKER_HELPER" poll',
        "PRESENTATION_RELEASED=1",
        "persistent_system_broker=armed",
    )
    check("persistent_system_broker_restored",
          all(token in guard for token in broker_tokens),
          {token: guard.count(token) for token in broker_tokens})
    check("p14_presentation_and_stock_isolation_retained",
          all(token in guard for token in (
              "rockbox-complete-final-title", "stock-foreground",
              "event=stock-rockbox-isolation-complete",
              'setprop "$TITLE_PROPERTY" 1')),
          "P14 title release and Stock isolation anchors remain present")
    stock_block = guard.split('if [ "$RELEASE" = "stock-foreground" ]; then', 1)[1]
    check("stock_still_exits_after_isolation",
          "exit 0" in stock_block.split("fi", 1)[0],
          "Stock does not retain a needless broker process")

    shell_results: dict[str, int] = {}
    with tempfile.TemporaryDirectory(prefix="y2-p15-v2-shell-") as temp_name:
        for name in (ROUTE_SCRIPT, USB_GUARD_SCRIPT, PRESENTATION_GUARD_SCRIPT):
            path = Path(temp_name) / Path(name).name
            path.write_bytes(boot_new[name])
            shell_results[name] = subprocess.run(
                ["sh", "-n", str(path)], capture_output=True
            ).returncode
    check("embedded_shell_scripts_parse",
          all(value == 0 for value in shell_results.values()), shell_results)

    check("manifest_hashes_match_payload",
          manifest.get("image_sha256")
              == {name: digest(candidate[name]) for name in FIRMWARE_FILES}
          and manifest.get("changed_partitions_from_accepted_p14")
              == ["boot.img", "recovery.img"]
          and manifest.get("changed_ramdisk_members")
              == [PRESENTATION_GUARD_SCRIPT],
          {"changed_partitions": manifest.get(
              "changed_partitions_from_accepted_p14"),
           "changed_members": manifest.get("changed_ramdisk_members")})
    check("no_device_action", True, "offline build and validation only")

    passed = sum(1 for item in checks if item["passed"])
    payload = {
        "candidate": str(CANDIDATE),
        "candidate_sha256": file_digest(CANDIDATE),
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed,
        "total": len(checks),
        "checks": checks,
        "device_accessed": False,
    }
    REPORT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: payload[key] for key in (
        "candidate", "candidate_sha256", "status", "passed", "total",
        "device_accessed")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
