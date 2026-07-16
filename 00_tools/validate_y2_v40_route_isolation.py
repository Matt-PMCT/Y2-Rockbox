#!/usr/bin/env python3
"""Structurally validate the V40 route-isolation firmware package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V39 = ROOT / "12_build_outputs" / "y2-v39-route-shield-usb"
OUT = ROOT / "12_build_outputs" / "y2-v40-route-isolation"
ZIP = ROOT / "12_build_outputs" / "y2-v40-route-isolation.zip"
APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v40"
    / "rockbox-y2-v40-route-isolation.apk"
)
V39_APK = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v39-route-shield"
    / "Rockbox.v39.apk"
)
SYSTEM_BUILD = (
    ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v40-route-isolation"
)
LOG_DIR = ROOT / "Progress logs" / "v40-offline-validation"
JSON_OUT = LOG_DIR / "v40-structural-validation.json"
MD_OUT = LOG_DIR / "v40-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"
PARTITION_SIZE = 16 * 1024 * 1024


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v39_validator = load_module(
    "v39_validator", ROOT / "00_tools" / "validate_y2_v39_route_shield_usb.py"
)
builder = load_module(
    "v40_builder", ROOT / "00_tools" / "build_y2_v40_route_isolation.py"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def native_hashes(path: Path) -> dict[str, str]:
    with zipfile.ZipFile(path) as archive:
        return {
            name: sha256_bytes(archive.read(name))
            for name in archive.namelist()
            if name.startswith("lib/armeabi/") and name.endswith(".so")
        }


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_members = set(builder.FILES) | {
        "y2-v40-route-isolation.json",
        "y2-v40-route-isolation.md",
    }
    with zipfile.ZipFile(ZIP) as archive:
        members = set(archive.namelist())
        bad_member = archive.testzip()
        member_hashes = {
            name: sha256_bytes(archive.read(name)) for name in sorted(members)
        }
    check("zip_integrity", bad_member is None, {"bad_member": bad_member})
    check(
        "zip_members",
        members == expected_members,
        {
            "missing": sorted(expected_members - members),
            "extra": sorted(members - expected_members),
        },
    )
    check(
        "zip_members_match_output",
        all(member_hashes[name] == sha256(OUT / name) for name in members),
        "all ZIP members exactly match the output directory",
    )

    changed = [
        name for name in builder.FILES if sha256(OUT / name) != sha256(V39 / name)
    ]
    check(
        "only_boot_recovery_system_changed",
        changed == ["boot.img", "recovery.img", "system.img"],
        changed,
    )
    unchanged = set(builder.FILES) - {"boot.img", "recovery.img", "system.img"}
    check(
        "all_other_firmware_exact_v39",
        all(sha256(OUT / name) == sha256(V39 / name) for name in unchanged),
        sorted(unchanged),
    )

    v39_boot, v39_boot_entries, v39_boot_label = v39_validator.image_details(
        V39 / "boot.img"
    )
    v40_boot, v40_boot_entries, v40_boot_label = v39_validator.image_details(
        OUT / "boot.img"
    )
    v39_recovery, v39_recovery_entries, v39_recovery_label = (
        v39_validator.image_details(V39 / "recovery.img")
    )
    v40_recovery, v40_recovery_entries, v40_recovery_label = (
        v39_validator.image_details(OUT / "recovery.img")
    )

    check(
        "mtk_labels_preserved",
        v39_boot_label == v40_boot_label == "ROOTFS"
        and v39_recovery_label == v40_recovery_label == "RECOVERY",
        {"boot": v40_boot_label, "recovery": v40_recovery_label},
    )
    check(
        "kernels_preserved",
        v40_boot["kernel"] == v39_boot["kernel"]
        and v40_recovery["kernel"] == v39_recovery["kernel"],
        {
            "boot": sha256_bytes(v40_boot["kernel"]),
            "recovery": sha256_bytes(v40_recovery["kernel"]),
        },
    )
    header_keys = (
        "kernel_addr",
        "ramdisk_addr",
        "second_addr",
        "tags_addr",
        "page_size",
        "name",
        "cmdline",
    )
    check(
        "outer_headers_preserved",
        all(v40_boot[key] == v39_boot[key] for key in header_keys)
        and all(v40_recovery[key] == v39_recovery[key] for key in header_keys),
        "addresses, outer names, command lines, and page sizes match V39",
    )
    check(
        "boot_cpio_scope",
        v39_validator.changed_entry_names(v39_boot_entries, v40_boot_entries)
        == ["factory_init.rc", builder.ROUTE_GUARD_PATH],
        v39_validator.changed_entry_names(v39_boot_entries, v40_boot_entries),
    )
    check(
        "recovery_cpio_scope",
        v39_validator.changed_entry_names(v39_recovery_entries, v40_recovery_entries)
        == ["init.rc", builder.ROUTE_GUARD_PATH],
        v39_validator.changed_entry_names(v39_recovery_entries, v40_recovery_entries),
    )
    check(
        "normal_stock_init_byte_exact_v39",
        v40_boot_entries["init.rc"]["data"] == v39_boot_entries["init.rc"]["data"],
        sha256_bytes(v40_boot_entries["init.rc"]["data"]),
    )
    check(
        "existing_route_and_usb_helpers_preserved",
        v40_boot_entries["sbin/y2v36route.sh"]["data"]
        == v39_boot_entries["sbin/y2v36route.sh"]["data"]
        and v40_recovery_entries["sbin/y2v36route.sh"]["data"]
        == v39_recovery_entries["sbin/y2v36route.sh"]["data"]
        and v40_recovery_entries["sbin/y2v39usbguard.sh"]["data"]
        == v39_recovery_entries["sbin/y2v39usbguard.sh"]["data"],
        "V36 fixed-route and V39 USB helpers are byte-identical",
    )

    stock_rc = v40_boot_entries["init.rc"]["data"]
    settings_rc = v40_boot_entries["factory_init.rc"]["data"]
    rockbox_rc = v40_recovery_entries["init.rc"]["data"]
    check(
        "fixed_routes_preserved",
        b"setprop y2.firmware.route stock" in stock_rc
        and b"setprop y2.firmware.route settings" in settings_rc
        and b"setprop y2.firmware.route rockbox" in rockbox_rc,
        "stock/settings/rockbox route properties remain present",
    )
    check(
        "route_guard_before_dispatch",
        b"on property:sys.boot_completed=1\n    start y2v40routeguard\n    start y2v38setroute"
        in settings_rc
        and b"on property:sys.boot_completed=1\n    start y2v40routeguard\n    start y2v38rbroute"
        in rockbox_rc,
        "root guard is requested before alternate-route activity dispatch",
    )
    check(
        "route_guard_absent_from_normal_stock_init",
        builder.ROUTE_GUARD_SERVICE.encode("ascii") not in stock_rc,
        "no-key stock init has no route-guard service or trigger",
    )
    check(
        "route_guard_service_scope",
        settings_rc.count(
            b"service y2v40routeguard /system/bin/sh /sbin/y2v40routeguard.sh"
        )
        == 1
        and rockbox_rc.count(
            b"service y2v40routeguard /system/bin/sh /sbin/y2v40routeguard.sh"
        )
        == 1
        and b"class late_start" in settings_rc
        and b"seclabel u:r:init_shell:s0" in settings_rc,
        {"service": builder.ROUTE_GUARD_SERVICE, "length": len(builder.ROUTE_GUARD_SERVICE)},
    )

    boot_guard = v40_boot_entries[builder.ROUTE_GUARD_PATH]
    recovery_guard = v40_recovery_entries[builder.ROUTE_GUARD_PATH]
    guard_data = boot_guard["data"]
    check(
        "route_guard_payload_identical",
        guard_data == recovery_guard["data"],
        sha256_bytes(guard_data),
    )
    check(
        "route_guard_mode",
        all(
            entry["mode"] == 0o100750 and entry["uid"] == 0 and entry["gid"] == 0
            for entry in (boot_guard, recovery_guard)
        ),
        {"mode": oct(boot_guard["mode"]), "uid": boot_guard["uid"], "gid": boot_guard["gid"]},
    )
    check(
        "route_guard_refuses_stock_and_unknown_routes",
        b"rockbox|settings" in guard_data
        and b"guard=refused" in guard_data
        and b"while [ \"`getprop \"$ROUTE_PROPERTY\"`\" = \"$ROUTE\" ]" in guard_data,
        "guard runs only while the fixed route remains rockbox or settings",
    )
    check(
        "route_guard_targets_only_innioasis_package",
        b'STOCK_PACKAGE="com.innioasis.y2"' in guard_data
        and b'am force-stop "$STOCK_PACKAGE"' in guard_data
        and b"pm disable" not in guard_data
        and b"com.android.systemui" not in guard_data
        and b"org.rockbox" not in guard_data,
        "force-stop target is only com.innioasis.y2; packages are not disabled",
    )
    check(
        "route_guard_reasserts_on_stock_restart",
        b"ps | grep \"$STOCK_PACKAGE\"" in guard_data
        and b"STOCK_RUNNING=1" in guard_data
        and b"NEEDS_INITIAL_STOP=0" in guard_data
        and b"sleep 1" in guard_data,
        "initial cleanup plus one-second stock-process monitoring",
    )
    check(
        "v39_usb_guard_still_rockbox_only",
        b"service y2v39usbguard /system/bin/sh /sbin/y2v39usbguard.sh" in rockbox_rc
        and b"y2v39usbguard" not in settings_rc
        and b"y2v39usbguard" not in stock_rc,
        "USB storage prompt guard remains exclusive to Rockbox recovery init",
    )

    targeted_services = (
        v39_validator.service_names(stock_rc)
        + v39_validator.service_names(settings_rc)
        + v39_validator.service_names(rockbox_rc)
    )
    check(
        "all_target_service_names_within_android44_limit",
        all(len(name) <= 16 for name in targeted_services),
        {"maximum_seen": max(map(len, targeted_services)), "limit": 16},
    )
    check(
        "images_fit_partitions",
        (OUT / "boot.img").stat().st_size <= PARTITION_SIZE
        and (OUT / "recovery.img").stat().st_size <= PARTITION_SIZE,
        {
            "boot": (OUT / "boot.img").stat().st_size,
            "recovery": (OUT / "recovery.img").stat().st_size,
            "partition": PARTITION_SIZE,
        },
    )

    check(
        "system_matches_verified_v40_build",
        sha256(OUT / "system.img") == sha256(SYSTEM_BUILD / "system.img"),
        sha256(OUT / "system.img"),
    )
    chunk_counts, block_size, total_chunks = v39_validator.sparse_chunk_types(
        OUT / "system.img"
    )
    check(
        "system_sparse_no_fill_chunks",
        0xCAC2 not in chunk_counts and set(chunk_counts).issubset({0xCAC1, 0xCAC3}),
        {
            "chunk_counts": {hex(key): value for key, value in chunk_counts.items()},
            "block_size": block_size,
            "total_chunks": total_chunks,
        },
    )
    check(
        "injected_apk_dump_exact",
        sha256(APK) == sha256(SYSTEM_BUILD / "Rockbox.dump.apk"),
        sha256(APK),
    )
    check(
        "native_libraries_exact_v39",
        native_hashes(APK) == native_hashes(V39_APK) and len(native_hashes(APK)) == 42,
        {"library_count": len(native_hashes(APK))},
    )

    aapt_output = subprocess.check_output(
        [str(AAPT), "dump", "xmltree", str(APK), "AndroidManifest.xml"],
        text=True,
        errors="replace",
    )
    home_category_lines = [
        line
        for line in aapt_output.splitlines()
        if 'A: android:name(0x01010003)="android.intent.category.HOME"' in line
    ]
    check(
        "apk_high_priority_home_shield_preserved",
        "Y2FirmwareHomeActivity" in aapt_output
        and len(home_category_lines) == 1
        and "android:priority(0x0101001c)=(type 0x10)0x3e8" in aapt_output,
        {"home_category_count": len(home_category_lines), "priority_1000": True},
    )

    with zipfile.ZipFile(APK) as archive:
        dex = archive.read("classes.dex")
    check(
        "apk_v40_foreground_reassert_dex",
        all(
            marker in dex
            for marker in (
                b"y2_rockbox_v40_route_isolation_marker.txt",
                b"foregroundExisting",
                b"foreground-requested",
                b"storage-reassert",
                b"Y2FirmwareHomeActivity",
            )
        ),
        "V40 marker, existing-task foreground request, storage reassert, and HOME shield are in classes.dex",
    )
    check(
        "apk_faulty_already_active_skip_removed",
        b"already-active" not in dex,
        "the V39 paused-task early return is absent from classes.dex",
    )

    manifest = json.loads(
        (OUT / "y2-v40-route-isolation.json").read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V40 manifest",
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v40-route-isolation",
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": sha256(ZIP),
        "apk_sha256": sha256(APK),
        "system_sha256": sha256(OUT / "system.img"),
        "boot_sha256": sha256(OUT / "boot.img"),
        "recovery_sha256": sha256(OUT / "recovery.img"),
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V40 Structural Validation",
        "",
        f"Overall: `{'PASS' if passed else 'FAIL'}`",
        "",
        f"ZIP SHA-256: `{report['zip_sha256']}`",
        "",
        "| Check | Result | Detail |",
        "| --- | --- | --- |",
    ]
    for name, item in checks.items():
        detail = json.dumps(item["detail"], sort_keys=True).replace("|", "\\|")
        lines.append(f"| `{name}` | `{'PASS' if item['passed'] else 'FAIL'}` | {detail} |")
    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": passed,
                "check_count": len(checks),
                "zip_sha256": report["zip_sha256"],
                "apk_sha256": report["apk_sha256"],
                "boot_sha256": report["boot_sha256"],
                "recovery_sha256": report["recovery_sha256"],
                "system_sha256": report["system_sha256"],
                "json": str(JSON_OUT.relative_to(ROOT)),
                "markdown": str(MD_OUT.relative_to(ROOT)),
            },
            indent=2,
        )
    )
    if not passed:
        failed = [name for name, item in checks.items() if not item["passed"]]
        raise SystemExit("V40 structural validation failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
