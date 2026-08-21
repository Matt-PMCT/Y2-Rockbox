#!/usr/bin/env python3
"""Focused offline validation for Stock-UI Bluetooth V2."""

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
BASE = WORK / "beta2-07-bluetooth-v2-test.zip"
PACKAGE = WORK / "beta2-07-bluetooth-stock-v2-test.zip"
REPORT = WORK / "beta2-07-bluetooth-stock-v2-focused-validation.json"
EXPECTED_BASE_SHA256 = "0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA"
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
    "bluetooth_stock_v2_builder",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v2.py",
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


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check(
        "pinned_accepted_bluetooth_v2_base",
        BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
        file_digest(BASE) if BASE.is_file() else "missing",
    )
    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(PACKAGE) as candidate_zip:
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name) for name in candidate_zip.namelist()}
        check(
            "zip_crc",
            base_zip.testzip() is None and candidate_zip.testzip() is None,
            "base and candidate CRC clean",
        )

    changed = [name for name in FIRMWARE_FILES if base[name] != candidate[name]]
    check(
        "partition_delta_boot_and_recovery_only",
        changed == ["boot.img", "recovery.img"],
        changed,
    )
    check(
        "system_stock_launcher_bluetooth_stack_and_userdata_exact",
        all(
            base[name] == candidate[name]
            for name in FIRMWARE_FILES
            if name not in {"boot.img", "recovery.img"}
        ),
        {
            name: digest(candidate[name])
            for name in FIRMWARE_FILES
            if name not in {"boot.img", "recovery.img"}
        },
    )

    route_scripts: list[bytes] = []
    early_scripts: list[bytes] = []
    image_details: dict[str, object] = {}
    images_ok = True
    exact_transform_ok = True
    for image_name in ("boot.img", "recovery.img"):
        old_entries, old_kernel, old_label = ramdisk(base[image_name])
        new_entries, new_kernel, new_label = ramdisk(candidate[image_name])
        changed_entries = sorted(
            name for name in set(old_entries) | set(new_entries)
            if old_entries.get(name) != new_entries.get(name)
        )
        route_script = new_entries[builder.ROUTE_SCRIPT]
        early_script = new_entries[builder.EARLY_DIAG]
        route_scripts.append(route_script)
        early_scripts.append(early_script)
        image_ok = (
            changed_entries == sorted([builder.ROUTE_SCRIPT, builder.EARLY_DIAG])
            and old_kernel == new_kernel
            and old_label == new_label
        )
        images_ok &= image_ok
        exact_transform_ok &= (
            route_script == builder.patch_route_script(old_entries[builder.ROUTE_SCRIPT])
            and early_script == builder.patch_early_diag(old_entries[builder.EARLY_DIAG])
        )
        image_details[image_name] = {
            "passed": image_ok,
            "changed_ramdisk_entries": changed_entries,
            "kernel_sha256": digest(new_kernel),
            "label": new_label,
        }
    check(
        "two_scripts_only_kernels_exact",
        images_ok
        and route_scripts[0] == route_scripts[1]
        and early_scripts[0] == early_scripts[1],
        image_details,
    )
    check(
        "embedded_scripts_are_exact_builder_transforms",
        exact_transform_ok,
        "both images contain deterministic transforms of the accepted base",
    )

    route_text = route_scripts[0].decode("ascii")
    required_route = (
        'BUILD="y2-beta2-bluetooth-stock-v2-diagnostics-quiesced"',
        'LOGCAT_PID=""',
        'INPUT_PID=""',
        'EVENTS_PID=""',
        'copy_all_storage small',
        'finish_capture foreground-ready runtime-diagnostics-quiesced',
        'diagnostic_policy=foreground-ready-quiescence',
        'pm enable "$STOCK_PLAY_RECEIVER"',
        'pm enable "$STOCK_HOME_ACTIVITY"',
        'pm enable "$STOCK_MAIN_ACTIVITY"',
        'TARGET_COMPONENT="com.innioasis.y2/com.innioasis.y1.activity.MainActivity"',
    )
    check(
        "route_and_stock_component_behavior_preserved",
        all(token in route_text for token in required_route),
        {token: route_text.count(token) for token in required_route},
    )
    forbidden_route = (
        'logcat -v threadtime -f "$OUT/20-logcat-live.txt"',
        'getevent -lt > "$OUT/21-input-events-live.txt"',
        'logcat -b events -v threadtime -f',
        'capture_full_snapshot target-first-foreground-after-stock-preservation',
        'STOCK_BLUETOOTH=',
        'ANDROID_BLUETOOTH_ACTION=',
        'stock_bluetooth=redirect-',
    )
    check(
        "continuous_collectors_full_copies_and_redirect_absent",
        all(token not in route_text for token in forbidden_route),
        {token: route_text.count(token) for token in forbidden_route},
    )

    early_text = early_scripts[0].decode("ascii")
    required_early = (
        'BUILD="y2-beta2-bluetooth-stock-v2-diagnostics-quiesced"',
        'diagnostic_policy=single-marker-no-live-collectors',
        'MARKER="$DATA_ROOT/early-latest.txt"',
        "exit 0",
    )
    forbidden_early = (
        "MAX_SECONDS=",
        "logcat ",
        "getevent ",
        "dumpsys ",
        "while ",
        "sleep ",
        "copy_to_storage",
    )
    check(
        "early_diagnostics_are_single_marker_only",
        all(token in early_text for token in required_early)
        and all(token not in early_text for token in forbidden_early),
        {
            "required": {token: early_text.count(token) for token in required_early},
            "forbidden": {token: early_text.count(token) for token in forbidden_early},
        },
    )

    shell_results: dict[str, object] = {}
    with tempfile.TemporaryDirectory(prefix="y2-bt-stock-v2-") as temp:
        for name, payload in (
            ("route.sh", route_scripts[0]),
            ("early.sh", early_scripts[0]),
        ):
            script = Path(temp) / name
            script.write_bytes(payload)
            shell = subprocess.run(
                ["sh", "-n", str(script)], capture_output=True, text=True,
            )
            shell_results[name] = {
                "returncode": shell.returncode,
                "stderr": shell.stderr.strip(),
            }
    check(
        "embedded_shell_scripts_parse",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    manifest = json.loads(candidate["beta2-07-bluetooth-stock-v2-test.json"])
    hashes_match = all(
        manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES
    )
    check(
        "manifest_scope_and_hashes",
        manifest.get("branch") == "beta2/07-bluetooth-stock-ui"
        and manifest.get("iteration") == "v2"
        and manifest.get("changed_from_bluetooth_v2") == ["boot.img", "recovery.img"]
        and hashes_match,
        {
            "branch": manifest.get("branch"),
            "iteration": manifest.get("iteration"),
            "changed": manifest.get("changed_from_bluetooth_v2"),
            "hashes_match": hashes_match,
        },
    )

    base_manifest = json.loads(base["beta2-07-bluetooth-v2-test.json"])
    base_hashes_match = all(
        base_manifest["image_sha256"].get(name) == digest(base[name])
        for name in FIRMWARE_FILES
    )
    check(
        "accepted_bluetooth_v2_base_manifest_is_self_consistent",
        base_manifest.get("branch") == "beta2/07-bluetooth"
        and base_manifest.get("iteration") == "v2"
        and base_hashes_match,
        {
            "branch": base_manifest.get("branch"),
            "iteration": base_manifest.get("iteration"),
            "hashes_match": base_hashes_match,
        },
    )

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": "beta2-07-bluetooth-stock-v2-test",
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
