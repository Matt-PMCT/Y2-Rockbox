#!/usr/bin/env python3
"""Validate V54 pre-HOME alternate-route dispatch and package safety."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v54-offline-validation"
JSON_OUT = LOG_DIR / "v54-structural-validation.json"
MD_OUT = LOG_DIR / "v54-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v54_builder", ROOT / "00_tools" / "build_y2_v54_prehome_route.py"
)
v53_validator = load_module(
    "v53_validator_base",
    ROOT / "00_tools" / "validate_y2_v53_sd_first_route_guard.py",
)
generic = v53_validator.generic
v52_validator = v53_validator.v52_validator


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def cpio_details(path: Path):
    blob = path.read_bytes()
    parts = builder.boot_tools.parse_boot_image(blob)
    _, cpio, label = builder.v53.v52.v40.v39_builder.parse_mtk_ramdisk(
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

    changed_vs_official = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256(builder.OFFICIAL / name)
    ]
    check(
        "expected_official_delta_only",
        changed_vs_official == ["lk.bin", "boot.img", "recovery.img", "system.img"],
        changed_vs_official,
    )
    check(
        "lk_exact_v53",
        sha256(builder.OUT / "lk.bin") == builder.EXPECTED_V53["lk.bin"],
        sha256(builder.OUT / "lk.bin"),
    )

    for image_name in ("boot.img", "recovery.img"):
        base_parts, base_label, base_entries = cpio_details(builder.V53 / image_name)
        out_parts, out_label, out_entries = cpio_details(builder.OUT / image_name)
        changed_entries = sorted(
            name
            for name in set(base_entries) | set(out_entries)
            if name not in base_entries
            or name not in out_entries
            or entry_signature(base_entries[name]) != entry_signature(out_entries[name])
        )
        expected = sorted(
            [
                builder.OLD_EARLY_PATH,
                builder.EARLY_PATH,
                "init.rc",
                "sbin/y2v36route.sh",
                "sbin/y2v40routeguard.sh",
            ]
            + (["factory_init.rc"] if image_name == "boot.img" else [])
            + (["sbin/y2v39usbguard.sh"] if image_name == "recovery.img" else [])
        )
        detail = {
            "changed_entries": changed_entries,
            "kernel_unchanged": out_parts["kernel"] == base_parts["kernel"],
            "label": out_label,
        }
        check(
            f"{image_name}_cpio_delta_exact",
            changed_entries == expected
            and out_parts["kernel"] == base_parts["kernel"]
            and out_label == base_label,
            detail,
        )
        check(
            f"{image_name}_v54_scripts_exact",
            builder.OLD_EARLY_PATH not in out_entries
            and out_entries[builder.EARLY_PATH]["data"]
            == builder.script_bytes(builder.EARLY_SOURCE)
            and out_entries["sbin/y2v40routeguard.sh"]["data"]
            == builder.script_bytes(builder.GUARD_SOURCE),
            {
                "early_sha256": sha256_bytes(out_entries[builder.EARLY_PATH]["data"]),
                "guard_sha256": sha256_bytes(
                    out_entries["sbin/y2v40routeguard.sh"]["data"]
                ),
            },
        )

    _, _, boot_entries = cpio_details(builder.OUT / "boot.img")
    _, _, recovery_entries = cpio_details(builder.OUT / "recovery.img")
    stock_rc = boot_entries["init.rc"]["data"]
    settings_rc = boot_entries["factory_init.rc"]["data"]
    rockbox_rc = recovery_entries["init.rc"]["data"]
    check(
        "sd_diagnostics_all_routes_at_post_fs_data",
        b"/sbin/y2v54earlydiag.sh stock" in stock_rc
        and b"/sbin/y2v54earlydiag.sh settings" in settings_rc
        and b"/sbin/y2v54earlydiag.sh rockbox" in rockbox_rc
        and all(
            rc.count(b"on post-fs-data\n    start y2v54earlydiag") == 1
            for rc in (stock_rc, settings_rc, rockbox_rc)
        ),
        "all Android routes retain V54 SD-first diagnostics",
    )
    check(
        "alternate_routes_dispatch_before_boot_complete",
        settings_rc.count(
            b"on post-fs-data\n    start y2v38setroute\n    start y2v40routeguard"
        )
        == 1
        and rockbox_rc.count(
            b"on post-fs-data\n    start y2v38rbroute\n    start y2v40routeguard"
        )
        == 1
        and b"on property:sys.boot_completed=1\n    start y2v38setroute" not in settings_rc
        and b"on property:sys.boot_completed=1\n    start y2v38rbroute" not in rockbox_rc,
        "Settings and Rockbox dispatch at post-fs-data, route first and guard second",
    )
    check(
        "normal_stock_route_still_waits_for_boot_complete",
        b"on property:sys.boot_completed=1" in stock_rc
        and b"on post-fs-data\n    start y2v38stockroute" not in stock_rc,
        "normal no-key stock sequencing is not moved early",
    )

    early = builder.script_bytes(builder.EARLY_SOURCE)
    guard = builder.script_bytes(builder.GUARD_SOURCE)
    route = builder.v54_route_script()
    check(
        "sd_first_contract_complete",
        all(
            token in early
            for token in (
                b"/data/local/tmp/Y2_V54_DEBUG",
                b"/storage/sdcard1",
                b"Y2_V54_DEBUG/$SESSION",
                b"result=copied",
                b"0|1|2|3|5|10|15|30|60|120|180|300|600|900|1200",
            )
        ),
        "post-fs-data logger copies immediately when removable SD mounts",
    )
    check(
        "package_ready_route_broadcast",
        b"while [ \"$ATTEMPT\" -lt 30 ]" in route
        and b"pm path org.rockbox" in route
        and b"am broadcast -a \"$ACTION\" --es route \"$ROUTE\"" in route
        and b"copy_all_storage\n\n{" in route,
        "pre-HOME service waits for Package Manager, then broadcasts the fixed route",
    )
    check(
        "foreground_guard_fail_safe",
        all(
            token in guard
            for token in (
                b"trigger=post-fs-data",
                b"target_is_foreground",
                b"target-never-foreground",
                b"exit-without-kill",
                b"kill-background-stock-process",
                b"request-target",
            )
        )
        and guard.find(b"target_is_foreground") < guard.find(b"kill -9")
        and b"am force-stop" not in guard
        and b"pm disable" not in guard,
        "early guard still cannot clean stock until target foreground is proven",
    )

    shell_results = {}
    for path in (
        builder.EARLY_SOURCE,
        builder.GUARD_SOURCE,
        ROOT / "00_tools" / "build_rockbox_y2_v54_prehome_route_wsl.sh",
        ROOT / "00_tools" / "build_y2_rockbox_v54_system.sh",
    ):
        result = subprocess.run(
            [
                "wsl",
                "-d",
                "Ubuntu",
                "--cd",
                str(ROOT),
                "sh",
                "-n",
                str(path.relative_to(ROOT)).replace("\\", "/"),
            ],
            capture_output=True,
            text=True,
        )
        shell_results[path.name] = {
            "returncode": result.returncode,
            "stderr": result.stderr.strip(),
        }
    check(
        "new_shell_sources_parse",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    aapt_output = subprocess.check_output(
        [str(AAPT), "dump", "xmltree", str(builder.V54_APK), "AndroidManifest.xml"],
        text=True,
        errors="replace",
    )
    home_count = aapt_output.count(
        'A: android:name(0x01010003)="android.intent.category.HOME"'
    )
    check(
        "firmware_home_registration_absent",
        home_count == 0,
        {"home_category_count": home_count},
    )

    v42_apk = builder.v53.v52.v51.V42_APK
    v42_native = v52_validator.native_hashes(v42_apk)
    v54_native = v52_validator.native_hashes(builder.V54_APK)
    check(
        "all_42_native_libraries_exact_v42",
        v42_native == v54_native and len(v54_native) == 42,
        {"library_count": len(v54_native)},
    )

    with tempfile.TemporaryDirectory(prefix="y2-v54-smali-") as temp:
        temp_root = Path(temp)
        v53_smali = temp_root / "v53"
        v54_smali = temp_root / "v54"
        v52_validator.v51_validator.disassemble(builder.v53.V53_APK, v53_smali)
        v52_validator.v51_validator.disassemble(builder.V54_APK, v54_smali)
        v53_classes = v52_validator.v51_validator.tree_hashes(v53_smali)
        v54_classes = v52_validator.v51_validator.tree_hashes(v54_smali)
        changed_classes = sorted(
            name
            for name in set(v53_classes) | set(v54_classes)
            if v53_classes.get(name) != v54_classes.get(name)
        )
        marker = (v54_smali / "org/rockbox/Y2Marker.smali").read_text(
            encoding="utf-8"
        )
        receiver = (
            v54_smali / "org/rockbox/Y2FirmwareRouteReceiver.smali"
        ).read_text(encoding="utf-8")
    check(
        "compiled_class_delta_exact",
        changed_classes
        == sorted(
            [
                "org/rockbox/Y2FirmwareRouteReceiver.smali",
                "org/rockbox/Y2Marker.smali",
            ]
        ),
        changed_classes,
    )
    check(
        "compiled_v54_identity_and_sd_paths",
        'BUILD_VERSION:Ljava/lang/String; = "54"' in marker
        and "/storage/sdcard1" in marker
        and "/mnt/external_sd" in marker
        and "started pre-HOME RockboxActivity" in receiver,
        "V54 marker identity, removable SD aliases and route message are compiled",
    )

    system_dump = (
        ROOT
        / "12_build_outputs"
        / "y2-rockbox-system-prototype-v54-prehome-route"
        / "Rockbox.dump.apk"
    )
    check(
        "system_contains_exact_v54_apk",
        system_dump.is_file() and sha256(system_dump) == sha256(builder.V54_APK),
        sha256(system_dump) if system_dump.is_file() else "missing",
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    layout = v52_validator.v47_validator.sparse_layout(builder.OUT / "system.img")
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
        "system": (layout["expanded_size"], int(scatter["ANDROID"]["partition_size"])),
    }
    check(
        "changed_images_fit_partitions",
        all(size <= limit for size, limit in partition_fit.values()),
        {
            name: {"size": size, "partition": limit}
            for name, (size, limit) in partition_fit.items()
        },
    )
    check(
        "system_sparse_valid_no_fill",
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
            "missing_required_files": generic_result.get("missing_required_files", []),
        },
    )

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "build": "y2-v54-prehome-route",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V54 Structural Validation",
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
