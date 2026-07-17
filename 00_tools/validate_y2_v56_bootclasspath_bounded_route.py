#!/usr/bin/env python3
"""Validate V56's recovery-only environment, bounds, diagnostics, and safety."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v56-offline-validation"
JSON_OUT = LOG_DIR / "v56-structural-validation.json"
MD_OUT = LOG_DIR / "v56-structural-validation.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v56_builder",
    ROOT / "00_tools" / "build_y2_v56_bootclasspath_bounded_route.py",
)
v55_validator = load_module(
    "v55_validator_base",
    ROOT / "00_tools" / "validate_y2_v55_native_readiness_route.py",
)
generic = v55_validator.generic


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
    _, cpio, label = (
        builder.v55.v54.v53.v52.v40.v39_builder.parse_mtk_ramdisk(
            parts["ramdisk"]
        )
    )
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

    with zipfile.ZipFile(builder.V55_ZIP) as base_archive:
        v55_firmware = {
            name: base_archive.read(name)
            for name in builder.FILES
        }
    changed_vs_v55 = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256_bytes(v55_firmware[name])
    ]
    check(
        "firmware_delta_recovery_only",
        changed_vs_v55 == ["recovery.img"],
        changed_vs_v55,
    )
    check(
        "v55_base_zip_exact",
        sha256(builder.V55_ZIP) == builder.V55_ZIP_SHA256,
        sha256(builder.V55_ZIP),
    )

    base_parts, base_label, base_entries = cpio_details(
        v55_firmware["recovery.img"]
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
    expected_changed_entries = sorted(builder.SCRIPT_INPUTS)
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
        "recovery_kernel_static_header_label_exact_v55",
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
        "recovery_init_environment_usb_exact_v55",
        all(
            entry_signature(out_entries[name])
            == entry_signature(base_entries[name])
            for name in unchanged_critical_entries
        ),
        unchanged_critical_entries,
    )

    embedded_scripts = {
        name: out_entries[name]["data"]
        for name in builder.SCRIPT_INPUTS
    }
    expected_scripts = {
        name: builder.script_bytes(source)
        for name, source in builder.SCRIPT_INPUTS.items()
    }
    check(
        "embedded_scripts_exact_sources",
        all(
            embedded_scripts[name] == expected_scripts[name]
            for name in builder.SCRIPT_INPUTS
        ),
        {
            name: {
                "embedded": sha256_bytes(embedded_scripts[name]),
                "source": sha256_bytes(expected_scripts[name]),
            }
            for name in builder.SCRIPT_INPUTS
        },
    )

    route = embedded_scripts["sbin/y2v36route.sh"]
    guard = embedded_scripts["sbin/y2v40routeguard.sh"]
    early = embedded_scripts["sbin/y2v54earlydiag.sh"]
    scripts_joined = b"\n".join(embedded_scripts.values())
    check(
        "external_expr_absent_from_all_changed_scripts",
        b"expr " not in scripts_joined
        and b"$(expr" not in scripts_joined,
        "all affected counters use shell built-in arithmetic",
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
        and b"WAIT_SECONDS=$((WAIT_SECONDS + 1))" in guard
        and b"GUARD_CYCLE=$((GUARD_CYCLE + 1))" in guard
        and b"ELAPSED=$((ELAPSED + 1))" in early,
        "route, guard, and early diagnostic counters are explicit",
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
        "route broadcast and guard reassert inherit the repaired environment",
    )
    check(
        "environment_and_command_audit_contract",
        all(
            token in route
            for token in (
                b"05-route-environment.txt",
                b"05-route-environment.bin",
                b"06-bootclasspath-command-audit.txt",
                b"printenv",
                b"/system/bin/am",
                b"/system/bin/app_process",
                b"canonical_bootclasspath=",
            )
        )
        and all(
            token in early
            for token in (
                b"04-environment-process-memory.txt",
                b"04-environment.bin",
                b"printenv",
                b"/proc/meminfo",
            )
        ),
        "inherited/effective environment, executable, jar, process, and memory evidence",
    )

    check(
        "native_receiver_readiness_precedes_dispatch",
        route.find(b"service check package")
        < route.find(b'am broadcast -a "$ACTION"')
        and route.find(b"dumpsys package org.rockbox")
        < route.find(b'am broadcast -a "$ACTION"')
        and b"org.rockbox/.Y2FirmwareRouteReceiver" in route,
        "native services and registered receiver are required before dispatch",
    )
    check(
        "storage_observed_not_early_dispatch_blocker",
        b"storage_is_not_dispatch_blocker=RockboxActivity has a bounded 20-second storage gate"
        in route
        and b"primary_storage=$PRIMARY_STORAGE" in route
        and b"rockbox_storage_is_mounted" not in route
        and b"STORAGE_SPIN" not in route,
        "storage state is recorded while the existing activity owns its bounded gate",
    )
    check(
        "bounded_output_validated_dispatch_and_fallback",
        all(
            token in route
            for token in (
                b"MAX_EARLY_DISPATCH_ATTEMPTS=2",
                b"MAX_BOOT_COMPLETED_WAIT=90",
                b'grep -F "Broadcasting:"',
                b'grep -F "Broadcast completed:"',
                b'DISPATCH_PHASE="boot-complete-fallback"',
                b'getprop sys.boot_completed',
                b'finish_capture fail-safe route-broadcast-failed',
            )
        )
        and route.count(b'am broadcast -a "$ACTION" --es route "$ROUTE"')
        == 2,
        "two bounded early attempts and one bounded boot-complete fallback path",
    )
    check(
        "wrapper_exit_code_not_treated_as_success",
        b'if [ "$HAS_BROADCASTING" -eq 1 ] && [ "$HAS_COMPLETED" -eq 1 ]'
        in route
        and b'if [ "$WRAPPER_RESULT" -eq 0 ]' not in route,
        "V55 proved the wrapper exit code alone is unreliable",
    )

    diagnostic_tokens = (
        b"07-native-readiness.txt",
        b"08-route-dispatch.txt",
        b"09-route-outcome-timeline.txt",
        b"10-state-timeline.txt",
        b"19-copy-events.txt",
        b"20-logcat-live.txt",
        b"21-input-events-live.txt",
        b"22-filtered-route-logcat.txt",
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
        all(token in route for token in diagnostic_tokens),
        {
            "missing": [
                token.decode("ascii")
                for token in diagnostic_tokens
                if token not in route
            ]
        },
    )
    check(
        "staged_copy_avoids_continuous_large_file_storm",
        b'case "$MODE:$NAME"' in route
        and b"small:20-logcat-live.txt" in route
        and b"small:21-input-events-live.txt" in route
        and b"small:33-dmesg.txt" in route
        and b"15|60|180|300" in route
        and b'copy_all_storage full' in route,
        "small checkpoints exclude growing large files; full copies are bounded",
    )
    check(
        "route_capture_window_bounded",
        b"CAPTURE_SECONDS=300" in route
        and b'while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]' in route
        and b"finish_capture full-window monitored-300-seconds" in route,
        "route diagnostics stop after 300 monitored seconds",
    )
    check(
        "early_capture_window_bounded",
        b"MAX_SECONDS=600" in early
        and b'while [ "$ELAPSED" -le "$MAX_SECONDS" ]' in early
        and b"completion=bounded-600-seconds" in early,
        "early diagnostics stop after 600 seconds",
    )
    check(
        "guard_fail_safe_and_counter_diagnostics",
        all(
            token in guard
            for token in (
                b'while [ "$WAIT_SECONDS" -lt 90 ]',
                b"guard=wait waited_seconds=",
                b"guard=exit-without-kill reason=target-never-foreground",
                b"guard=target-confirmed",
                b"kill_stock_processes",
                b"has_start_output=",
            )
        ),
        "guard cannot clean stock until target focus is proved",
    )

    shell_results = {}
    for source in builder.SCRIPT_INPUTS.values():
        result = subprocess.run(
            [
                "wsl",
                "-d",
                "Ubuntu",
                "--cd",
                str(ROOT),
                "sh",
                "-n",
                str(source.relative_to(ROOT)).replace("\\", "/"),
            ],
            capture_output=True,
            text=True,
        )
        shell_results[str(source.relative_to(ROOT))] = {
            "returncode": result.returncode,
            "stderr": result.stderr.strip(),
        }
    check(
        "all_changed_shell_sources_parse",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    check(
        "boot_lk_system_exact_v55",
        all(
            (builder.OUT / name).read_bytes() == v55_firmware[name]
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
        v55_validator.v54_validator.v52_validator.v47_validator.sparse_layout(
            builder.OUT / "system.img"
        )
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

    with tempfile.TemporaryDirectory(prefix="y2-v56-report-") as temp:
        report_extract = Path(temp) / builder.REPORT_JSON
        with zipfile.ZipFile(builder.ZIP) as archive:
            report_extract.write_bytes(archive.read(builder.REPORT_JSON))
        packaged_report = json.loads(
            report_extract.read_text(encoding="utf-8")
        )
    report_changed_files = [
        name
        for name, item in packaged_report["files"].items()
        if not item["matches_v55"]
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

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "build": "y2-v56-bootclasspath-bounded-route",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Y2 V56 Structural Validation",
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
