#!/usr/bin/env python3
"""Validate V55 recovery-only native readiness and complete-package safety."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v55-offline-validation"
JSON_OUT = LOG_DIR / "v55-structural-validation.json"
MD_OUT = LOG_DIR / "v55-structural-validation.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v55_builder",
    ROOT / "00_tools" / "build_y2_v55_native_readiness_route.py",
)
v54_validator = load_module(
    "v54_validator_base",
    ROOT / "00_tools" / "validate_y2_v54_prehome_route.py",
)
generic = v54_validator.generic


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
    _, cpio, label = builder.v54.v53.v52.v40.v39_builder.parse_mtk_ramdisk(
        parts["ramdisk"]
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

    expected_members = set(builder.FILES) | {builder.REPORT_JSON, builder.REPORT_MD}
    with zipfile.ZipFile(builder.ZIP) as archive:
        names = archive.namelist()
        members = set(names)
        bad_member = archive.testzip()
        member_hashes = {name: sha256_bytes(archive.read(name)) for name in names}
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
        all(member_hashes[name] == sha256(builder.OUT / name) for name in members),
        "all ZIP members match the output directory",
    )

    with zipfile.ZipFile(builder.V54_ZIP) as base_archive:
        v54_firmware = {
            name: base_archive.read(name)
            for name in builder.FILES
        }
    changed_vs_v54 = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256_bytes(v54_firmware[name])
    ]
    check(
        "firmware_delta_recovery_only",
        changed_vs_v54 == ["recovery.img"],
        changed_vs_v54,
    )
    check(
        "v54_base_zip_exact",
        sha256(builder.V54_ZIP) == builder.V54_ZIP_SHA256,
        sha256(builder.V54_ZIP),
    )

    v54_recovery = v54_firmware["recovery.img"]
    v55_recovery = (builder.OUT / "recovery.img").read_bytes()
    base_parts, base_label, base_entries = cpio_details(v54_recovery)
    out_parts, out_label, out_entries = cpio_details(v55_recovery)
    changed_entries = sorted(
        name
        for name in set(base_entries) | set(out_entries)
        if name not in base_entries
        or name not in out_entries
        or entry_signature(base_entries[name]) != entry_signature(out_entries[name])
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
        "recovery_cpio_delta_route_script_only",
        changed_entries == [builder.ROUTE_PATH],
        changed_entries,
    )
    check(
        "recovery_kernel_static_header_label_exact_v54",
        non_ramdisk_headers_exact
        and out_parts["kernel"] == base_parts["kernel"]
        and out_label == base_label,
        {
            "static_header_fields_exact": non_ramdisk_headers_exact,
            "expected_changed_header_fields": sorted(
                expected_ramdisk_header_fields
            ),
            "kernel_sha256": sha256_bytes(out_parts["kernel"]),
            "mtk_label": out_label,
        },
    )
    unchanged_critical_entries = [
        "init.rc",
        "sbin/y2v40routeguard.sh",
        "sbin/y2v54earlydiag.sh",
        "sbin/y2v39usbguard.sh",
    ]
    check(
        "recovery_init_guard_early_usb_exact_v54",
        all(
            entry_signature(out_entries[name]) == entry_signature(base_entries[name])
            for name in unchanged_critical_entries
        ),
        unchanged_critical_entries,
    )
    route = out_entries[builder.ROUTE_PATH]["data"]
    expected_route = builder.script_bytes(builder.ROUTE_SOURCE)
    check(
        "embedded_route_script_exact_source",
        route == expected_route,
        {
            "embedded_sha256": sha256_bytes(route),
            "source_sha256": sha256_bytes(expected_route),
        },
    )

    required_route_tokens = (
        b"Y2_V55_DEBUG",
        b"service check package",
        b"service check activity",
        b"dumpsys package org.rockbox",
        b"org.rockbox/.Y2FirmwareRouteReceiver",
        b"rockbox_storage_is_mounted",
        b"done < /proc/mounts",
        b"STORAGE_SPIN_LIMIT=100000",
        b"STORAGE_SPIN=$((STORAGE_SPIN + 1))",
        b"readiness=proven",
        b"readiness=native-service-timeout",
        b"readiness=rockbox-storage-timeout",
        b"exit-without-broadcast-or-stock-cleanup",
        b"MAX_BROADCAST_ATTEMPTS=5",
        b'am broadcast -a "$ACTION" --es route "$ROUTE"',
        b"dispatch=success",
        b"dispatch=failed",
        b"copy_all_storage",
        b"inherited-v54-guard-rockbox.txt",
    )
    check(
        "native_readiness_and_dispatch_contract",
        all(token in route for token in required_route_tokens),
        {
            "missing_tokens": [
                token.decode("ascii")
                for token in required_route_tokens
                if token not in route
            ]
        },
    )
    check(
        "early_java_pm_probe_absent",
        b"pm path" not in route
        and b"\npm " not in route
        and b"\tpm " not in route,
        "no Java pm client is invoked by the V55 early route script",
    )
    check(
        "readiness_precedes_broadcast",
        route.find(b"service check package")
        < route.find(b'am broadcast -a "$ACTION" --es route "$ROUTE"')
        and route.find(b"readiness=proven")
        < route.find(b'am broadcast -a "$ACTION" --es route "$ROUTE"'),
        "native readiness is proven and copied before the broadcast loop",
    )
    check(
        "fail_safe_paths_copy_before_exit",
        route.count(b"finish_early") >= 3
        and b'finish_early "native-readiness-timeout"' in route
        and b'finish_early "native-storage-timeout"' in route
        and b'finish_early "route-broadcast-failed"' in route,
        "readiness and broadcast failure paths preserve evidence and leave guard safe",
    )

    shell_result = subprocess.run(
        [
            "wsl",
            "-d",
            "Ubuntu",
            "--cd",
            str(ROOT),
            "sh",
            "-n",
            str(builder.ROUTE_SOURCE.relative_to(ROOT)).replace("\\", "/"),
        ],
        capture_output=True,
        text=True,
    )
    check(
        "route_shell_source_parses",
        shell_result.returncode == 0,
        {
            "returncode": shell_result.returncode,
            "stderr": shell_result.stderr.strip(),
        },
    )

    check(
        "boot_lk_system_exact_v54",
        all(
            (builder.OUT / name).read_bytes() == v54_firmware[name]
            for name in ("lk.bin", "boot.img", "system.img")
        ),
        {
            name: sha256(builder.OUT / name)
            for name in ("lk.bin", "boot.img", "system.img")
        },
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    layout = v54_validator.v52_validator.v47_validator.sparse_layout(
        builder.OUT / "system.img"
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
        "all_changed_images_fit_partitions",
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

    with tempfile.TemporaryDirectory(prefix="y2-v55-report-") as temp:
        report_extract = Path(temp) / builder.REPORT_JSON
        with zipfile.ZipFile(builder.ZIP) as archive:
            report_extract.write_bytes(archive.read(builder.REPORT_JSON))
        packaged_report = json.loads(report_extract.read_text(encoding="utf-8"))
    check(
        "packaged_manifest_reports_recovery_only",
        [
            name
            for name, item in packaged_report["files"].items()
            if not item["matches_v54"]
        ]
        == ["recovery.img"]
        and packaged_report["recovery_image"]["changed_cpio_entries"]
        == [builder.ROUTE_PATH],
        {
            "changed_firmware_files": [
                name
                for name, item in packaged_report["files"].items()
                if not item["matches_v54"]
            ],
            "changed_cpio_entries": packaged_report["recovery_image"][
                "changed_cpio_entries"
            ],
        },
    )

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "build": "y2-v55-native-readiness-route",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V55 Structural Validation",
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
