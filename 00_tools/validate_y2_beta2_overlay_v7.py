#!/usr/bin/env python3
"""Focused offline validation for Beta v1.2.0 item 4 Overlay V7."""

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
BASE = WORK / "beta2-04-overlay-v6-test.zip"
PACKAGE = WORK / "beta2-04-overlay-v7-test.zip"
REPORT = WORK / "beta2-04-overlay-v7-focused-validation.json"
EXPECTED_BASE_SHA256 = "FEED939F3CAC7E99EF631AAD0F844DC7D9565AF243254FA7CC4C53B0E134F266"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load(
    "overlay_v7_builder",
    ROOT / "00_tools" / "build_y2_beta2_overlay_v7.py",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def ramdisk(image: bytes) -> tuple[dict[str, bytes], bytes, str]:
    entries, parts, _, label = builder.PATCHER.ramdisk(image)
    return {entry["name"]: entry["data"] for entry in entries}, parts["kernel"], label


def rockbox_prompt_model(states: list[str]) -> list[int]:
    """Reference model for the embedded five-cycle session latch."""
    prompted = False
    latched = False
    disconnected = 0
    launches: list[int] = []
    for index, state in enumerate(states):
        active = state in {"CONNECTED", "CONFIGURED"}
        if active:
            if not latched:
                latched = True
            disconnected = 0
            if not prompted:
                launches.append(index)
                prompted = True
        elif latched:
            disconnected += 1
            if disconnected >= builder.DISCONNECT_REARM_CYCLES:
                latched = False
                disconnected = 0
                prompted = False
        else:
            prompted = False
    return launches


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check(
        "pinned_v6_base",
        BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
        file_digest(BASE) if BASE.is_file() else "missing",
    )
    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(PACKAGE) as candidate_zip:
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name)
                     for name in candidate_zip.namelist()}
        check("zip_crc", base_zip.testzip() is None and candidate_zip.testzip() is None,
              "base and candidate CRC clean")

    changed = [name for name in FIRMWARE_FILES
               if base[name] != candidate[name]]
    check("partition_delta_boot_and_recovery_only",
          changed == ["boot.img", "recovery.img"], changed)
    check("v6_system_and_user_partitions_exact",
          all(base[name] == candidate[name] for name in FIRMWARE_FILES
              if name not in {"boot.img", "recovery.img"}),
          {name: digest(candidate[name]) for name in FIRMWARE_FILES
           if name not in {"boot.img", "recovery.img"}})

    image_details: dict[str, object] = {}
    images_ok = True
    guards: list[bytes] = []
    for image_name in ("boot.img", "recovery.img"):
        old_entries, old_kernel, old_label = ramdisk(base[image_name])
        new_entries, new_kernel, new_label = ramdisk(candidate[image_name])
        changed_entries = sorted(
            name for name in set(old_entries) | set(new_entries)
            if old_entries.get(name) != new_entries.get(name)
        )
        guard = new_entries[builder.USB_GUARD]
        guards.append(guard)
        image_ok = (
            changed_entries == [builder.USB_GUARD]
            and old_kernel == new_kernel
            and old_label == new_label
        )
        images_ok &= image_ok
        image_details[image_name] = {
            "passed": image_ok,
            "changed_ramdisk_entries": changed_entries,
            "kernel_sha256": digest(new_kernel),
            "label": new_label,
        }
    check("ramdisk_delta_usb_broker_only_and_kernels_exact",
          images_ok and guards[0] == guards[1], image_details)

    guard_text = guards[0].decode("ascii")
    latch_tokens = (
        'BUILD="y2-beta2-overlay-v7-usb-session-latch"',
        "USB_SESSION_LATCHED=0",
        "DISCONNECT_REARM_CYCLES=5",
        'action=transient-reconfigure-suppressed',
        'action=session-rearmed reason=stable-disconnect',
        'if [ "$ROUTE" = "rockbox" ] && [ "$USB_SESSION_LATCHED" -eq 1 ]',
        'action=stop-hidden-stock-after-rockbox-return',
    )
    check("rockbox_session_latch_present",
          all(token in guard_text for token in latch_tokens),
          {token: guard_text.count(token) for token in latch_tokens})
    check("stock_route_prompt_reset_preserved",
          'else\n            PROMPTED=0\n        fi' in guard_text
          and 'if [ "$ROUTE" = "rockbox" ]; then' in guard_text,
          "stable-disconnect latch is Rockbox-only")

    with tempfile.TemporaryDirectory(prefix="y2-overlay-v7-") as temp:
        script = Path(temp) / "y2v39usbguard.sh"
        script.write_bytes(guards[0])
        shell = subprocess.run(["sh", "-n", str(script)],
                               capture_output=True, text=True)
    check("embedded_shell_parses", shell.returncode == 0,
          shell.stderr.strip())

    short_reconfigure = ["CONFIGURED", "DISCONNECTED", "DISCONNECTED",
                         "DISCONNECTED", "CONFIGURED"]
    stable_disconnect = ["CONFIGURED"] + ["DISCONNECTED"] * 5 + ["CONFIGURED"]
    check("state_model_suppresses_same_cable_reconfigure",
          rockbox_prompt_model(short_reconfigure) == [0],
          rockbox_prompt_model(short_reconfigure))
    check("state_model_rearms_after_stable_disconnect",
          rockbox_prompt_model(stable_disconnect) == [0, 6],
          rockbox_prompt_model(stable_disconnect))

    manifest = json.loads(candidate["beta2-04-overlay-v7-test.json"])
    hashes_match = all(
        manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES
    )
    check("manifest_scope_and_hashes",
          manifest.get("changed_from_v6") == ["boot.img", "recovery.img"]
          and hashes_match,
          {"changed": manifest.get("changed_from_v6"),
           "hashes_match": hashes_match})

    base_validation = subprocess.run(
        ["python3", str(ROOT / "00_tools/validate_y2_beta2_overlay_v6.py")],
        cwd=ROOT, capture_output=True, text=True, timeout=180,
    )
    check("preserved_v6_cleanup_gate_validates",
          base_validation.returncode == 0 and '"passed": 10' in base_validation.stdout,
          {"returncode": base_validation.returncode,
           "stderr": base_validation.stderr[-1000:]})

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": "beta2-04-overlay-v7-test",
        "passed": passed,
        "total": len(results),
        "all_passed": passed == len(results),
        "package_sha256": file_digest(PACKAGE),
        "checks": results,
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
