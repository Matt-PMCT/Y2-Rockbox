#!/usr/bin/env python3
"""Structural and safety validation for Y2 V68."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v68-offline-validation"
EXPECTED_ZIP_SHA256 = "7F924592301EFF67681C4441F0D56E509DDACA0C736C87402238FD43E7FFA747"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v68_builder",
    ROOT / "00_tools" / "build_y2_v68_clean_scan_display_return.py",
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


def recovery_details(blob: bytes):
    parts = builder.boot_tools.parse_boot_image(blob)
    parser = builder.v67.recovery_parser()
    _, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = {
        item["name"]: item for item in builder.boot_tools.parse_cpio_newc(cpio)
    }
    return parts, label, entries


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
        bad_member = archive.testzip()
        packaged = {name: archive.read(name) for name in builder.FILES}
        manifest = json.loads(archive.read(builder.REPORT_JSON).decode("utf-8"))
    check("zip_crc_clean", bad_member is None, bad_member)
    check(
        "zip_members_unique_and_exact",
        len(names) == len(set(names)) and set(names) == expected_members,
        {"entries": len(names), "expected": len(expected_members)},
    )
    check(
        "published_zip_hash_exact",
        sha256(builder.ZIP) == EXPECTED_ZIP_SHA256,
        sha256(builder.ZIP),
    )
    check(
        "v67_base_zip_exact",
        sha256(builder.V67_ZIP) == builder.V67_ZIP_SHA256,
        sha256(builder.V67_ZIP),
    )

    with zipfile.ZipFile(builder.V67_ZIP) as archive:
        base = {name: archive.read(name) for name in builder.FILES}
    changed = [
        name
        for name in builder.FILES
        if sha256_bytes(packaged[name]) != sha256_bytes(base[name])
    ]
    check(
        "firmware_delta_system_and_recovery_only",
        changed == ["recovery.img", "system.img"],
        changed,
    )
    check(
        "system_image_exact_staged_v68",
        packaged["system.img"] == builder.V68_SYSTEM.read_bytes(),
        sha256_bytes(packaged["system.img"]),
    )

    base_parts, base_label, base_entries = recovery_details(base["recovery.img"])
    out_parts, out_label, out_entries = recovery_details(packaged["recovery.img"])
    payloads = builder.script_payloads()
    changed_entries = sorted(
        name
        for name in set(base_entries) | set(out_entries)
        if name not in base_entries
        or name not in out_entries
        or entry_signature(base_entries[name]) != entry_signature(out_entries[name])
    )
    check(
        "recovery_delta_generated_scripts_only",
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
        "recovery_kernel_headers_label_exact_v67",
        static_headers_exact
        and out_parts["kernel"] == base_parts["kernel"]
        and out_label == base_label,
        {"static_headers": static_headers_exact, "label": out_label},
    )
    check(
        "recovery_init_environment_usb_launcher_exact_v67",
        all(
            entry_signature(out_entries[name]) == entry_signature(base_entries[name])
            for name in ("init.rc", "init.environ.rc", "sbin/y2v39usbguard.sh")
        ),
        "critical boot/USB entries",
    )

    guard = out_entries[builder.ROUTE_GUARD]["data"]
    event_tokens = (
        b"stock_scan_event_guard()",
        b"logcat -b main -v time ActivityThread:D '*:S'",
        b"SVC-SERVICE_ARGS*ACTION_REFRESH_DATABASE*DatabaseRefreshService",
        b"event_guard=refresh-detected",
        b"action=immediate-cancel-job-only",
        b"stock_scan_event_guard &",
    )
    check(
        "event_driven_exact_scan_cancel_present",
        all(token in guard for token in event_tokens),
        {token.decode("ascii"): guard.count(token) for token in event_tokens},
    )
    check(
        "fast_window_no_longer_polls_scan_service",
        b'quiesce_stock_database "bounded-fast-window"' not in guard
        and b"The streaming ActivityThread guard cancels each exact refresh event."
        in guard,
        "event stream replaces repeated dumpsys/cancel polling",
    )
    forbidden = (
        b"am force-stop",
        b"kill -9",
        b"pm disable",
        b"pm clear",
        b"setprop sys.boot_completed",
        b"am stopservice",
        b"com.android.providers.media/.MediaScannerService",
    )
    check(
        "no_persistent_package_process_or_platform_mutation",
        not any(token in guard for token in forbidden),
        {token.decode("ascii"): guard.count(token) for token in forbidden},
    )
    check(
        "v68_identity_exact",
        all(
            b"y2-v68-clean-scan-display-return" in out_entries[name]["data"]
            and b"/data/local/tmp/Y2_V68_DEBUG" in out_entries[name]["data"]
            and b"Y2_V67_DEBUG" not in out_entries[name]["data"]
            for name in payloads
        ),
        "all generated scripts use V68 identity",
    )

    framebuffer_source = (
        ROOT
        / "11_rockbox_android"
        / "rockbox-y1"
        / "android"
        / "src"
        / "org"
        / "rockbox"
        / "RockboxFramebuffer.java"
    ).read_text(encoding="utf-8")
    activity_source = (
        ROOT
        / "11_rockbox_android"
        / "rockbox-y1"
        / "android"
        / "src"
        / "org"
        / "rockbox"
        / "RockboxActivity.java"
    ).read_text(encoding="utf-8")
    launch_source = (
        ROOT
        / "11_rockbox_android"
        / "rockbox-y1"
        / "android"
        / "src"
        / "org"
        / "rockbox"
        / "Y2BootLaunchService.java"
    ).read_text(encoding="utf-8")
    check(
        "full_surface_clear_and_refresh_source_exact",
        "Canvas c = holder.lockCanvas();" in framebuffer_source
        and "c.drawColor(Color.BLACK);" in framebuffer_source
        and "clearSurface(holder, \"surfaceChanged\");" in framebuffer_source
        and "holder.lockCanvas(dirty)" not in framebuffer_source,
        "dirty updates become full, black-cleared surface posts",
    )
    check(
        "guarded_two_second_usb_return_source_exact",
        "USB_RETURN_SETTLE_MS = 2000L" in activity_source
        and "REASSERT_SETTLE_DELAY_MS = 2000L" in launch_source
        and "primaryReady && quietReturn && secondaryReady" in activity_source,
        "two-second settle retains both storage-readiness gates",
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
        and 'strm.write("tagcache_autoupdate: off\\n");' in service_source,
        "valid user config survives restart; Rockbox tagcache remains separate",
    )

    extracted_dir = LOG_DIR / "embedded-scripts"
    extracted_dir.mkdir(parents=True, exist_ok=True)
    shell_results = {}
    for name in sorted(payloads):
        extracted = extracted_dir / Path(name).name
        extracted.write_bytes(out_entries[name]["data"])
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
        }
    check(
        "all_embedded_shell_scripts_parse",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    sparse = v47.sparse_layout(builder.OUT / "system.img")
    fit = {
        "lk": ((builder.OUT / "lk.bin").stat().st_size, int(scatter["UBOOT"]["partition_size"])),
        "boot": ((builder.OUT / "boot.img").stat().st_size, int(scatter["BOOTIMG"]["partition_size"])),
        "recovery": ((builder.OUT / "recovery.img").stat().st_size, int(scatter["RECOVERY"]["partition_size"])),
        "system": (sparse["expanded_size"], int(scatter["ANDROID"]["partition_size"])),
    }
    check(
        "images_fit_and_sparse_has_no_fill_chunks",
        all(size <= limit for size, limit in fit.values())
        and sparse["chunk_counts"].get("0xcac2", 0) == 0,
        {"fit": fit, "sparse": sparse},
    )
    generic_result = generic.validate_y2(builder.OUT, builder.OFFICIAL)
    check(
        "generic_firmware_reference_and_flash_config_pass",
        generic_result.get("is_y2_package") is True
        and generic_result.get("official_reference_complete") is True
        and generic_result.get("sp_flash_config_ok") is True,
        {
            "is_y2_package": generic_result.get("is_y2_package"),
            "official_reference_complete": generic_result.get("official_reference_complete"),
            "sp_flash_config_ok": generic_result.get("sp_flash_config_ok"),
        },
    )
    changed_manifest = sorted(
        name
        for name, item in manifest["files"].items()
        if not item["matches_v67"]
    )
    check(
        "manifest_scope_database_theme_and_flash_safety_exact",
        changed_manifest == ["recovery.img", "system.img"]
        and "never Format All" in manifest["flash_safety"]
        and "not Rockbox's database" in manifest["database_contract"]
        and "SNAZZ3 persistence is now physically proven" in manifest["theme_contract"]
        and len(manifest["next_three_tests"]) == 3,
        {
            "changed": changed_manifest,
            "flash_safety": manifest["flash_safety"],
        },
    )

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    (LOG_DIR / "v68-generic-firmware-validation.json").write_text(
        json.dumps(generic_result, indent=2) + "\n", encoding="utf-8"
    )
    (LOG_DIR / "v68-generic-firmware-validation.md").write_text(
        generic.render_markdown(generic_result), encoding="utf-8"
    )
    report = {
        "build": "y2-v68-clean-scan-display-return",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    (LOG_DIR / "v68-structural-validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Y2 V68 Structural Validation",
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
    (LOG_DIR / "v68-structural-validation.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    if not report["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
