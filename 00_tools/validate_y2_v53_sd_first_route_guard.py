#!/usr/bin/env python3
"""Validate the V53 SD-first foreground route-guard package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v53-offline-validation"
JSON_OUT = LOG_DIR / "v53-structural-validation.json"
MD_OUT = LOG_DIR / "v53-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v53_builder", ROOT / "00_tools" / "build_y2_v53_sd_first_route_guard.py"
)
v52_validator = load_module(
    "v52_validator_base", ROOT / "00_tools" / "validate_y2_v52_observable_routes.py"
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


def cpio_details(path: Path):
    blob = path.read_bytes()
    parts = builder.boot_tools.parse_boot_image(blob)
    _, cpio, label = builder.v52.v40.v39_builder.parse_mtk_ramdisk(parts["ramdisk"])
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
        "lk_exact_v52_route_lk",
        sha256(builder.OUT / "lk.bin") == builder.EXPECTED_V52_LK_SHA256,
        sha256(builder.OUT / "lk.bin"),
    )

    image_details = {}
    for image_name in ("boot.img", "recovery.img"):
        base_parts, base_label, base_entries = cpio_details(builder.V52 / image_name)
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
                "init.rc",
                builder.EARLY_PATH,
                "sbin/y2v36route.sh",
                "sbin/y2v40routeguard.sh",
            ]
            + (["factory_init.rc"] if image_name == "boot.img" else [])
            + (["sbin/y2v39usbguard.sh"] if image_name == "recovery.img" else [])
        )
        image_details[image_name] = {
            "changed_entries": changed_entries,
            "kernel_unchanged": out_parts["kernel"] == base_parts["kernel"],
            "label": out_label,
        }
        check(
            f"{image_name}_cpio_delta_exact",
            changed_entries == expected
            and out_parts["kernel"] == base_parts["kernel"]
            and out_label == base_label,
            image_details[image_name],
        )
        check(
            f"{image_name}_early_script_exact",
            out_entries[builder.EARLY_PATH]["data"]
            == builder.script_bytes(builder.EARLY_SOURCE),
            sha256_bytes(out_entries[builder.EARLY_PATH]["data"]),
        )
        check(
            f"{image_name}_guard_script_exact",
            out_entries["sbin/y2v40routeguard.sh"]["data"]
            == builder.script_bytes(builder.GUARD_SOURCE),
            sha256_bytes(out_entries["sbin/y2v40routeguard.sh"]["data"]),
        )

    _, _, boot_entries = cpio_details(builder.OUT / "boot.img")
    _, _, recovery_entries = cpio_details(builder.OUT / "recovery.img")
    stock_rc = boot_entries["init.rc"]["data"]
    settings_rc = boot_entries["factory_init.rc"]["data"]
    rockbox_rc = recovery_entries["init.rc"]["data"]
    check(
        "early_diagnostics_all_android_routes",
        b"/sbin/y2v53earlydiag.sh stock" in stock_rc
        and b"/sbin/y2v53earlydiag.sh settings" in settings_rc
        and b"/sbin/y2v53earlydiag.sh rockbox" in rockbox_rc
        and all(
            rc.count(b"on post-fs-data\n    start y2v53earlydiag") == 1
            for rc in (stock_rc, settings_rc, rockbox_rc)
        ),
        "stock, settings and Rockbox start the SD-first logger at post-fs-data",
    )
    check(
        "selected_route_starts_before_guard",
        b"on property:sys.boot_completed=1\n    start y2v38setroute\n    start y2v40routeguard"
        in settings_rc
        and b"on property:sys.boot_completed=1\n    start y2v38rbroute\n    start y2v40routeguard"
        in rockbox_rc,
        "alternate route dispatcher is started before its guard",
    )

    early = builder.script_bytes(builder.EARLY_SOURCE)
    guard = builder.script_bytes(builder.GUARD_SOURCE)
    route = builder.v53_route_script()
    check(
        "sd_first_contract_complete",
        all(
            token in early
            for token in (
                b"/data/local/tmp/Y2_V53_DEBUG",
                b"/storage/sdcard1",
                b"Y2_V53_DEBUG/$SESSION",
                b".mounted-$LABEL",
                b"result=copied",
                b"0|1|2|3|5|10|15|30|60|120|180|300|600|900|1200",
            )
        ),
        "post-fs-data logger polls and copies immediately on removable-SD mount",
    )
    check(
        "foreground_guard_fail_safe",
        all(
            token in guard
            for token in (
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
        "guard cannot clean stock until the selected target is foreground",
    )
    check(
        "route_logger_copies_at_boot_completion",
        b"SAMPLE_SECONDS=5" in route
        and b"/storage/sdcard1" in route
        and b"Y2_V53_DEBUG" in route
        and b"copy_all_storage\n\n{\n    echo \"date=" in route,
        "route logger copies before dispatch and at five-second intervals",
    )

    shell_results = {}
    for path in (
        builder.EARLY_SOURCE,
        builder.GUARD_SOURCE,
        ROOT / "00_tools" / "build_rockbox_y2_v53_sd_first_route_guard_wsl.sh",
        ROOT / "00_tools" / "build_y2_rockbox_v53_system.sh",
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
        [str(AAPT), "dump", "xmltree", str(builder.V53_APK), "AndroidManifest.xml"],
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

    v42_apk = builder.v52.v51.V42_APK
    v42_native = v52_validator.native_hashes(v42_apk)
    v53_native = v52_validator.native_hashes(builder.V53_APK)
    check(
        "all_42_native_libraries_exact_v42",
        v42_native == v53_native and len(v53_native) == 42,
        {"library_count": len(v53_native)},
    )

    with tempfile.TemporaryDirectory(prefix="y2-v53-smali-") as temp:
        temp_root = Path(temp)
        v52_smali = temp_root / "v52"
        v53_smali = temp_root / "v53"
        v52_validator.v51_validator.disassemble(builder.v52.V52_APK, v52_smali)
        v52_validator.v51_validator.disassemble(builder.V53_APK, v53_smali)
        v52_classes = v52_validator.v51_validator.tree_hashes(v52_smali)
        v53_classes = v52_validator.v51_validator.tree_hashes(v53_smali)
        changed_classes = sorted(
            name
            for name in set(v52_classes) | set(v53_classes)
            if v52_classes.get(name) != v53_classes.get(name)
        )
        marker = (v53_smali / "org/rockbox/Y2Marker.smali").read_text(
            encoding="utf-8"
        )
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
        "compiled_direct_removable_sd_markers",
        'BUILD_VERSION:Ljava/lang/String; = "53"' in marker
        and "/storage/sdcard1" in marker
        and "/mnt/external_sd" in marker,
        "V53 app markers directly include both removable-SD aliases",
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    layout = v52_validator.v47_validator.sparse_layout(builder.OUT / "system.img")
    partition_fit = {
        "lk": ((builder.OUT / "lk.bin").stat().st_size, int(scatter["UBOOT"]["partition_size"])),
        "boot": ((builder.OUT / "boot.img").stat().st_size, int(scatter["BOOTIMG"]["partition_size"])),
        "recovery": ((builder.OUT / "recovery.img").stat().st_size, int(scatter["RECOVERY"]["partition_size"])),
        "system": (layout["expanded_size"], int(scatter["ANDROID"]["partition_size"])),
    }
    check(
        "changed_images_fit_partitions",
        all(size <= limit for size, limit in partition_fit.values()),
        {name: {"size": size, "partition": limit} for name, (size, limit) in partition_fit.items()},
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
        "build": "y2-v53-sd-first-route-guard",
        "passed": all(item["passed"] for item in checks.values()),
        "checks_passed": sum(item["passed"] for item in checks.values()),
        "checks_total": len(checks),
        "checks": checks,
    }
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V53 Structural Validation",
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
