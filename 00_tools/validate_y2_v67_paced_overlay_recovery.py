#!/usr/bin/env python3
"""Validate V67 pacing, focused overlay recovery, theme retention, and packaging."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v67-offline-validation"
JSON_OUT = LOG_DIR / "v67-structural-validation.json"
MD_OUT = LOG_DIR / "v67-structural-validation.md"
GENERIC_JSON = LOG_DIR / "v67-generic-firmware-validation.json"
GENERIC_MD = LOG_DIR / "v67-generic-firmware-validation.md"
EXTRACTED_DIR = LOG_DIR / "embedded-scripts"
EXPECTED_ZIP_SHA256 = (
    "4D53BA76B2AB3A2FD4899BFA79A859624A766330A9C84575B58426C7456E6484"
)


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v67_builder",
    ROOT / "00_tools" / "build_y2_v67_paced_overlay_recovery.py",
)
generic = load_module(
    "generic_validator",
    ROOT / "00_tools" / "y2_firmware_validator.py",
)
v47 = load_module(
    "v47_validator",
    ROOT / "00_tools" / "validate_y2_v47_full_stock_v42_system_isolation.py",
)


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
        packaged_firmware = {
            name: archive.read(name) for name in builder.FILES
        }
        packaged_report = json.loads(
            archive.read(builder.REPORT_JSON).decode("utf-8")
        )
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
        "published_zip_hash_exact",
        sha256(builder.ZIP) == EXPECTED_ZIP_SHA256,
        sha256(builder.ZIP),
    )
    check(
        "v66_base_zip_exact",
        sha256(builder.V66_ZIP) == builder.V66_ZIP_SHA256,
        sha256(builder.V66_ZIP),
    )

    with zipfile.ZipFile(builder.V66_ZIP) as archive:
        base_firmware = {
            name: archive.read(name) for name in builder.FILES
        }
    changed_vs_v66 = [
        name
        for name in builder.FILES
        if sha256_bytes(packaged_firmware[name])
        != sha256_bytes(base_firmware[name])
    ]
    check(
        "firmware_delta_recovery_only",
        changed_vs_v66 == ["recovery.img"],
        changed_vs_v66,
    )

    base_parts, base_label, base_entries = cpio_details(
        base_firmware["recovery.img"]
    )
    out_parts, out_label, out_entries = cpio_details(
        packaged_firmware["recovery.img"]
    )
    payloads = builder.script_payloads()
    changed_entries = sorted(
        name
        for name in set(base_entries) | set(out_entries)
        if name not in base_entries
        or name not in out_entries
        or entry_signature(base_entries[name]) != entry_signature(out_entries[name])
    )
    check(
        "recovery_cpio_delta_three_diagnostic_scripts_only",
        changed_entries == sorted(payloads),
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
        "recovery_kernel_static_header_label_exact_v66",
        static_headers_exact
        and out_parts["kernel"] == base_parts["kernel"]
        and out_label == base_label,
        {"static_headers": static_headers_exact, "mtk_label": out_label},
    )
    check(
        "recovery_init_environment_usb_launcher_exact_v66",
        all(
            entry_signature(out_entries[name]) == entry_signature(base_entries[name])
            for name in ("init.rc", "init.environ.rc", "sbin/y2v39usbguard.sh")
        ),
        ["init.rc", "init.environ.rc", "sbin/y2v39usbguard.sh"],
    )

    embedded_scripts = {
        name: out_entries[name]["data"] for name in sorted(payloads)
    }
    check(
        "embedded_scripts_exact_generated_sources",
        all(embedded_scripts[name] == payloads[name] for name in payloads),
        {name: sha256_bytes(data) for name, data in embedded_scripts.items()},
    )
    check(
        "v67_identity_and_debug_roots_exact",
        all(
            b"y2-v67-paced-overlay-recovery" in script
            and b"/data/local/tmp/Y2_V67_DEBUG" in script
            and b"Y2_V66_DEBUG" not in script
            for script in embedded_scripts.values()
        ),
        "all changed scripts use the V67 identity",
    )

    guard = embedded_scripts[builder.ROUTE_GUARD]
    pacing_tokens = (
        b"QUIESCENCE_BOOT_FAST_SECONDS=16",
        b"QUIESCENCE_REARM_FAST_SECONDS=8",
        b"QUIESCENCE_CANCEL_COOLDOWN_SECONDS=2",
        b"STOCK_OVERLAY_BACK_COOLDOWN_SECONDS=2",
        b"sleep 1\n                    continue",
    )
    check(
        "quiescence_is_bounded_cooldown_limited_and_paced",
        all(token in guard for token in pacing_tokens),
        {token.decode("ascii"): guard.count(token) for token in pacing_tokens},
    )
    cancellation_tokens = (
        b'STOCK_DATABASE_COMPONENT="com.innioasis.y2/com.innioasis.y1.service.DatabaseRefreshService"',
        b'STOCK_DATABASE_CANCEL_ACTION="com.innioasis.y1.CANCEL_SCAN"',
        b"stock_database_service_active",
        b'am startservice -a "$STOCK_DATABASE_CANCEL_ACTION"',
        b"action=cancel-job-only-preserve-service-cleanup",
    )
    check(
        "database_scan_uses_own_cancel_without_immediate_service_destroy",
        all(token in guard for token in cancellation_tokens)
        and b"am stopservice" not in guard,
        {token.decode("ascii"): guard.count(token) for token in cancellation_tokens},
    )
    overlay_tokens = (
        b"snapshot_has_stock_overlay",
        b"dismiss_stock_overlay_once",
        b"input keyevent 4",
        b"action=back-on-exact-focused-stock-window",
        b'request_target "route-quiescence-stock-overlay"',
    )
    check(
        "focused_stock_overlay_gets_bounded_back_then_target_recovery",
        all(token in guard for token in overlay_tokens),
        {token.decode("ascii"): guard.count(token) for token in overlay_tokens},
    )
    dismissal_start = guard.index(b"dismiss_stock_overlay_once()")
    dismissal_end = guard.index(b"\n}\n\nrequest_stock_home_once()", dismissal_start)
    dismissal = guard[dismissal_start:dismissal_end]
    check(
        "overlay_dismissal_is_route_boot_power_and_focus_gated",
        b'if [ "$ROUTE" != "rockbox" ]' in dismissal
        and b"getprop sys.boot_completed" in dismissal
        and b"power_is_awake_screen_on" in guard
        and guard.index(b"snapshot_has_stock_overlay") < guard.rindex(
            b'dismiss_stock_overlay_once "stock-overlay-observed"'
        ),
        "Rockbox route + real boot + exact stock focus + awake screen",
    )
    forbidden_guard = (
        b"am force-stop",
        b"kill -9",
        b"pm disable",
        b"pm clear",
        b"setprop sys.boot_completed",
        b"com.android.providers.media/.MediaScannerService",
        b"com.android.systemui/.SystemUIService",
    )
    check(
        "no_package_process_platform_or_persistent_mutation",
        not any(token in guard for token in forbidden_guard),
        {
            token.decode("ascii"): guard.count(token)
            for token in forbidden_guard
        },
    )

    unchanged_critical = ("lk.bin", "boot.img", "system.img", "userdata.img")
    check(
        "v66_lk_boot_system_userdata_exact",
        all(
            packaged_firmware[name] == base_firmware[name]
            for name in unchanged_critical
        ),
        {
            name: sha256_bytes(packaged_firmware[name])
            for name in unchanged_critical
        },
    )
    service_source = (
        ROOT
        / "11_rockbox_android"
        / "rockbox-y1"
        / "android"
        / "src"
        / "org"
        / "rockbox"
        / "RockboxService.java"
    ).read_text(encoding="utf-8")
    check(
        "theme_and_settings_retention_contract_preserved",
        "boolean shouldWrite = generated && !current;" in service_source
        and "boolean shouldWrite = !current;" not in service_source
        and 'strm.write("tagcache_autoupdate: off\\n");' in service_source
        and packaged_firmware["system.img"] == base_firmware["system.img"],
        "user-written config is retained and system.img is exact V66",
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

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    sparse_layout = v47.sparse_layout(builder.OUT / "system.img")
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
            sparse_layout["expanded_size"],
            int(scatter["ANDROID"]["partition_size"]),
        ),
    }
    check(
        "all_images_fit_partitions_and_sparse_has_no_fill_chunks",
        all(size <= limit for size, limit in partition_fit.values())
        and sparse_layout["chunk_counts"].get("0xcac2", 0) == 0,
        {
            "partitions": {
                name: {"size": size, "partition": limit}
                for name, (size, limit) in partition_fit.items()
            },
            "sparse": sparse_layout,
        },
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
        },
    )
    changed_manifest = sorted(
        name
        for name, item in packaged_report["files"].items()
        if not item["matches_v66"]
    )
    check(
        "packaged_manifest_reports_exact_scope_safety_and_integrated_gate",
        changed_manifest == ["recovery.img"]
        and "never Format All" in packaged_report["flash_safety"]
        and "SNAZZ3" in packaged_report["theme_contract"]
        and "Power off fully" in packaged_report["next_physical_gate"][7]
        and "No package force-stop" in packaged_report["safety_boundary"],
        {
            "changed": changed_manifest,
            "flash_safety": packaged_report["flash_safety"],
            "theme_contract": packaged_report["theme_contract"],
        },
    )

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    GENERIC_JSON.write_text(
        json.dumps(generic_result, indent=2) + "\n", encoding="utf-8"
    )
    GENERIC_MD.write_text(
        generic.render_markdown(generic_result), encoding="utf-8"
    )
    report = {
        "build": "y2-v67-paced-overlay-recovery",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V67 Structural Validation",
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
