#!/usr/bin/env python3
"""Validate V64's USB-session latch, diagnostics, and exact firmware delta."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v64-offline-validation"
JSON_OUT = LOG_DIR / "v64-structural-validation.json"
MD_OUT = LOG_DIR / "v64-structural-validation.md"
GENERIC_JSON = LOG_DIR / "v64-generic-firmware-validation.json"
GENERIC_MD = LOG_DIR / "v64-generic-firmware-validation.md"
EXTRACTED_DIR = LOG_DIR / "embedded-scripts"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v64_builder",
    ROOT / "00_tools" / "build_y2_v64_usb_session_latch.py",
)
v63_validator = load_module(
    "v63_validator_base",
    ROOT / "00_tools" / "validate_y2_v63_usb_return_hardening.py",
)
generic = v63_validator.generic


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
    parser = builder.recovery_parser()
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
        member_hashes = {name: sha256_bytes(archive.read(name)) for name in names}
    check("zip_crc_clean", bad_member is None, bad_member)
    check(
        "zip_members_unique_and_exact",
        len(names) == len(members) and members == expected_members,
        {
            "entries": len(names),
            "missing": sorted(expected_members - members),
            "extra": sorted(members - expected_members),
        },
    )
    check(
        "zip_matches_output",
        all(member_hashes[name] == sha256(builder.OUT / name) for name in members),
        "all packaged members match the output directory",
    )
    check(
        "v63_base_zip_exact",
        sha256(builder.V63_ZIP) == builder.V63_ZIP_SHA256,
        sha256(builder.V63_ZIP),
    )

    with zipfile.ZipFile(builder.V63_ZIP) as base_archive:
        base_firmware = {name: base_archive.read(name) for name in builder.FILES}
    changed_vs_v63 = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256_bytes(base_firmware[name])
    ]
    check("firmware_delta_recovery_only", changed_vs_v63 == ["recovery.img"], changed_vs_v63)

    base_parts, base_label, base_entries = cpio_details(base_firmware["recovery.img"])
    out_parts, out_label, out_entries = cpio_details(
        (builder.OUT / "recovery.img").read_bytes()
    )
    payloads = builder.script_payloads()
    expected_changed_entries = sorted(payloads)
    changed_entries = sorted(
        name
        for name in set(base_entries) | set(out_entries)
        if name not in base_entries
        or name not in out_entries
        or entry_signature(base_entries[name]) != entry_signature(out_entries[name])
    )
    check(
        "recovery_cpio_delta_three_scripts_only",
        changed_entries == expected_changed_entries,
        changed_entries,
    )
    static_headers_exact = (
        set(base_parts) == set(out_parts)
        and all(
            base_parts[name] == out_parts[name]
            for name in base_parts
            if name not in {"ramdisk", "ramdisk_size", "image_id"}
        )
    )
    check(
        "recovery_kernel_static_header_label_exact_v63",
        static_headers_exact
        and out_parts["kernel"] == base_parts["kernel"]
        and out_label == base_label,
        {"static_headers": static_headers_exact, "mtk_label": out_label},
    )
    check(
        "recovery_init_environment_usb_launcher_exact_v63",
        all(
            entry_signature(out_entries[name]) == entry_signature(base_entries[name])
            for name in ("init.rc", "init.environ.rc", "sbin/y2v39usbguard.sh")
        ),
        ["init.rc", "init.environ.rc", "sbin/y2v39usbguard.sh"],
    )

    embedded_scripts = {
        name: out_entries[name]["data"] for name in expected_changed_entries
    }
    check(
        "embedded_scripts_exact_generated_sources",
        all(embedded_scripts[name] == payloads[name] for name in payloads),
        {name: sha256_bytes(data) for name, data in embedded_scripts.items()},
    )
    check(
        "v64_identity_and_debug_roots_exact",
        all(
            b"y2-v64-usb-session-latch" in script
            and b"/data/local/tmp/Y2_V64_DEBUG" in script
            and b"Y2_V63_DEBUG" not in script
            for script in embedded_scripts.values()
        ),
        "all changed scripts use the V64 identity",
    )

    guard = embedded_scripts[builder.ROUTE_GUARD]
    latch_tokens = (
        b"USB_SESSION_LATCHED=0",
        b"USB_SESSION_LATCHED=1",
        b"USB_CABLE_NOW=0",
        b"guard=usb-session action=latched",
        b'arm_post_usb_fast_window "cable-disconnected"',
        b'arm_post_usb_fast_window "activity-closed-cable-still-active"',
        b"session-latched-disconnect-rearm-plus-bounded-rapid-focus-guard",
    )
    check(
        "usb_session_latch_and_disconnect_rearm_present",
        all(token in guard for token in latch_tokens),
        {token.decode("ascii"): guard.count(token) for token in latch_tokens},
    )
    check(
        "disconnect_rearm_is_bounded_and_idle_cadence_retained",
        b"POST_USB_FAST_SECONDS=8" in guard
        and b"POST_USB_FAST_UNTIL" in guard
        and b"else\n        sleep 1\n    fi\ndone" in guard,
        "bounded rapid window plus one-second idle cadence",
    )

    early = embedded_scripts[builder.EARLY_DIAG]
    capture_tokens = (
        b"MAX_SECONDS=1200",
        b"capture_window_seconds=$MAX_SECONDS",
        b"900|1200",
        b"completion=bounded-1200-seconds",
    )
    check(
        "early_diagnostics_cover_twenty_minutes",
        all(token in early for token in capture_tokens),
        {token.decode("ascii"): early.count(token) for token in capture_tokens},
    )

    scripts_joined = b"\n".join(embedded_scripts.values())
    retained_tokens = (
        b"preserve-stock-processes-never-kill-allow-one-home-idle-bridge",
        b"NATURAL_BRIDGE_WAIT=8",
        b"power=not-awake-or-screen-off action=hold-for-sleep",
        b"usb_policy=preserve-systemui-usb-storage-activity-while-cable-active",
        b"guard=usb-storage-foreground",
        b'request_target "steady-guard-awake-focus-loss"',
    )
    check(
        "v63_boot_sleep_usb_and_idle_contract_retained",
        all(token in scripts_joined for token in retained_tokens),
        {token.decode("ascii"): scripts_joined.count(token) for token in retained_tokens},
    )
    forbidden = (
        b'kill -9 "$PID"',
        b"kill-exact-process",
        b"force-stop",
        b"pm disable",
        b"pm clear",
        b"setprop sys.boot_completed",
    )
    check(
        "no_stock_process_kill_package_mutation_or_boot_forgery",
        not any(token in scripts_joined for token in forbidden),
        {token.decode("ascii"): scripts_joined.count(token) for token in forbidden},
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
            "returncode": result.returncode,
            "stderr": result.stderr.strip(),
            "sha256": sha256(extracted),
        }
    check(
        "all_exact_embedded_shell_scripts_parse",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    check(
        "lk_boot_system_userdata_exact_v63",
        all(
            (builder.OUT / name).read_bytes() == base_firmware[name]
            for name in ("lk.bin", "boot.img", "system.img", "userdata.img")
        ),
        {name: sha256(builder.OUT / name) for name in ("lk.bin", "boot.img", "system.img", "userdata.img")},
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    sparse_layout = (
        v63_validator.v62_validator.v61_validator.v60_validator.v59_validator
        .v58_validator.v57_validator.v56_validator.v55_validator.v54_validator
        .v52_validator.v47_validator.sparse_layout(builder.OUT / "system.img")
    )
    partition_fit = {
        "lk": ((builder.OUT / "lk.bin").stat().st_size, int(scatter["UBOOT"]["partition_size"])),
        "boot": ((builder.OUT / "boot.img").stat().st_size, int(scatter["BOOTIMG"]["partition_size"])),
        "recovery": ((builder.OUT / "recovery.img").stat().st_size, int(scatter["RECOVERY"]["partition_size"])),
        "system": (sparse_layout["expanded_size"], int(scatter["ANDROID"]["partition_size"])),
    }
    check(
        "all_images_fit_partitions",
        all(size <= limit for size, limit in partition_fit.values()),
        {name: {"size": size, "partition": limit} for name, (size, limit) in partition_fit.items()},
    )

    generic_result = generic.validate_y2(builder.OUT, builder.OFFICIAL)
    check(
        "generic_firmware_shape_official_reference_and_flash_config_pass",
        generic_result.get("is_y2_package") is True
        and generic_result.get("official_reference_complete") is True
        and generic_result.get("sp_flash_config_ok") is True,
        {
            "is_y2_package": generic_result.get("is_y2_package"),
            "official_reference_complete": generic_result.get("official_reference_complete"),
            "sp_flash_config_ok": generic_result.get("sp_flash_config_ok"),
        },
    )

    with tempfile.TemporaryDirectory(prefix="y2-v64-report-") as temp:
        report_path = Path(temp) / builder.REPORT_JSON
        with zipfile.ZipFile(builder.ZIP) as archive:
            report_path.write_bytes(archive.read(builder.REPORT_JSON))
        packaged_report = json.loads(report_path.read_text(encoding="utf-8"))
    report_changed = [
        name
        for name, item in packaged_report["files"].items()
        if not item["matches_v63"]
    ]
    check(
        "packaged_manifest_reports_exact_delta_and_physical_gate",
        report_changed == ["recovery.img"]
        and "physical cable disconnect" in packaged_report["purpose"]
        and packaged_report["debug_namespace"]["early_capture_seconds"] == 1200,
        {
            "changed_firmware_files": report_changed,
            "purpose": packaged_report["purpose"],
        },
    )

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    GENERIC_JSON.write_text(
        json.dumps(generic_result, indent=2) + "\n", encoding="utf-8"
    )
    GENERIC_MD.write_text(generic.render_markdown(generic_result), encoding="utf-8")
    report = {
        "build": "y2-v64-usb-session-latch",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V64 Structural Validation",
        "",
        f"Overall: {'PASS' if report['passed'] else 'FAIL'}",
        "",
        f"Checks: {report['checks_passed']}/{report['checks_total']}",
        "",
    ]
    lines.extend(
        f"- {'PASS' if item['passed'] else 'FAIL'} `{name}`"
        for name, item in checks.items()
    )
    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
