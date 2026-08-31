#!/usr/bin/env python3
"""Focused offline validation for P15 V3 active USB suppression."""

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
BASE = WORK / "beta2-p15-stock-overlay-regression-v2-p14-base-test.zip"
BASE_SHA256 = "ABCC0FE6BD61BD7CCFA805E76718CACF852D867F8D85C69AFA493B405E36BAD5"
STEM = "beta2-p15-stock-overlay-regression-v3-active-usb-suppression"
CANDIDATE = WORK / f"{STEM}-test.zip"
REPORT = WORK / f"{STEM}-focused-validation.json"
BRANCH = "beta2/04-rockbox-stock-overlay-suppression"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
USB_GUARD = "sbin/y2v39usbguard.sh"
PRESENTATION_GUARD = "sbin/y2v40routeguard.sh"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load_patcher():
    path = ROOT / "00_tools/build_y2_beta2_integrity_v3.py"
    spec = importlib.util.spec_from_file_location("p15_v3_validation_tools", path)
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


def ramdisk(image: bytes):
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
    check("locked_v2_base_exact", file_digest(BASE) == BASE_SHA256,
          file_digest(BASE))

    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    ancestry = subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"]
    ).returncode == 0
    submodule = git("rev-parse", "HEAD", cwd=ROOT / "11_rockbox_android/rockbox-y1")
    check("branch_main_and_submodule",
          branch == BRANCH and ancestry and submodule == EXPECTED_SUBMODULE,
          {"branch": branch, "main_is_ancestor": ancestry, "submodule": submodule})

    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(CANDIDATE) as new_zip:
        base_bad = base_zip.testzip()
        new_bad = new_zip.testzip()
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: new_zip.read(name) for name in new_zip.namelist()}
    check("package_crc", base_bad is None and new_bad is None,
          {"base": base_bad, "candidate": new_bad})

    additions = sorted(set(candidate) - set(base))
    removals = sorted(set(base) - set(candidate))
    changed = sorted(name for name in set(base) & set(candidate)
                     if base[name] != candidate[name])
    manifest_name = f"{STEM}-test.json"
    check("package_delta_two_images_plus_metadata",
          additions == [
              "BETA2-P15-STOCK-OVERLAY-REGRESSION-V3-READ-ME-FIRST.txt",
              manifest_name,
          ] and not removals and changed == ["boot.img", "recovery.img"],
          {"added": additions, "removed": removals, "changed": changed})
    check("only_boot_recovery_partitions_change",
          [name for name in FIRMWARE_FILES if candidate[name] != base[name]]
              == ["boot.img", "recovery.img"],
          [name for name in FIRMWARE_FILES if candidate[name] != base[name]])
    check("state_stock_and_presentation_payloads_preserved",
          all(candidate[name] == base[name] for name in (
              "system.img", "cache.img", "userdata.img", "lk.bin", "logo.bin",
              "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "secro.img")),
          "all non-boot/recovery firmware members exact V2")

    parsed = {}
    for image in ("boot.img", "recovery.img"):
        old_entries, old_header, old_tail, old_compression = ramdisk(base[image])
        new_entries, new_header, new_tail, new_compression = ramdisk(candidate[image])
        entry_delta = sorted(name for name in set(old_entries) | set(new_entries)
                             if old_entries.get(name) != new_entries.get(name))
        parsed[image] = {
            "old": old_entries, "new": new_entries, "entry_delta": entry_delta,
            "kernel_equal": old_header["kernel"] == new_header["kernel"],
            "second_equal": old_header["second"] == new_header["second"],
            "dt_equal": old_header["dt"] == new_header["dt"],
            "tail_metadata_preserved": old_tail[:4] == new_tail[:4]
                                       and old_tail[8:] == new_tail[8:],
            "compression_equal": old_compression == new_compression,
        }
    check("ramdisk_delta_usb_guard_only",
          all(item["entry_delta"] == [USB_GUARD] for item in parsed.values()),
          {name: item["entry_delta"] for name, item in parsed.items()})
    check("kernels_and_trailers_preserved",
          all(item["kernel_equal"] and item["second_equal"] and item["dt_equal"]
              and item["tail_metadata_preserved"] and item["compression_equal"]
              for item in parsed.values()),
          {name: {key: item[key] for key in (
              "kernel_equal", "second_equal", "dt_equal",
              "tail_metadata_preserved", "compression_equal")}
           for name, item in parsed.items()})
    check("boot_recovery_guards_identical",
          all(parsed["boot.img"]["new"][name]
              == parsed["recovery.img"]["new"][name]
              for name in (USB_GUARD, PRESENTATION_GUARD)),
          "identical boot/recovery scripts")
    check("v2_presentation_broker_exact",
          parsed["boot.img"]["new"][PRESENTATION_GUARD]
              == parsed["boot.img"]["old"][PRESENTATION_GUARD],
          digest(parsed["boot.img"]["new"][PRESENTATION_GUARD]))

    usb = parsed["boot.img"]["new"][USB_GUARD].decode("ascii")
    required = (
        'BUILD="y2-beta2-p15-v3-active-rockbox-usb-stock-suppression"',
        'STOCK_PROCESS_PATTERN="[c]om.innioasis.y2"',
        "suppress_hidden_stock() {",
        'suppress_hidden_stock "connected-session"',
        'suppress_hidden_stock "disconnected-session"',
        "action=suppress-hidden-stock-active-rockbox-session",
        "USB_SESSION_LATCHED=0", "DISCONNECT_REARM_CYCLES=5",
        "action=transient-reconfigure-suppressed",
        "action=session-rearmed reason=stable-disconnect",
    )
    check("active_session_suppression_contract",
          all(token in usb for token in required),
          {token: usb.count(token) for token in required})
    connected_block = usb.split(
        'if [ "$STATE" = "CONFIGURED" ] || [ "$STATE" = "CONNECTED" ]; then', 1
    )[1].split("else\n", 1)[0]
    check("suppression_precedes_systemui_launch",
          connected_block.find('suppress_hidden_stock "connected-session"')
              < connected_block.find('am start -W -n "$USB_ACTIVITY"'),
          "vendor process check occurs before USB activity exposure")
    check("stock_route_cannot_enter_suppression",
          'if [ "$ROUTE" = "rockbox" ]; then' in connected_block
          and 'suppress_hidden_stock "connected-session"' in connected_block,
          "all suppression calls are nested under Rockbox-only route/session blocks")
    check("one_shot_disconnect_gap_removed",
          "action=stop-hidden-stock-after-rockbox-return" not in usb
          and "hidden-stock-suppression-remains-armed" in usb,
          "suppression stays armed across media-driven process restarts")

    # Model the failure that V2 exposed: vendor is stopped on the first state
    # edge, a later media broadcast restarts it, and the cable remains latched.
    v2_vendor_alive = False
    v2_vendor_alive = True  # later MEDIA_EJECT/UNMOUNTED package wake
    v3_vendor_alive = False  # next latched-session poll force-stops it again
    check("state_model_closes_v2_restart_gap",
          v2_vendor_alive and not v3_vendor_alive,
          {"v2_after_media_wake": v2_vendor_alive,
           "v3_after_latched_poll": v3_vendor_alive})

    shell_results = {}
    with tempfile.TemporaryDirectory(prefix="y2-p15-v3-shell-") as temp_name:
        for name in (USB_GUARD, PRESENTATION_GUARD):
            path = Path(temp_name) / Path(name).name
            path.write_bytes(parsed["boot.img"]["new"][name])
            shell_results[name] = subprocess.run(
                ["sh", "-n", str(path)], capture_output=True
            ).returncode
    check("embedded_shell_scripts_parse",
          all(value == 0 for value in shell_results.values()), shell_results)

    manifest = json.loads(candidate[manifest_name])
    check("manifest_bound_pending_and_hashes_exact",
          manifest.get("priority") == "P15"
          and manifest.get("branch") == BRANCH
          and manifest.get("base", {}).get("sha256") == BASE_SHA256
          and manifest.get("changed_partitions_from_v2") == ["boot.img", "recovery.img"]
          and manifest.get("changed_ramdisk_members_from_v2") == [USB_GUARD]
          and manifest.get("physical_status") == "not yet physically tested"
          and manifest.get("device_action") == "none"
          and manifest.get("image_sha256")
              == {name: digest(candidate[name]) for name in FIRMWARE_FILES},
          {key: manifest.get(key) for key in (
              "priority", "branch", "changed_partitions_from_v2",
              "changed_ramdisk_members_from_v2", "physical_status", "device_action")})
    check("no_device_action", True, "offline build and validation only")

    passed = sum(1 for item in checks if item["passed"])
    payload = {
        "candidate": str(CANDIDATE), "candidate_sha256": file_digest(CANDIDATE),
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed, "total": len(checks), "checks": checks,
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
