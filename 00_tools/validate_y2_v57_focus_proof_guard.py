#!/usr/bin/env python3
"""Validate V57's recovery-only foreground proof, diagnostics, and safety."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v57-offline-validation"
JSON_OUT = LOG_DIR / "v57-structural-validation.json"
MD_OUT = LOG_DIR / "v57-structural-validation.md"
EXTRACTED_DIR = LOG_DIR / "embedded-scripts"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v57_builder",
    ROOT / "00_tools" / "build_y2_v57_focus_proof_guard.py",
)
v56_validator = load_module(
    "v56_validator_base",
    ROOT / "00_tools" / "validate_y2_v56_bootclasspath_bounded_route.py",
)
generic = v56_validator.generic


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def cpio_details(blob: bytes):
    parts = builder.boot_tools.parse_boot_image(blob)
    parser = builder.v56.v55.v54.v53.v52.v40.v39_builder
    _, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = builder.boot_tools.parse_cpio_newc(cpio)
    return parts, label, {entry["name"]: entry for entry in entries}


def entry_signature(entry: dict):
    return (
        entry["data"],
        entry["mode"],
        entry["uid"],
        entry["gid"],
        entry["nlink"],
        entry["mtime"],
    )


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_members = set(builder.FILES) | {
        builder.REPORT_JSON,
        builder.REPORT_MD,
    }
    with zipfile.ZipFile(builder.ZIP) as archive:
        names = archive.namelist()
        members = set(names)
        bad_member = archive.testzip()
        member_hashes = {
            name: sha256_bytes(archive.read(name))
            for name in names
        }
    check("zip_integrity", bad_member is None, {"bad_member": bad_member})
    check("zip_has_no_duplicates", len(names) == len(members), names)
    check(
        "zip_members_exact",
        members == expected_members,
        {
            "missing": sorted(expected_members - members),
            "extra": sorted(members - expected_members),
        },
    )
    check(
        "zip_matches_output",
        all(
            member_hashes[name] == sha256(builder.OUT / name)
            for name in members
        ),
        "all ZIP members match the output directory",
    )

    with zipfile.ZipFile(builder.V56_ZIP) as base_archive:
        v56_firmware = {
            name: base_archive.read(name)
            for name in builder.FILES
        }
    changed_vs_v56 = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256_bytes(v56_firmware[name])
    ]
    check(
        "firmware_delta_recovery_only",
        changed_vs_v56 == ["recovery.img"],
        changed_vs_v56,
    )
    check(
        "v56_base_zip_exact",
        sha256(builder.V56_ZIP) == builder.V56_ZIP_SHA256,
        sha256(builder.V56_ZIP),
    )

    base_parts, base_label, base_entries = cpio_details(
        v56_firmware["recovery.img"]
    )
    out_parts, out_label, out_entries = cpio_details(
        (builder.OUT / "recovery.img").read_bytes()
    )
    changed_entries = sorted(
        name
        for name in set(base_entries) | set(out_entries)
        if name not in base_entries
        or name not in out_entries
        or entry_signature(base_entries[name])
        != entry_signature(out_entries[name])
    )
    payloads = builder.script_payloads()
    expected_changed_entries = sorted(payloads)
    check(
        "recovery_cpio_delta_three_scripts_only",
        changed_entries == expected_changed_entries,
        changed_entries,
    )

    expected_ramdisk_header_fields = {"ramdisk", "ramdisk_size", "image_id"}
    non_ramdisk_headers_exact = (
        set(base_parts) == set(out_parts)
        and all(
            base_parts[name] == out_parts[name]
            for name in base_parts
            if name not in expected_ramdisk_header_fields
        )
    )
    check(
        "recovery_kernel_static_header_label_exact_v56",
        non_ramdisk_headers_exact
        and out_parts["kernel"] == base_parts["kernel"]
        and out_label == base_label,
        {
            "static_header_fields_exact": non_ramdisk_headers_exact,
            "kernel_sha256": sha256_bytes(out_parts["kernel"]),
            "mtk_label": out_label,
        },
    )
    unchanged_critical_entries = [
        "init.rc",
        "init.environ.rc",
        "sbin/y2v39usbguard.sh",
    ]
    check(
        "recovery_init_environment_usb_exact_v56",
        all(
            entry_signature(out_entries[name])
            == entry_signature(base_entries[name])
            for name in unchanged_critical_entries
        ),
        unchanged_critical_entries,
    )

    embedded_scripts = {
        name: out_entries[name]["data"]
        for name in expected_changed_entries
    }
    check(
        "embedded_scripts_exact_generated_sources",
        all(
            embedded_scripts[name] == payloads[name]
            for name in expected_changed_entries
        ),
        {
            name: {
                "embedded": sha256_bytes(embedded_scripts[name]),
                "expected": sha256_bytes(payloads[name]),
            }
            for name in expected_changed_entries
        },
    )

    route = embedded_scripts["sbin/y2v36route.sh"]
    guard = embedded_scripts["sbin/y2v40routeguard.sh"]
    early = embedded_scripts["sbin/y2v54earlydiag.sh"]
    scripts_joined = b"\n".join(embedded_scripts.values())

    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    shell_results = {}
    for name, script in embedded_scripts.items():
        extracted = EXTRACTED_DIR / Path(name).name
        extracted.write_bytes(script)
        result = subprocess.run(
            [
                "wsl",
                "-d",
                "Ubuntu",
                "--cd",
                str(ROOT),
                "sh",
                "-n",
                str(extracted.relative_to(ROOT)).replace("\\", "/"),
            ],
            capture_output=True,
            text=True,
        )
        shell_results[name] = {
            "extracted": str(extracted.relative_to(ROOT)).replace("\\", "/"),
            "sha256": sha256(extracted),
            "returncode": result.returncode,
            "stderr": result.stderr.strip(),
        }
    check(
        "all_exact_embedded_shell_scripts_parse",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    unsupported_invocations = (
        b"| head",
        b"\nhead ",
        b" head -",
        b"| cut",
        b"\ncut ",
        b" cut -",
        b"$(expr",
        b"\nexpr ",
    )
    check(
        "unsupported_head_cut_expr_invocations_absent",
        not any(token in scripts_joined for token in unsupported_invocations),
        {
            token.decode("ascii"): scripts_joined.count(token)
            for token in unsupported_invocations
        },
    )
    full_boot_id = (
        b"BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
    )
    check(
        "full_boot_id_without_external_truncation",
        full_boot_id in route
        and full_boot_id in guard
        and full_boot_id in early,
        "route, guard, and early logger use the same full current-boot ID",
    )
    check(
        "builtin_counter_arithmetic_present",
        all(
            token in route
            for token in (
                b"READINESS_ATTEMPT=$((READINESS_ATTEMPT + 1))",
                b"DISPATCH_ATTEMPT=$((DISPATCH_ATTEMPT + 1))",
                b"BOOT_WAIT=$((BOOT_WAIT + 1))",
                b"ELAPSED=$((ELAPSED + 1))",
            )
        )
        and all(
            token in guard
            for token in (
                b"SIGNAL_WAIT=$((SIGNAL_WAIT + 1))",
                b"PROOF_PROBE=$((PROOF_PROBE + 1))",
                b"GUARD_CYCLE=$((GUARD_CYCLE + 1))",
            )
        )
        and b"ELAPSED=$((ELAPSED + 1))" in early,
        "all changed-script counters use shell built-in arithmetic",
    )

    init_environment = out_entries["init.environ.rc"]["data"].decode("ascii")
    init_bootclasspath_line = next(
        line.strip()
        for line in init_environment.splitlines()
        if line.strip().startswith("export BOOTCLASSPATH ")
    )
    init_bootclasspath = init_bootclasspath_line.split(" ", 2)[2]
    canonical_assignment = (
        f'CANONICAL_BOOTCLASSPATH="{init_bootclasspath}"'.encode("ascii")
    )
    check(
        "canonical_bootclasspath_exact_recovery_init_environment",
        canonical_assignment in route
        and canonical_assignment in guard,
        {
            "init_bootclasspath": init_bootclasspath,
            "route_has_exact_value": canonical_assignment in route,
            "guard_has_exact_value": canonical_assignment in guard,
        },
    )
    check(
        "environment_repaired_before_am_clients",
        route.find(b"export BOOTCLASSPATH")
        < route.find(b'am broadcast -a "$ACTION"')
        and guard.find(b"export BOOTCLASSPATH BOOTCLASSPATH_EX")
        < guard.find(b'am start -n "$TARGET_COMPONENT"'),
        "broadcast and reassert clients inherit the repaired environment",
    )
    check(
        "bounded_output_validated_route_dispatch_retained",
        all(
            token in route
            for token in (
                b"MAX_EARLY_DISPATCH_ATTEMPTS=2",
                b"MAX_BOOT_COMPLETED_WAIT=90",
                b'grep -F "Broadcasting:"',
                b'grep -F "Broadcast completed:"',
                b'DISPATCH_PHASE="boot-complete-fallback"',
                b'finish_capture fail-safe route-broadcast-failed',
            )
        )
        and route.count(b'am broadcast -a "$ACTION" --es route "$ROUTE"')
        == 2,
        "V56's bounded output-validated route contract remains exact",
    )

    signal_token = b'route-dispatched-$BOOT_ID-$ROUTE.txt'
    validated_if = (
        b'if [ "$HAS_BROADCASTING" -eq 1 ] && '
        b'[ "$HAS_COMPLETED" -eq 1 ]'
    )
    check(
        "dispatch_signal_created_only_after_validated_success",
        validated_if in route
        and signal_token in route
        and route.find(validated_if)
        < route.find(b"DISPATCH_OK=1")
        < route.find(signal_token)
        and b'broadcast_output_validated=yes' in route,
        "the guard signal follows the output-validated success branch",
    )
    check(
        "guard_requires_matching_current_boot_signal",
        signal_token in guard
        and b'while [ "$SIGNAL_WAIT" -lt 90 ]' in guard
        and b'if [ ! -f "$DISPATCH_SIGNAL" ]' in guard
        and b"reason=current-boot-dispatch-signal-absent" in guard,
        "absent signal exits without stock cleanup",
    )
    check(
        "guard_uses_activity_and_window_foreground_proof",
        all(
            token in guard
            for token in (
                b"dumpsys activity activities",
                b"mResumedActivity|mFocusedActivity",
                b"dumpsys window windows",
                b"mCurrentFocus|mFocusedApp",
                b'TARGET_PACKAGE="org.rockbox"',
                b'TARGET_CLASS="RockboxActivity"',
                b'TARGET_CLASS="Y2BootSettingsActivity"',
                b'grep -F "$TARGET_PACKAGE"',
                b'grep -F "$TARGET_CLASS"',
            )
        ),
        "package/class matching accepts shorthand and expanded components",
    )
    check(
        "guard_proof_sweep_bounded_and_high_frequency",
        b'while [ "$PROOF_PROBE" -lt 60 ]' in guard
        and b"guard=proof-probe" in guard
        and b"9|29)" in guard
        and guard.count(b"sleep 1") == 3,
        "only two proof-loop pauses plus one steady guard-loop pause",
    )
    proof_position = guard.find(b"guard=target-foreground-proved")
    kill_call_position = guard.find(
        b"\nkill_stock_processes\n", proof_position
    )
    check(
        "stock_cleanup_strictly_after_recorded_proof",
        proof_position >= 0
        and kill_call_position > proof_position
        and b'STOCK_PACKAGE="com.innioasis.y2"' in guard
        and b'"$STOCK_PACKAGE"|"$STOCK_PACKAGE":*' in guard
        and b"force-stop" not in guard,
        {
            "proof_position": proof_position,
            "kill_call_position": kill_call_position,
            "force_stop_absent": b"force-stop" not in guard,
        },
    )
    check(
        "guard_reassert_is_logged_and_output_checked",
        all(
            token in guard
            for token in (
                b"guard=target-lost-foreground",
                b'am start -n "$TARGET_COMPONENT"',
                b"has_start_output=",
                b'Starting:|Warning: Activity not started',
                b"guard=request-target-result",
            )
        ),
        "selected activity is reasserted only after an earlier positive proof",
    )

    monitor_loop = route.find(
        b'while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]; do'
    )
    first_focus = route.find(b"CURRENT_FOCUS=$(foreground_snapshot)", monitor_loop)
    first_state = route.find(b'capture_state_sample "$ELAPSED"', monitor_loop)
    check(
        "lightweight_outcome_monitor_precedes_heavy_snapshots",
        route.find(signal_token) < monitor_loop < first_focus < first_state
        and b"capture_full_snapshot post-dispatch" not in route,
        {
            "signal": route.find(signal_token),
            "loop": monitor_loop,
            "focus": first_focus,
            "state": first_state,
        },
    )
    check(
        "route_foreground_match_accepts_expanded_component",
        b'grep -F "org.rockbox" | grep -F "RockboxActivity"' in route
        and b"mResumedActivity|mFocusedActivity" in route
        and b"mCurrentFocus|mFocusedApp" in route,
        "outcome monitor uses package plus class across both manager snapshots",
    )

    route_diagnostic_tokens = (
        b"06-recovery-tool-availability.txt",
        b"07-native-readiness.txt",
        b"08-route-dispatch.txt",
        b"09-route-outcome-timeline.txt",
        b"10-state-timeline.txt",
        b"19-copy-events.txt",
        b"20-logcat-live.txt",
        b"21-input-events-live.txt",
        b"22-filtered-route-logcat.txt",
        b"23-activity-events-live.txt",
        b"30-power-display-window.txt",
        b"31-activity-process-package.txt",
        b"32-properties-storage.txt",
        b"33-dmesg.txt",
        b"34-memory-process.txt",
        b"99-capture-complete.txt",
        b"capture_app_markers",
        b"capture_support_logs",
    )
    check(
        "expanded_route_diagnostic_contract",
        all(token in route for token in route_diagnostic_tokens),
        {
            "missing": [
                token.decode("ascii")
                for token in route_diagnostic_tokens
                if token not in route
            ]
        },
    )
    early_diagnostic_tokens = (
        b"04-recovery-tool-availability.txt",
        b"05-early-timeline.txt",
        b"06-early-copy-events.txt",
        b"20-logcat-early-live.txt",
        b"21-input-events-early-live.txt",
        b"22-activity-events-early-live.txt",
        b"mResumedActivity|mFocusedActivity",
        b"mCurrentFocus|mFocusedApp",
        b"route-dispatched-*.txt",
    )
    check(
        "expanded_early_diagnostic_contract",
        all(token in early for token in early_diagnostic_tokens),
        {
            "missing": [
                token.decode("ascii")
                for token in early_diagnostic_tokens
                if token not in early
            ]
        },
    )
    check(
        "staged_copy_excludes_all_growing_files",
        b"small:20-logcat-live.txt" in route
        and b"small:21-input-events-live.txt" in route
        and b"small:23-activity-events-live.txt" in route
        and b"small:33-dmesg.txt" in route
        and b"small:20-logcat-early-live.txt" in early
        and b"small:21-input-events-early-live.txt" in early
        and b"small:22-activity-events-early-live.txt" in early
        and b"15|60|180|300" in route
        and b"15|60|180|300|600" in early,
        "large live files copy only at bounded full checkpoints",
    )
    check(
        "diagnostic_windows_remain_bounded",
        b"CAPTURE_SECONDS=300" in route
        and b'while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]' in route
        and b"finish_capture full-window monitored-300-seconds" in route
        and b"MAX_SECONDS=600" in early
        and b'while [ "$ELAPSED" -le "$MAX_SECONDS" ]' in early
        and b"completion=bounded-600-seconds" in early,
        "route and independent early capture retain finite windows",
    )

    check(
        "boot_lk_system_exact_v56",
        all(
            (builder.OUT / name).read_bytes() == v56_firmware[name]
            for name in ("lk.bin", "boot.img", "system.img")
        ),
        {
            name: sha256(builder.OUT / name)
            for name in ("lk.bin", "boot.img", "system.img")
        },
    )

    scatter = generic.parse_scatter(
        builder.OUT / "MT6582_Android_scatter.txt"
    )
    layout = (
        v56_validator.v55_validator.v54_validator.v52_validator
        .v47_validator.sparse_layout(builder.OUT / "system.img")
    )
    partition_fit = {
        "lk": (
            (builder.OUT / "lk.bin").stat().st_size,
            int(scatter["UBOOT"]["partition_size"]),
        ),
        "boot": (
            (builder.OUT / "boot.img").stat().st_size,
            int(scatter["BOOTIMG"]["partition_size"]),
        ),
        "recovery": (
            (builder.OUT / "recovery.img").stat().st_size,
            int(scatter["RECOVERY"]["partition_size"]),
        ),
        "system": (
            layout["expanded_size"],
            int(scatter["ANDROID"]["partition_size"]),
        ),
    }
    check(
        "all_images_fit_partitions",
        all(size <= limit for size, limit in partition_fit.values()),
        {
            name: {"size": size, "partition": limit}
            for name, (size, limit) in partition_fit.items()
        },
    )
    check(
        "inherited_system_sparse_valid_no_fill",
        layout["major"] == 1
        and set(layout["chunk_counts"]).issubset({"0xcac1", "0xcac3"})
        and "0xcac1" in layout["chunk_counts"],
        layout,
    )

    generic_result = generic.validate_y2(builder.OUT, builder.OFFICIAL)
    check(
        "generic_firmware_shape_passes",
        generic_result.get("is_y2_package") is True
        and generic_result.get("official_reference_complete") is True
        and generic_result.get("sp_flash_config_ok") is True,
        {
            "is_y2_package": generic_result.get("is_y2_package"),
            "official_reference_complete": generic_result.get(
                "official_reference_complete"
            ),
            "sp_flash_config_ok": generic_result.get("sp_flash_config_ok"),
            "missing_required_files": generic_result.get(
                "missing_required_files", []
            ),
        },
    )

    with tempfile.TemporaryDirectory(prefix="y2-v57-report-") as temp:
        report_extract = Path(temp) / builder.REPORT_JSON
        with zipfile.ZipFile(builder.ZIP) as archive:
            report_extract.write_bytes(archive.read(builder.REPORT_JSON))
        packaged_report = json.loads(
            report_extract.read_text(encoding="utf-8")
        )
    report_changed_files = [
        name
        for name, item in packaged_report["files"].items()
        if not item["matches_v56"]
    ]
    check(
        "packaged_manifest_reports_exact_delta",
        report_changed_files == ["recovery.img"]
        and packaged_report["recovery_image"]["changed_cpio_entries"]
        == expected_changed_entries,
        {
            "changed_firmware_files": report_changed_files,
            "changed_cpio_entries": packaged_report["recovery_image"][
                "changed_cpio_entries"
            ],
        },
    )
    check(
        "packaged_manifest_records_physical_boundary",
        packaged_report["physical_basis"]["v56_stock_gate"] == "passed"
        and "resumed, gained focus" in packaged_report["physical_basis"][
            "v56_rockbox_visible"
        ]
        and "head" in packaged_report["physical_basis"]["v56_guard_failure"]
        and packaged_report["flash_safety"]
        == "Complete ZIP Download Only; never Format All.",
        packaged_report["physical_basis"],
    )

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "build": "y2-v57-focus-proof-guard",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Y2 V57 Structural Validation",
        "",
        f"Overall: {'PASS' if report['passed'] else 'FAIL'}",
        "",
        f"Checks: {report['checks_passed']}/{report['checks_total']}",
        "",
    ]
    for name, item in checks.items():
        lines.append(f"- {'PASS' if item['passed'] else 'FAIL'} `{name}`")
    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
