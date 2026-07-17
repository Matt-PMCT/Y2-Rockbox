#!/usr/bin/env python3
"""Validate the V52 observable route-restoration package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v52-offline-validation"
JSON_OUT = LOG_DIR / "v52-structural-validation.json"
MD_OUT = LOG_DIR / "v52-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v52_builder", ROOT / "00_tools" / "build_y2_v52_observable_routes.py"
)
v51_validator = load_module(
    "v51_validator_base",
    ROOT / "00_tools" / "validate_y2_v51_full_stock_v42_boot_no_firmware_home.py",
)
v47_validator = load_module(
    "v47_validator_base",
    ROOT / "00_tools" / "validate_y2_v47_full_stock_v42_system_isolation.py",
)
generic = load_module(
    "y2_firmware_validator", ROOT / "00_tools" / "y2_firmware_validator.py"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def apk_entries(path: Path) -> dict[str, str]:
    return v51_validator.apk_entries(path)


def native_hashes(path: Path) -> dict[str, str]:
    return v51_validator.native_hashes(path)


def cpio_details(path: Path):
    blob = path.read_bytes()
    parts = builder.boot_tools.parse_boot_image(blob)
    _, cpio, label = builder.v40.v39_builder.parse_mtk_ramdisk(parts["ramdisk"])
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
    check("zip_has_no_duplicate_members", len(names) == len(members), names)
    check(
        "zip_members_exact",
        members == expected_members,
        {
            "missing": sorted(expected_members - members),
            "extra": sorted(members - expected_members),
        },
    )
    check(
        "zip_members_match_output",
        all(member_hashes[name] == sha256(builder.OUT / name) for name in members),
        "all ZIP members exactly match the output directory",
    )

    changed_vs_official = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256(builder.OFFICIAL / name)
    ]
    expected_changed = ["lk.bin", "boot.img", "recovery.img", "system.img"]
    check(
        "expected_official_delta_only",
        changed_vs_official == expected_changed,
        changed_vs_official,
    )
    check(
        "all_nonroute_nonsystem_files_exact_official",
        all(
            sha256(builder.OUT / name) == sha256(builder.OFFICIAL / name)
            for name in builder.FILES
            if name not in set(expected_changed)
        ),
        [name for name in builder.FILES if name not in set(expected_changed)],
    )
    check(
        "verified_route_source_hashes",
        sha256(builder.V44 / "lk.bin") == builder.EXPECTED_V44_LK_SHA256
        and sha256(builder.V44 / "boot.img") == builder.EXPECTED_V44_BOOT_SHA256
        and sha256(builder.V44 / "recovery.img")
        == builder.EXPECTED_V44_RECOVERY_SHA256,
        {
            name: sha256(builder.V44 / name)
            for name in ("lk.bin", "boot.img", "recovery.img")
        },
    )
    check(
        "lk_is_exact_v42_v44_route_lk",
        sha256(builder.OUT / "lk.bin") == builder.EXPECTED_V44_LK_SHA256,
        sha256(builder.OUT / "lk.bin"),
    )
    check(
        "v52_system_and_apk_hashes_verified",
        sha256(builder.OUT / "system.img") == builder.EXPECTED_V52_SYSTEM_SHA256
        and sha256(builder.V52_APK) == builder.EXPECTED_V52_APK_SHA256,
        {
            "system": sha256(builder.OUT / "system.img"),
            "apk": sha256(builder.V52_APK),
        },
    )
    system_build = builder.V52_SYSTEM.parent
    check(
        "injected_apk_dump_exact",
        sha256(builder.V52_APK) == sha256(system_build / "Rockbox.dump.apk"),
        sha256(system_build / "Rockbox.dump.apk"),
    )

    v42_apk = builder.v51.V42_APK
    v51_apk = builder.v51.V51_APK
    v42_native = native_hashes(v42_apk)
    v52_native = native_hashes(builder.V52_APK)
    check(
        "all_42_native_libraries_exact_v42",
        v42_native == v52_native and len(v52_native) == 42,
        {"library_count": len(v52_native), "changed_count": 0},
    )
    v51_entries = apk_entries(v51_apk)
    v52_entries = apk_entries(builder.V52_APK)
    changed_apk_entries = sorted(
        name
        for name in set(v51_entries) | set(v52_entries)
        if v51_entries.get(name) != v52_entries.get(name)
    )
    expected_apk_entries = sorted(
        [
            "META-INF/ANDROIDD.RSA",
            "META-INF/ANDROIDD.SF",
            "META-INF/MANIFEST.MF",
            "classes.dex",
        ]
    )
    check(
        "apk_changes_only_dex_and_signatures_from_v51",
        changed_apk_entries == expected_apk_entries,
        changed_apk_entries,
    )

    with tempfile.TemporaryDirectory(prefix="y2-v52-smali-") as temp:
        temp_root = Path(temp)
        v51_smali = temp_root / "v51"
        v52_smali = temp_root / "v52"
        v51_validator.disassemble(v51_apk, v51_smali)
        v51_validator.disassemble(builder.V52_APK, v52_smali)
        v51_classes = v51_validator.tree_hashes(v51_smali)
        v52_classes = v51_validator.tree_hashes(v52_smali)
        changed_classes = sorted(
            name
            for name in set(v51_classes) | set(v52_classes)
            if v51_classes.get(name) != v52_classes.get(name)
        )
        marker = (v52_smali / "org/rockbox/Y2Marker.smali").read_text(
            encoding="utf-8"
        )
        receiver = (
            v52_smali / "org/rockbox/Y2FirmwareRouteReceiver.smali"
        ).read_text(encoding="utf-8")
    expected_classes = sorted(
        [
            "org/rockbox/Y2FirmwareRouteReceiver.smali",
            "org/rockbox/Y2Marker.smali",
        ]
    )
    check(
        "compiled_class_delta_exact",
        changed_classes == expected_classes and len(v51_classes) == len(v52_classes),
        {
            "changed_classes": changed_classes,
            "v51_class_count": len(v51_classes),
            "v52_class_count": len(v52_classes),
        },
    )
    check(
        "compiled_home_activity_exact_v51",
        v51_classes.get("org/rockbox/Y2FirmwareHomeActivity.smali")
        == v52_classes.get("org/rockbox/Y2FirmwareHomeActivity.smali"),
        "Y2FirmwareHomeActivity compiled code is unchanged from V51",
    )
    check(
        "compiled_v52_diagnostic_identity",
        "y2_rockbox_v52_observable_routes_marker.txt" in marker
        and "y2_rockbox_v52_observable_routes_snapshot.txt" in marker
        and 'BUILD_VERSION:Ljava/lang/String; = "52"' in marker
        and "firmware-home-registration-absent" in receiver
        and "stock-hidden-by-firmware-home" not in receiver,
        "V52 marker names and accurate no-HOME route message are compiled",
    )

    aapt_output = subprocess.check_output(
        [str(AAPT), "dump", "xmltree", str(builder.V52_APK), "AndroidManifest.xml"],
        text=True,
        errors="replace",
    )
    home_category_count = aapt_output.count(
        'A: android:name(0x01010003)="android.intent.category.HOME"'
    )
    check(
        "firmware_home_registration_still_absent",
        home_category_count == 0
        and aapt_output.count(
            'A: android:name(0x01010003)=".Y2FirmwareHomeActivity"'
        )
        == 1,
        {"home_category_count": home_category_count},
    )

    image_details = {}
    for image_name in ("boot.img", "recovery.img"):
        base_parts, base_label, base_entries = cpio_details(builder.V44 / image_name)
        out_parts, out_label, out_entries = cpio_details(builder.OUT / image_name)
        changed_entries = sorted(
            name
            for name in set(base_entries) | set(out_entries)
            if name not in base_entries
            or name not in out_entries
            or entry_signature(base_entries[name]) != entry_signature(out_entries[name])
        )
        expected_entries = sorted(
            ["sbin/y2v36route.sh", "sbin/y2v40routeguard.sh"]
            + (["sbin/y2v39usbguard.sh"] if image_name == "recovery.img" else [])
        )
        image_details[image_name] = {
            "changed_entries": changed_entries,
            "label": out_label,
            "kernel_unchanged": out_parts["kernel"] == base_parts["kernel"],
        }
        check(
            f"{image_name}_cpio_delta_exact",
            changed_entries == expected_entries
            and out_label == base_label
            and out_parts["kernel"] == base_parts["kernel"],
            image_details[image_name],
        )
        for cpio_name, source in builder.SCRIPT_INPUTS.items():
            check(
                f"{image_name}_{Path(cpio_name).name}_exact",
                out_entries[cpio_name]["data"] == builder.script_bytes(source),
                sha256_bytes(out_entries[cpio_name]["data"]),
            )
        if image_name == "recovery.img":
            check(
                "recovery_usb_guard_script_exact",
                out_entries["sbin/y2v39usbguard.sh"]["data"]
                == builder.script_bytes(builder.USB_SCRIPT_INPUT),
                sha256_bytes(out_entries["sbin/y2v39usbguard.sh"]["data"]),
            )

    route_script = builder.script_bytes(builder.SCRIPT_INPUTS["sbin/y2v36route.sh"])
    route_guard = builder.script_bytes(
        builder.SCRIPT_INPUTS["sbin/y2v40routeguard.sh"]
    )
    usb_guard = builder.script_bytes(builder.USB_SCRIPT_INPUT)
    check(
        "diagnostic_contract_complete",
        all(
            token in route_script
            for token in (
                b"/data/local/tmp/Y2_V52_DEBUG",
                b"MAX_SECONDS=1200",
                b"SAMPLE_SECONDS=15",
                b"logcat -v threadtime -f",
                b"getevent -lt",
                b"22-state-timeline.txt",
                b"30-power-snapshots.txt",
                b"33-usb-storage-snapshots.txt",
                b"34-wakelock-alarm-snapshots.txt",
                b"/storage/sdcard0",
                b"/storage/sdcard1",
                b"23-copy-events.txt",
            )
        ),
        "bounded continuous logs, timed state snapshots, and both storage targets",
    )
    check(
        "route_guard_is_process_only",
        b"kill -9" in route_guard
        and b"process-only-no-package-state" in route_guard
        and b"am force-stop" not in route_guard
        and b"pm disable" not in route_guard
        and b"set-stopped-state" not in route_guard,
        "alternate routes terminate only exact running stock processes",
    )
    check(
        "usb_guard_logs_state_changes",
        b"usb_state_change" in usb_guard
        and b"UsbStorageActivity" in usb_guard
        and b"start-result" in usb_guard,
        "Rockbox USB guard records state transitions and launch results",
    )
    shell_results = {}
    for path in (
        ROOT / "00_tools" / "y2v52route.sh",
        ROOT / "00_tools" / "y2v52routeguard.sh",
        ROOT / "00_tools" / "y2v52usbguard.sh",
    ):
        result = subprocess.run(
            ["wsl", "-d", "Ubuntu", "--cd", str(ROOT), "sh", "-n", str(path.relative_to(ROOT)).replace("\\", "/")],
            capture_output=True,
            text=True,
        )
        shell_results[path.name] = {
            "returncode": result.returncode,
            "stderr": result.stderr.strip(),
        }
    check(
        "diagnostic_scripts_posix_syntax",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    _, _, boot_entries = cpio_details(builder.OUT / "boot.img")
    _, _, recovery_entries = cpio_details(builder.OUT / "recovery.img")
    stock_rc = boot_entries["init.rc"]["data"]
    settings_rc = boot_entries["factory_init.rc"]["data"]
    rockbox_rc = recovery_entries["init.rc"]["data"]
    check(
        "route_hooks_preserved",
        b"start y2v36stockroute" in stock_rc
        and b"setprop y2.firmware.route stock" in stock_rc
        and b"y2v40routeguard" not in stock_rc
        and b"start y2v40routeguard" in settings_rc
        and b"start y2v38setroute" in settings_rc
        and b"setprop y2.firmware.route settings" in settings_rc
        and b"start y2v40routeguard" in rockbox_rc
        and b"start y2v38rbroute" in rockbox_rc
        and b"start y2v39usbguard" in rockbox_rc
        and b"setprop y2.firmware.route rockbox" in rockbox_rc,
        "stock, settings, Rockbox, guard, and USB hooks remain in their original scopes",
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    layout = v47_validator.sparse_layout(builder.OUT / "system.img")
    partition_fit = {
        "lk": {
            "size": (builder.OUT / "lk.bin").stat().st_size,
            "partition": int(scatter["UBOOT"]["partition_size"]),
        },
        "boot": {
            "size": (builder.OUT / "boot.img").stat().st_size,
            "partition": int(scatter["BOOTIMG"]["partition_size"]),
        },
        "recovery": {
            "size": (builder.OUT / "recovery.img").stat().st_size,
            "partition": int(scatter["RECOVERY"]["partition_size"]),
        },
        "system": {
            "size": layout["expanded_size"],
            "partition": int(scatter["ANDROID"]["partition_size"]),
        },
    }
    check(
        "all_changed_images_fit_partitions",
        all(item["size"] <= item["partition"] for item in partition_fit.values()),
        partition_fit,
    )
    check(
        "system_sparse_layout_valid_no_fill",
        layout["major"] == 1
        and set(layout["chunk_counts"]).issubset({"0xcac1", "0xcac3"})
        and "0xcac1" in layout["chunk_counts"],
        layout,
    )
    e2fsck = (system_build / "e2fsck.txt").read_text(encoding="utf-8")
    check(
        "ext4_check_clean",
        "Pass 5: Checking group summary information" in e2fsck
        and "UNEXPECTED INCONSISTENCY" not in e2fsck,
        e2fsck.splitlines()[-1],
    )
    inode_stat = (system_build / "Rockbox.debugfs.stat.txt").read_text(
        encoding="utf-8"
    )
    check(
        "fixed_ext4_build_timestamp",
        inode_stat.count("0x6a58d5d0") == 4,
        "all four APK inode timestamps use the fixed V52 epoch",
    )

    manifest = json.loads(
        (builder.OUT / builder.REPORT_JSON).read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(builder.OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the package manifest",
    )
    check(
        "manifest_encodes_scope_logging_and_safety",
        manifest["android"]["home_categories"] == 0
        and manifest["diagnostics"]["bounded"]
        and manifest["diagnostics"]["duration_seconds"] == 1200
        and "Gate A" in manifest["physical_boundary"]
        and "Volume Down" in manifest["physical_boundary"]
        and "Download Only" in manifest["flash_safety"]
        and "Never" in manifest["flash_safety"],
        {
            "physical_boundary": manifest["physical_boundary"],
            "flash_safety": manifest["flash_safety"],
            "diagnostics": manifest["diagnostics"],
        },
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v52-observable-routes",
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": sha256(builder.ZIP),
        "apk_sha256": sha256(builder.V52_APK),
        "lk_sha256": sha256(builder.OUT / "lk.bin"),
        "boot_sha256": sha256(builder.OUT / "boot.img"),
        "recovery_sha256": sha256(builder.OUT / "recovery.img"),
        "system_sha256": sha256(builder.OUT / "system.img"),
        "changed_files_vs_official": changed_vs_official,
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V52 Structural Validation",
        "",
        f"Overall: {'PASS' if passed else 'FAIL'}",
        "",
        f"Checks: {len(checks)}",
        "",
        f"ZIP SHA-256: {report['zip_sha256']}",
        "",
        "| Check | Result | Detail |",
        "| --- | --- | --- |",
    ]
    for name, item in checks.items():
        detail = json.dumps(item["detail"], sort_keys=True).replace("|", "\\|")
        lines.append(
            f"| {name} | {'PASS' if item['passed'] else 'FAIL'} | {detail} |"
        )
    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": passed,
                "check_count": len(checks),
                "zip_sha256": report["zip_sha256"],
                "changed_files_vs_official": changed_vs_official,
                "json": str(JSON_OUT.relative_to(ROOT)),
                "markdown": str(MD_OUT.relative_to(ROOT)),
            },
            indent=2,
        )
    )
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
