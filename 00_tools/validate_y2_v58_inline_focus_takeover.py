#!/usr/bin/env python3
"""Validate V58's inline proof ordering, recovery delta, and package safety."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v58-offline-validation"
JSON_OUT = LOG_DIR / "v58-structural-validation.json"
MD_OUT = LOG_DIR / "v58-structural-validation.md"
GENERIC_JSON = LOG_DIR / "v58-generic-firmware-validation.json"
GENERIC_MD = LOG_DIR / "v58-generic-firmware-validation.md"
EXTRACTED_DIR = LOG_DIR / "embedded-scripts"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v58_builder",
    ROOT / "00_tools" / "build_y2_v58_inline_focus_takeover.py",
)
v57_validator = load_module(
    "v57_validator_base",
    ROOT / "00_tools" / "validate_y2_v57_focus_proof_guard.py",
)
generic = v57_validator.generic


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
    parser = builder.v57.v56.v55.v54.v53.v52.v40.v39_builder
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
    check("zip_crc_clean", bad_member is None, bad_member)
    check(
        "zip_members_unique",
        len(names) == len(members),
        {"entries": len(names), "unique": len(members)},
    )
    check(
        "zip_member_set_exact",
        members == expected_members,
        {
            "missing": sorted(expected_members - members),
            "extra": sorted(members - expected_members),
        },
    )
    check(
        "zip_matches_output",
        all(member_hashes[name] == sha256(builder.OUT / name) for name in members),
        "all ZIP members match the output directory",
    )
    check(
        "v57_base_zip_exact",
        sha256(builder.V57_ZIP) == builder.V57_ZIP_SHA256,
        sha256(builder.V57_ZIP),
    )

    with zipfile.ZipFile(builder.V57_ZIP) as base_archive:
        v57_firmware = {
            name: base_archive.read(name)
            for name in builder.FILES
        }
    changed_vs_v57 = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256_bytes(v57_firmware[name])
    ]
    check(
        "firmware_delta_recovery_only",
        changed_vs_v57 == ["recovery.img"],
        changed_vs_v57,
    )

    base_parts, base_label, base_entries = cpio_details(
        v57_firmware["recovery.img"]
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
    expected_ramdisk_fields = {"ramdisk", "ramdisk_size", "image_id"}
    static_headers_exact = (
        set(base_parts) == set(out_parts)
        and all(
            base_parts[name] == out_parts[name]
            for name in base_parts
            if name not in expected_ramdisk_fields
        )
    )
    check(
        "recovery_kernel_static_header_label_exact_v57",
        static_headers_exact
        and out_parts["kernel"] == base_parts["kernel"]
        and out_label == base_label,
        {
            "static_header_fields_exact": static_headers_exact,
            "kernel_sha256": sha256_bytes(out_parts["kernel"]),
            "mtk_label": out_label,
        },
    )
    unchanged_critical = ["init.rc", "init.environ.rc", "sbin/y2v39usbguard.sh"]
    check(
        "recovery_init_environment_usb_exact_v57",
        all(
            entry_signature(out_entries[name])
            == entry_signature(base_entries[name])
            for name in unchanged_critical
        ),
        unchanged_critical,
    )

    embedded_scripts = {
        name: out_entries[name]["data"]
        for name in expected_changed_entries
    }
    check(
        "embedded_scripts_exact_generated_sources",
        all(embedded_scripts[name] == payloads[name] for name in payloads),
        {
            name: {
                "embedded": sha256_bytes(embedded_scripts[name]),
                "generated": sha256_bytes(payloads[name]),
            }
            for name in payloads
        },
    )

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
            "path": str(extracted.relative_to(ROOT)).replace("\\", "/"),
            "sha256": sha256(extracted),
            "returncode": result.returncode,
            "stderr": result.stderr.strip(),
        }
    check(
        "all_exact_embedded_shell_scripts_parse",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    route = embedded_scripts["sbin/y2v36route.sh"]
    guard = embedded_scripts["sbin/y2v40routeguard.sh"]
    early = embedded_scripts["sbin/y2v54earlydiag.sh"]
    scripts_joined = b"\n".join(embedded_scripts.values())
    check(
        "v58_identity_and_current_debug_roots_exact",
        all(
            b'y2-v58-inline-focus-takeover' in script
            and b"/data/local/tmp/Y2_V58_DEBUG" in script
            for script in embedded_scripts.values()
        )
        and b"/Y2_V57_DEBUG/$SESSION" not in route
        and b"/Y2_V57_DEBUG/$SESSION" not in early,
        "all scripts use V58 current output; route alone retains explicit V57 inheritance",
    )
    unsupported = (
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
        not any(token in scripts_joined for token in unsupported),
        {token.decode("ascii"): scripts_joined.count(token) for token in unsupported},
    )
    full_boot_id = b"BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
    check(
        "full_current_boot_id_in_all_scripts",
        all(full_boot_id in script for script in embedded_scripts.values()),
        "route, guard, and early logger use the full boot ID",
    )

    init_environment = out_entries["init.environ.rc"]["data"].decode("ascii")
    init_bootclasspath_line = next(
        line.strip()
        for line in init_environment.splitlines()
        if line.strip().startswith("export BOOTCLASSPATH ")
    )
    init_bootclasspath = init_bootclasspath_line.split(" ", 2)[2]
    canonical = f'CANONICAL_BOOTCLASSPATH="{init_bootclasspath}"'.encode("ascii")
    check(
        "canonical_bootclasspath_exact_recovery_environment",
        canonical in route and canonical in guard,
        init_bootclasspath,
    )
    check(
        "environment_repaired_before_all_am_clients",
        route.find(b"export BOOTCLASSPATH")
        < route.find(b'am broadcast -a "$ACTION"')
        < route.find(b'am start -n "$TARGET_COMPONENT"')
        and guard.find(b"export BOOTCLASSPATH BOOTCLASSPATH_EX")
        < guard.find(b'am start -n "$TARGET_COMPONENT"'),
        "broadcast, inline reassert, and guard reassert inherit the repaired environment",
    )
    check(
        "bounded_output_validated_dispatch_retained",
        all(
            token in route
            for token in (
                b"MAX_EARLY_DISPATCH_ATTEMPTS=2",
                b"MAX_BOOT_COMPLETED_WAIT=90",
                b'grep -F "Broadcasting:"',
                b'grep -F "Broadcast completed:"',
                b'DISPATCH_PHASE="boot-complete-fallback"',
                b"finish_capture fail-safe route-broadcast-failed",
            )
        )
        and route.count(b'am broadcast -a "$ACTION" --es route "$ROUTE"') == 2,
        "V57 delivery validation and bounded fallback remain",
    )
    signal_token = b'route-dispatched-$BOOT_ID-$ROUTE.txt'
    check(
        "current_boot_dispatch_signal_precedes_inline_action",
        signal_token in route
        and route.find(signal_token)
        < route.find(b"INLINE_LOG=")
        < route.find(b'while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]'),
        {
            "signal": route.find(signal_token),
            "inline_log": route.find(b"INLINE_LOG="),
            "monitor": route.find(b'while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]'),
        },
    )
    check(
        "route_supports_exact_rockbox_and_settings_targets",
        all(
            token in route
            for token in (
                b'TARGET_CLASS="RockboxActivity"',
                b'TARGET_COMPONENT="org.rockbox/.RockboxActivity"',
                b'TARGET_CLASS="Y2BootSettingsActivity"',
                b'TARGET_COMPONENT="org.rockbox/.Y2BootSettingsActivity"',
            )
        ),
        "both alternate routes use selected-target proof",
    )
    check(
        "same_snapshot_activity_and_window_target_proof",
        all(
            token in route
            for token in (
                b"dumpsys activity activities",
                b"mResumedActivity|mFocusedActivity",
                b"dumpsys window windows",
                b"mCurrentFocus|mFocusedApp",
                b'grep -F "$TARGET_PACKAGE"',
                b'grep -F "$TARGET_CLASS"',
                b'if snapshot_has_target "$CURRENT_FOCUS"; then',
            )
        ),
        "package and class must match the same combined manager snapshot",
    )

    proof_pos = route.find(b"inline=target-foreground-proved")
    kill_call_pos = route.find(b"\n            kill_stock_processes_inline", proof_pos)
    reassert_pos = route.find(b'am start -n "$TARGET_COMPONENT"', kill_call_pos)
    heavy_pos = route.find(
        b"capture_full_snapshot target-first-foreground-after-inline-takeover",
        reassert_pos,
    )
    check(
        "inline_action_strictly_proof_kill_reassert_then_heavy_capture",
        0 <= proof_pos < kill_call_pos < reassert_pos < heavy_pos,
        {
            "proof": proof_pos,
            "kill": kill_call_pos,
            "reassert": reassert_pos,
            "heavy_capture": heavy_pos,
        },
    )
    branch_pos = route.find(b'if snapshot_has_target "$CURRENT_FOCUS"; then')
    branch_end = route.find(b"\n    SHOULD_SAMPLE=0", branch_pos)
    check(
        "stock_action_is_nested_only_inside_positive_target_branch",
        branch_pos < proof_pos < kill_call_pos < reassert_pos < branch_end
        and route.count(b"\n            kill_stock_processes_inline") == 1,
        {
            "branch": branch_pos,
            "branch_end": branch_end,
            "cleanup_call_count": route.count(
                b"\n            kill_stock_processes_inline"
            ),
        },
    )
    check(
        "exact_process_only_cleanup_no_package_mutation",
        b'STOCK_PACKAGE="com.innioasis.y2"' in route
        and route.count(b'"$STOCK_PACKAGE"|"$STOCK_PACKAGE":*') >= 2
        and b'kill -9 "$PID"' in route
        and b"force-stop" not in scripts_joined
        and b"pm disable" not in scripts_joined,
        "only exact running process names can be killed",
    )
    check(
        "inline_reassert_output_is_recorded_and_validated",
        all(
            token in route
            for token in (
                b"inline=target-reassert",
                b"has_start_output=",
                b'Starting:|Warning: Activity not started',
                b'cat "$INLINE_AM_RESULT"',
            )
        ),
        "the explicit selected-target reassert result and output are retained",
    )
    check(
        "dedicated_inline_takeover_evidence_contract",
        all(
            token in route
            for token in (
                b'inline-takeover-$BOOT_ID-$ROUTE.txt',
                b"inline=target-foreground-proved",
                b"inline=stock-processes-before-cleanup",
                b"action=kill-exact-process",
                b"action=kill-result",
                b"post-action foreground",
                b"post-action exact stock processes",
            )
        ),
        "proof, exact action, result, reassert, and post-state are logged",
    )

    guard_proof = guard.find(b"guard=target-foreground-proved")
    guard_kill = guard.find(b"\nkill_stock_processes\n", guard_proof)
    check(
        "separate_guard_safety_and_reassertion_retained",
        signal_token in guard
        and b'while [ "$PROOF_PROBE" -lt 60 ]' in guard
        and 0 <= guard_proof < guard_kill
        and b'"$STOCK_PACKAGE"|"$STOCK_PACKAGE":*' in guard
        and b"guard=target-lost-foreground" in guard
        and b'am start -n "$TARGET_COMPONENT"' in guard,
        "V57's independently gated fallback guard remains",
    )
    check(
        "guard_ingests_inline_takeover_record",
        b'inline-takeover-$BOOT_ID-$ROUTE.txt' in guard
        and b"inline takeover evidence at guard signal confirmation" in guard,
        "guard trace carries the route action record",
    )

    route_diagnostics = (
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
    )
    check(
        "deep_route_diagnostics_retained",
        all(token in route for token in route_diagnostics),
        [token.decode("ascii") for token in route_diagnostics if token not in route],
    )
    early_diagnostics = (
        b"04-recovery-tool-availability.txt",
        b"05-early-timeline.txt",
        b"06-early-copy-events.txt",
        b"20-logcat-early-live.txt",
        b"21-input-events-early-live.txt",
        b"22-activity-events-early-live.txt",
        b"mResumedActivity|mFocusedActivity",
        b"mCurrentFocus|mFocusedApp",
    )
    check(
        "deep_independent_early_diagnostics_retained",
        all(token in early for token in early_diagnostics),
        [token.decode("ascii") for token in early_diagnostics if token not in early],
    )
    check(
        "inline_evidence_copied_by_route_and_early_collectors",
        b'"$DATA_ROOT"/inline-takeover-*.txt' in route
        and b'"$DATA_ROOT"/inline-takeover-*.txt' in early
        and b'"$INHERITED_V57_ROOT"/inline-takeover-*.txt' in route,
        "current V58 and inherited V57 action evidence are preserved",
    )
    check(
        "staged_copy_excludes_all_growing_files",
        all(
            token in route
            for token in (
                b"small:20-logcat-live.txt",
                b"small:21-input-events-live.txt",
                b"small:23-activity-events-live.txt",
                b"small:33-dmesg.txt",
                b"15|60|180|300",
            )
        )
        and all(
            token in early
            for token in (
                b"small:20-logcat-early-live.txt",
                b"small:21-input-events-early-live.txt",
                b"small:22-activity-events-early-live.txt",
                b"15|60|180|300|600",
            )
        ),
        "large live files copy only at bounded full checkpoints",
    )
    check(
        "diagnostic_windows_remain_bounded",
        b"CAPTURE_SECONDS=300" in route
        and b"finish_capture full-window monitored-300-seconds" in route
        and b"MAX_SECONDS=600" in early
        and b"completion=bounded-600-seconds" in early,
        "route and independent early capture retain finite windows",
    )

    check(
        "boot_lk_system_exact_v57",
        all(
            (builder.OUT / name).read_bytes() == v57_firmware[name]
            for name in ("lk.bin", "boot.img", "system.img")
        ),
        {
            name: sha256(builder.OUT / name)
            for name in ("lk.bin", "boot.img", "system.img")
        },
    )
    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    layout = (
        v57_validator.v56_validator.v55_validator.v54_validator.v52_validator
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
        "generic_firmware_shape_official_reference_and_flash_config_pass",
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

    with tempfile.TemporaryDirectory(prefix="y2-v58-report-") as temp:
        report_path = Path(temp) / builder.REPORT_JSON
        with zipfile.ZipFile(builder.ZIP) as archive:
            report_path.write_bytes(archive.read(builder.REPORT_JSON))
        packaged_report = json.loads(report_path.read_text(encoding="utf-8"))
    report_changed = [
        name
        for name, item in packaged_report["files"].items()
        if not item["matches_v57"]
    ]
    check(
        "packaged_manifest_reports_exact_delta",
        report_changed == ["recovery.img"]
        and packaged_report["recovery_image"]["changed_cpio_entries"]
        == expected_changed_entries,
        {
            "changed_firmware_files": report_changed,
            "changed_cpio_entries": packaged_report["recovery_image"][
                "changed_cpio_entries"
            ],
        },
    )
    check(
        "packaged_manifest_records_v57_physical_boundary",
        packaged_report["physical_basis"]["v57_stock_gate"] == "passed"
        and "586 ms" in packaged_report["physical_basis"]["v57_race"]
        and "91 ms" in packaged_report["physical_basis"]["v57_race"]
        and "48/48" in packaged_report["physical_basis"]["v57_sd_evidence"]
        and packaged_report["flash_safety"]
        == "Complete ZIP Download Only; never Format All.",
        packaged_report["physical_basis"],
    )

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    GENERIC_JSON.write_text(
        json.dumps(generic_result, indent=2) + "\n", encoding="utf-8"
    )
    GENERIC_MD.write_text(
        generic.render_markdown(generic_result), encoding="utf-8"
    )
    report = {
        "build": "y2-v58-inline-focus-takeover",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Y2 V58 Structural Validation",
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
