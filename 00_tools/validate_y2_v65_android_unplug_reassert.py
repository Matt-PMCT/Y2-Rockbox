#!/usr/bin/env python3
"""Validate V65 firmware scope, Android logic, and flash safety."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v65-offline-validation"
JSON_OUT = LOG_DIR / "v65-structural-validation.json"
MD_OUT = LOG_DIR / "v65-structural-validation.md"
GENERIC_JSON = LOG_DIR / "v65-generic-firmware-validation.json"
GENERIC_MD = LOG_DIR / "v65-generic-firmware-validation.md"
EXTRACTED_DIR = LOG_DIR / "embedded-scripts"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v65_builder",
    ROOT / "00_tools" / "build_y2_v65_android_unplug_reassert.py",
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
    parser = builder.v64.recovery_parser()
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


def apk_payload(path: Path):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        return names, {name: archive.read(name) for name in names}, archive.testzip()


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
        sha256(builder.ZIP)
        == "BE5AE3678FDE195ED6BD7396DF68F85F6A586AC1A7928DAB266BE7FC8E54D42C",
        sha256(builder.ZIP),
    )
    check(
        "v64_base_zip_exact",
        sha256(builder.V64_ZIP) == builder.V64_ZIP_SHA256,
        sha256(builder.V64_ZIP),
    )

    with zipfile.ZipFile(builder.V64_ZIP) as archive:
        base_firmware = {
            name: archive.read(name) for name in builder.FILES
        }
    changed_vs_v64 = [
        name
        for name in builder.FILES
        if sha256_bytes(packaged_firmware[name])
        != sha256_bytes(base_firmware[name])
    ]
    check(
        "firmware_delta_system_and_recovery_only",
        changed_vs_v64 == ["recovery.img", "system.img"],
        changed_vs_v64,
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
        "recovery_kernel_static_header_label_exact_v64",
        static_headers_exact
        and out_parts["kernel"] == base_parts["kernel"]
        and out_label == base_label,
        {"static_headers": static_headers_exact, "mtk_label": out_label},
    )
    check(
        "recovery_init_environment_usb_launcher_exact_v64",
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
        "v65_identity_and_debug_roots_exact",
        all(
            b"y2-v65-android-unplug-reassert" in script
            and b"/data/local/tmp/Y2_V65_DEBUG" in script
            and b"Y2_V64_DEBUG" not in script
            for script in embedded_scripts.values()
        ),
        "all changed scripts use the V65 identity",
    )

    source = (
        ROOT
        / "11_rockbox_android"
        / "rockbox-y1"
        / "android"
        / "src"
        / "org"
        / "rockbox"
        / "monitors"
        / "BatteryMonitor.java"
    ).read_text(encoding="utf-8")
    source_tokens = (
        "0L, 50L, 150L, 350L",
        "previousPlugType > 0 && plugType == 0",
        "Y2BootState.canLaunchRockbox",
        "!power.isScreenOn()",
        "Intent.FLAG_ACTIVITY_NEW_TASK",
        "Intent.FLAG_ACTIVITY_CLEAR_TOP",
        "BatteryMonitor:Y2 unplug reassert requested delayMs=",
    )
    check(
        "source_has_bounded_route_and_screen_checked_unplug_reassert",
        all(token in source for token in source_tokens)
        and "unregisterReceiver" not in source,
        {token: source.count(token) for token in source_tokens},
    )
    forbidden_source = (
        "force-stop",
        "kill -9",
        "pm disable",
        "pm clear",
        "setComponentEnabledSetting",
        "setprop sys.boot_completed",
    )
    check(
        "source_has_no_stock_kill_or_persistent_package_mutation",
        not any(token in source for token in forbidden_source),
        {token: source.count(token) for token in forbidden_source},
    )

    old_names, old_apk, old_bad = apk_payload(
        ROOT
        / "12_build_outputs"
        / "rockbox-android-y2-v54"
        / "rockbox-y2-v54-prehome-route.apk"
    )
    new_names, new_apk, new_bad = apk_payload(builder.V65_APK)
    changed_apk_entries = sorted(
        name
        for name in set(old_names) | set(new_names)
        if name not in old_apk
        or name not in new_apk
        or sha256_bytes(old_apk[name]) != sha256_bytes(new_apk[name])
    )
    check(
        "apk_crc_inventory_and_change_scope",
        old_bad is None
        and new_bad is None
        and old_names == new_names
        and changed_apk_entries
        == [
            "META-INF/ANDROIDD.RSA",
            "META-INF/ANDROIDD.SF",
            "META-INF/MANIFEST.MF",
            "classes.dex",
        ],
        changed_apk_entries,
    )
    dex = new_apk["classes.dex"]
    dex_tokens = (
        b"BatteryMonitor:Y2 unplug reassert scheduled",
        b"battery-unplug-reassert-",
        b"BatteryMonitor:Y2 unplug reassert requested delayMs=",
    )
    check(
        "apk_dex_contains_v65_unplug_logic",
        all(token in dex for token in dex_tokens),
        {token.decode("ascii"): dex.count(token) for token in dex_tokens},
    )
    old_native = {
        name: sha256_bytes(data)
        for name, data in old_apk.items()
        if name.startswith("lib/armeabi/") and name.endswith(".so")
    }
    new_native = {
        name: sha256_bytes(data)
        for name, data in new_apk.items()
        if name.startswith("lib/armeabi/") and name.endswith(".so")
    }
    check(
        "all_42_apk_native_libraries_exact_v54_v64",
        len(new_native) == 42 and new_native == old_native,
        {"count": len(new_native), "changed": sorted(
            name for name in set(old_native) | set(new_native)
            if old_native.get(name) != new_native.get(name)
        )},
    )
    check(
        "apk_and_system_hashes_exact_build_inputs",
        sha256(builder.V65_APK) == builder.V65_APK_SHA256
        and sha256_bytes(packaged_firmware["system.img"])
        == builder.V65_SYSTEM_SHA256
        and sha256(builder.V65_SYSTEM) == builder.V65_SYSTEM_SHA256,
        {
            "apk": sha256(builder.V65_APK),
            "packaged_system": sha256_bytes(packaged_firmware["system.img"]),
            "source_system": sha256(builder.V65_SYSTEM),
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
    check(
        "packaged_manifest_reports_exact_scope_and_test_gate",
        sorted(
            [
            name
            for name, item in packaged_report["files"].items()
            if not item["matches_v64"]
            ]
        )
        == ["recovery.img", "system.img"]
        and packaged_report["android"]["reassert_delays_ms"]
        == [0, 50, 150, 350]
        and "never use Format All" in packaged_report["next_physical_gate"][1],
        {
            "delays": packaged_report["android"]["reassert_delays_ms"],
            "flash_step": packaged_report["next_physical_gate"][1],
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
        "build": "y2-v65-android-unplug-reassert",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V65 Structural Validation",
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
