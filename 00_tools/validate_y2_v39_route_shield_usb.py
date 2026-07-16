#!/usr/bin/env python3
"""Structurally validate the V39 route shield and USB handoff package."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import re
import struct
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V38 = ROOT / "12_build_outputs" / "y2-v38-init-service-name-fix"
OUT = ROOT / "12_build_outputs" / "y2-v39-route-shield-usb"
ZIP = ROOT / "12_build_outputs" / "y2-v39-route-shield-usb.zip"
APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v39"
    / "rockbox-y2-v39-route-shield.apk"
)
V36_APK = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v36-firmware-route"
    / "Rockbox.v36.apk"
)
SYSTEM_BUILD = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v39-route-shield"
)
LOG_DIR = ROOT / "Progress logs" / "v39-offline-validation"
JSON_OUT = LOG_DIR / "v39-structural-validation.json"
MD_OUT = LOG_DIR / "v39-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"
PARTITION_SIZE = 16 * 1024 * 1024


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


boot_tools = load_module(
    "v29_boot_tools", ROOT / "00_tools" / "build_y2_v29_firmware_debug_root.py"
)
builder = load_module(
    "v39_builder", ROOT / "00_tools" / "build_y2_v39_route_shield_usb.py"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def image_details(path: Path) -> tuple[dict, dict[str, dict], str]:
    parts = boot_tools.parse_boot_image(path.read_bytes())
    ramdisk = parts["ramdisk"]
    if len(ramdisk) < 512 or ramdisk[:4] != b"\x88\x16\x88\x58":
        raise RuntimeError(f"Invalid MTK ramdisk: {path}")
    payload_size = struct.unpack_from("<I", ramdisk, 4)[0]
    cpio = gzip.decompress(ramdisk[512 : 512 + payload_size])
    entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(cpio)
    }
    label = ramdisk[8:40].split(b"\0", 1)[0].decode("ascii")
    return parts, entries, label


def changed_entry_names(before: dict[str, dict], after: dict[str, dict]) -> list[str]:
    names = set(before) | set(after)
    return sorted(
        name
        for name in names
        if name not in before
        or name not in after
        or before[name]["data"] != after[name]["data"]
        or before[name]["mode"] != after[name]["mode"]
    )


def service_names(rc: bytes) -> list[str]:
    return re.findall(r"^service\s+(\S+)", rc.decode("utf-8"), flags=re.MULTILINE)


def sparse_chunk_types(path: Path) -> tuple[dict[int, int], int, int]:
    counts: dict[int, int] = {}
    with path.open("rb") as handle:
        header = handle.read(28)
        magic, major, _, file_hdr_sz, chunk_hdr_sz, blk_sz, _, total_chunks, _ = (
            struct.unpack("<I4H4I", header)
        )
        if magic != 0xED26FF3A or major != 1:
            raise RuntimeError("Invalid Android sparse header")
        if file_hdr_sz > 28:
            handle.read(file_hdr_sz - 28)
        for _ in range(total_chunks):
            chunk_header = handle.read(chunk_hdr_sz)
            chunk_type, _, _, total_size = struct.unpack("<2H2I", chunk_header[:12])
            counts[chunk_type] = counts.get(chunk_type, 0) + 1
            payload_size = total_size - chunk_hdr_sz
            if payload_size:
                handle.seek(payload_size, 1)
    return counts, blk_sz, total_chunks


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
        "y2-v39-route-shield-usb.json",
        "y2-v39-route-shield-usb.md",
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
        name
        for name in builder.FILES
        if sha256(OUT / name) != sha256(V38 / name)
    ]
    check(
        "only_boot_recovery_system_changed",
        changed == ["boot.img", "recovery.img", "system.img"],
        changed,
    )
    unchanged = set(builder.FILES) - {"boot.img", "recovery.img", "system.img"}
    check(
        "all_other_firmware_exact_v38",
        all(sha256(OUT / name) == sha256(V38 / name) for name in unchanged),
        sorted(unchanged),
    )

    v38_boot, v38_boot_entries, v38_boot_label = image_details(V38 / "boot.img")
    v39_boot, v39_boot_entries, v39_boot_label = image_details(OUT / "boot.img")
    v38_recovery, v38_recovery_entries, v38_recovery_label = image_details(
        V38 / "recovery.img"
    )
    v39_recovery, v39_recovery_entries, v39_recovery_label = image_details(
        OUT / "recovery.img"
    )

    check(
        "mtk_labels_preserved",
        v38_boot_label == v39_boot_label == "ROOTFS"
        and v38_recovery_label == v39_recovery_label == "RECOVERY",
        {"boot": v39_boot_label, "recovery": v39_recovery_label},
    )
    check(
        "kernels_preserved",
        v39_boot["kernel"] == v38_boot["kernel"]
        and v39_recovery["kernel"] == v38_recovery["kernel"],
        {
            "boot": sha256_bytes(v39_boot["kernel"]),
            "recovery": sha256_bytes(v39_recovery["kernel"]),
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
        all(v39_boot[key] == v38_boot[key] for key in header_keys)
        and all(v39_recovery[key] == v38_recovery[key] for key in header_keys),
        "addresses, outer names, command lines, and page sizes match V38",
    )
    check(
        "boot_cpio_scope",
        changed_entry_names(v38_boot_entries, v39_boot_entries)
        == ["factory_init.rc", "init.rc"],
        changed_entry_names(v38_boot_entries, v39_boot_entries),
    )
    check(
        "recovery_cpio_scope",
        changed_entry_names(v38_recovery_entries, v39_recovery_entries)
        == ["init.rc", "sbin/y2v39usbguard.sh"],
        changed_entry_names(v38_recovery_entries, v39_recovery_entries),
    )
    check(
        "v38_route_script_preserved",
        v39_boot_entries["sbin/y2v36route.sh"]["data"]
        == v38_boot_entries["sbin/y2v36route.sh"]["data"]
        and v39_recovery_entries["sbin/y2v36route.sh"]["data"]
        == v38_recovery_entries["sbin/y2v36route.sh"]["data"],
        sha256_bytes(v39_recovery_entries["sbin/y2v36route.sh"]["data"]),
    )

    stock_rc = v39_boot_entries["init.rc"]["data"]
    settings_rc = v39_boot_entries["factory_init.rc"]["data"]
    rockbox_rc = v39_recovery_entries["init.rc"]["data"]
    check(
        "early_route_isolation",
        stock_rc.count(b"setprop y2.firmware.route stock") == 1
        and b"setprop y2.firmware.route rockbox" not in stock_rc
        and b"setprop y2.firmware.route settings" not in stock_rc
        and settings_rc.count(b"setprop y2.firmware.route settings") == 1
        and b"setprop y2.firmware.route rockbox" not in settings_rc
        and rockbox_rc.count(b"setprop y2.firmware.route rockbox") == 1
        and b"setprop y2.firmware.route stock" not in rockbox_rc,
        "stock/settings/rockbox appear only in their selected init files",
    )
    check(
        "early_init_trigger_exact",
        all(
            b"on early-init\n    setprop y2.firmware.route " + route in rc
            for rc, route in (
                (stock_rc, b"stock"),
                (settings_rc, b"settings"),
                (rockbox_rc, b"rockbox"),
            )
        ),
        "each selected init publishes its route during early-init",
    )
    check(
        "v38_route_services_preserved",
        b"service y2v36stockroute " in stock_rc
        and b"service y2v38setroute " in settings_rc
        and b"service y2v38rbroute " in rockbox_rc,
        "V38 fixed handoff services remain present",
    )

    guard = v39_recovery_entries["sbin/y2v39usbguard.sh"]
    check(
        "usb_guard_mode",
        guard["mode"] == 0o100750 and guard["uid"] == 0 and guard["gid"] == 0,
        {"mode": oct(guard["mode"]), "uid": guard["uid"], "gid": guard["gid"]},
    )
    guard_data = guard["data"]
    check(
        "usb_guard_semantics",
        b"/sys/class/android_usb/android0/state" in guard_data
        and b"com.android.systemui/.usb.UsbStorageActivity" in guard_data
        and b"CONFIGURED" in guard_data
        and b"CONNECTED" in guard_data
        and b"getprop $ROUTE_PROPERTY`\" = \"rockbox\"" in guard_data,
        "guard opens the SystemUI storage activity only while the fixed route is rockbox",
    )
    check(
        "usb_guard_init_service",
        b"service y2v39usbguard /system/bin/sh /sbin/y2v39usbguard.sh" in rockbox_rc
        and b"on property:sys.boot_completed=1\n    start y2v39usbguard" in rockbox_rc,
        {
            "name": builder.USB_GUARD_SERVICE,
            "length": len(builder.USB_GUARD_SERVICE),
        },
    )
    targeted_services = service_names(stock_rc) + service_names(settings_rc) + service_names(rockbox_rc)
    check(
        "all_target_service_names_within_android44_limit",
        all(len(name) <= 16 for name in targeted_services),
        {"maximum_seen": max(map(len, targeted_services)), "limit": 16},
    )
    check(
        "usb_guard_absent_from_stock_and_settings",
        builder.USB_GUARD_SERVICE.encode("ascii") not in stock_rc
        and builder.USB_GUARD_SERVICE.encode("ascii") not in settings_rc
        and "sbin/y2v39usbguard.sh" not in v39_boot_entries,
        "USB root helper exists only in the recovery/Rockbox ramdisk",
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
        "system_matches_verified_v39_build",
        sha256(OUT / "system.img") == sha256(SYSTEM_BUILD / "system.img"),
        sha256(OUT / "system.img"),
    )
    chunk_counts, block_size, total_chunks = sparse_chunk_types(OUT / "system.img")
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
        "native_libraries_exact_v36",
        native_hashes(APK) == native_hashes(V36_APK)
        and len(native_hashes(APK)) == 42,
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
        "apk_high_priority_home_shield",
        "Y2FirmwareHomeActivity" in aapt_output
        and len(home_category_lines) == 1
        and "android:priority(0x0101001c)=(type 0x10)0x3e8" in aapt_output,
        {
            "home_category_count": len(home_category_lines),
            "priority_1000": "android:priority(0x0101001c)=(type 0x10)0x3e8" in aapt_output,
        },
    )
    check(
        "old_android_key_selector_not_home",
        len(home_category_lines) == 1,
        "the only HOME filter belongs to Y2FirmwareHomeActivity",
    )

    with zipfile.ZipFile(APK) as archive:
        dex = archive.read("classes.dex")
    check(
        "apk_route_shield_dex",
        all(
            marker in dex
            for marker in (
                b"Y2FirmwareHomeActivity",
                b"Y2FirmwareRouteProperty",
                b"y2.firmware.route",
                b"black-route-shield",
                b"storage-mounted-reassert",
                b"firmwareRoute",
                b"y2_rockbox_v39_route_shield_marker.txt",
            )
        ),
        "V39 HOME, fixed-property guard, USB return, and marker strings are in classes.dex",
    )
    check(
        "apk_no_app_level_stock_disable_on_firmware_route",
        b"stock-hidden-by-firmware-home" in dex,
        "firmware receiver uses HOME shielding rather than rejected app-level pm disable",
    )

    manifest = json.loads(
        (OUT / "y2-v39-route-shield-usb.json").read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V39 manifest",
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v39-route-shield-usb",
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
        "# Y2 V39 Structural Validation",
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
        print("failed checks: " + ", ".join(failed))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
