#!/usr/bin/env python3
"""Validate the V50 resident-stock-HOME corrective isolation package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v50-offline-validation"
JSON_OUT = LOG_DIR / "v50-structural-validation.json"
MD_OUT = LOG_DIR / "v50-structural-validation.md"
SMALI_DIR = ROOT / "13_external_tools" / "smali"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"
SOURCE_REPO = ROOT / "11_rockbox_android" / "rockbox-y1"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v50_builder",
    ROOT / "00_tools" / "build_y2_v50_full_stock_v42_boot_resident_home.py",
)
generic = load_module("y2_firmware_validator", ROOT / "00_tools" / "y2_firmware_validator.py")
v47_validator = load_module(
    "v47_validator_base",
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


def apk_entries(path: Path) -> dict[str, str]:
    with zipfile.ZipFile(path) as archive:
        return {name: sha256_bytes(archive.read(name)) for name in archive.namelist()}


def native_hashes(path: Path) -> dict[str, str]:
    return {
        name: digest
        for name, digest in apk_entries(path).items()
        if name.startswith("lib/armeabi/") and name.endswith(".so")
    }


def disassemble(apk: Path, destination: Path) -> None:
    subprocess.run(
        [
            "java",
            "-cp",
            str(SMALI_DIR / "*"),
            "org.jf.baksmali.Main",
            "d",
            str(apk),
            "-o",
            str(destination),
        ],
        check=True,
        capture_output=True,
        text=True,
    )


def tree_hashes(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted(root.rglob("*.smali"))
    }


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
        {"missing": sorted(expected_members - members), "extra": sorted(members - expected_members)},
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
    check(
        "only_boot_and_system_differ_from_official",
        changed_vs_official == ["boot.img", "system.img"],
        changed_vs_official,
    )
    check(
        "boot_is_exact_verified_v42",
        sha256(builder.OUT / "boot.img") == builder.EXPECTED_V42_BOOT_SHA256,
        sha256(builder.OUT / "boot.img"),
    )
    check(
        "system_is_exact_verified_v50",
        sha256(builder.OUT / "system.img") == builder.EXPECTED_V50_SYSTEM_SHA256,
        sha256(builder.OUT / "system.img"),
    )
    check(
        "all_other_files_are_exact_official",
        all(
            sha256(builder.OUT / name) == sha256(builder.OFFICIAL / name)
            for name in builder.FILES
            if name not in {"boot.img", "system.img"}
        ),
        [name for name in builder.FILES if name not in {"boot.img", "system.img"}],
    )
    check(
        "verified_source_hashes",
        sha256(builder.V42_ZIP) == builder.EXPECTED_V42_ZIP_SHA256
        and sha256(builder.OFFICIAL / "boot.img") == builder.EXPECTED_OFFICIAL_BOOT_SHA256
        and sha256(builder.OFFICIAL / "system.img") == builder.EXPECTED_OFFICIAL_SYSTEM_SHA256,
        {
            "v42_zip": sha256(builder.V42_ZIP),
            "official_boot": sha256(builder.OFFICIAL / "boot.img"),
            "official_system": sha256(builder.OFFICIAL / "system.img"),
        },
    )
    check(
        "v50_apk_hash_verified",
        sha256(builder.V50_APK) == builder.EXPECTED_V50_APK_SHA256,
        sha256(builder.V50_APK),
    )
    check(
        "injected_apk_dump_exact",
        sha256(builder.V50_APK) == sha256(builder.SYSTEM_BUILD / "Rockbox.dump.apk"),
        sha256(builder.SYSTEM_BUILD / "Rockbox.dump.apk"),
    )

    v42_entries = apk_entries(builder.V42_APK)
    v50_entries = apk_entries(builder.V50_APK)
    changed_apk_entries = sorted(
        name for name in set(v42_entries) | set(v50_entries)
        if v42_entries.get(name) != v50_entries.get(name)
    )
    expected_apk_changes = sorted(
        ["META-INF/ANDROIDD.RSA", "META-INF/ANDROIDD.SF", "META-INF/MANIFEST.MF", "classes.dex"]
    )
    check(
        "apk_only_dex_and_signatures_changed_from_v42",
        changed_apk_entries == expected_apk_changes,
        changed_apk_entries,
    )
    v42_native = native_hashes(builder.V42_APK)
    v50_native = native_hashes(builder.V50_APK)
    check(
        "all_42_native_libraries_exact_v42",
        v42_native == v50_native and len(v50_native) == 42,
        {"library_count": len(v50_native), "changed_count": 0},
    )

    with tempfile.TemporaryDirectory(prefix="y2-v50-smali-") as temp:
        temp_root = Path(temp)
        v42_smali = temp_root / "v42"
        v50_smali = temp_root / "v50"
        disassemble(builder.V42_APK, v42_smali)
        disassemble(builder.V50_APK, v50_smali)
        v42_classes = tree_hashes(v42_smali)
        v50_classes = tree_hashes(v50_smali)
        changed_classes = sorted(
            name for name in set(v42_classes) | set(v50_classes)
            if v42_classes.get(name) != v50_classes.get(name)
        )
        expected_classes = sorted(
            [
                "org/rockbox/Y2FirmwareHomeActivity.smali",
                "org/rockbox/Y2Marker.smali",
            ]
        )
        home_v42 = (v42_smali / expected_classes[0]).read_text(encoding="utf-8")
        home_v50 = (v50_smali / expected_classes[0]).read_text(encoding="utf-8")
        marker_v50 = (v50_smali / expected_classes[1]).read_text(encoding="utf-8")
    check(
        "compiled_class_delta_exact",
        changed_classes == expected_classes and len(v42_classes) == len(v50_classes),
        {
            "changed_classes": changed_classes,
            "v42_class_count": len(v42_classes),
            "v50_class_count": len(v50_classes),
        },
    )
    check(
        "compiled_home_finish_removed",
        "Y2FirmwareHomeActivity;->finish()V" in home_v42
        and "Y2FirmwareHomeActivity;->finish()V" not in home_v50
        and "FirmwareHome:started stock SplashActivity; remaining resident" in home_v50,
        "V42 finishes after stock launch; V50 remains resident behind stock",
    )
    check(
        "compiled_v50_marker_unique",
        "y2_rockbox_v50_resident_stock_home_marker.txt" in marker_v50
        and 'BUILD_VERSION:Ljava/lang/String; = "50"' in marker_v50,
        "V50 diagnostic filenames and build version are present in compiled code",
    )

    aapt_output = subprocess.check_output(
        [str(AAPT), "dump", "xmltree", str(builder.V50_APK), "AndroidManifest.xml"],
        text=True,
        errors="replace",
    )
    home_lines = [
        line for line in aapt_output.splitlines()
        if 'A: android:name(0x01010003)="android.intent.category.HOME"' in line
    ]
    check(
        "priority_home_manifest_preserved",
        "Y2FirmwareHomeActivity" in aapt_output
        and len(home_lines) == 1
        and "android:priority(0x0101001c)=(type 0x10)0x3e8" in aapt_output,
        {"home_category_count": len(home_lines), "priority": 1000},
    )

    source_diff = subprocess.check_output(
        ["git", "-C", str(SOURCE_REPO), "diff", "--name-only", "HEAD^"],
        text=True,
    ).splitlines()
    check(
        "source_is_exact_v42_except_home_and_marker",
        source_diff
        == [
            "android/src/org/rockbox/Y2FirmwareHomeActivity.java",
            "android/src/org/rockbox/Y2Marker.java",
        ],
        source_diff,
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    boot_partition_size = int(scatter["BOOTIMG"]["partition_size"])
    android_partition_size = int(scatter["ANDROID"]["partition_size"])
    layout = v47_validator.sparse_layout(builder.OUT / "system.img")
    check(
        "boot_fits_partition",
        (builder.OUT / "boot.img").stat().st_size <= boot_partition_size,
        {"size": (builder.OUT / "boot.img").stat().st_size, "partition": boot_partition_size},
    )
    check(
        "system_sparse_layout_valid_no_fill",
        layout["major"] == 1
        and set(layout["chunk_counts"]).issubset({"0xcac1", "0xcac3"})
        and "0xcac1" in layout["chunk_counts"],
        layout,
    )
    check(
        "system_fits_partition",
        layout["expanded_size"] <= android_partition_size,
        {"expanded_size": layout["expanded_size"], "partition": android_partition_size},
    )
    check(
        "lk_recovery_and_scatter_exact_official",
        all(
            sha256(builder.OUT / name) == sha256(builder.OFFICIAL / name)
            for name in ("MT6582_Android_scatter.txt", "lk.bin", "recovery.img")
        ),
        {
            name: sha256(builder.OUT / name)
            for name in ("MT6582_Android_scatter.txt", "lk.bin", "recovery.img")
        },
    )
    e2fsck = (builder.SYSTEM_BUILD / "e2fsck.txt").read_text(encoding="utf-8")
    check(
        "ext4_check_clean",
        "Pass 5: Checking group summary information" in e2fsck
        and "UNEXPECTED INCONSISTENCY" not in e2fsck
        and "WARNING" not in e2fsck,
        e2fsck.splitlines()[-1],
    )
    inode_stat = (builder.SYSTEM_BUILD / "Rockbox.debugfs.stat.txt").read_text(encoding="utf-8")
    check(
        "fixed_ext4_build_timestamp",
        inode_stat.count("0x6a58b9b0") == 4,
        "ctime/atime/mtime/crtime use the fixed 2026-07-16 11:00:00 UTC epoch",
    )

    manifest = json.loads((builder.OUT / builder.REPORT_JSON).read_text(encoding="utf-8"))
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(builder.OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the package manifest",
    )
    check(
        "manifest_encodes_correction_and_safety",
        manifest["composition"]["changed_files_vs_official"] == ["boot.img", "system.img"]
        and "remains resident" in manifest["correction"]
        and "Download Only" in manifest["flash_safety"]
        and "Never" in manifest["flash_safety"]
        and "official stock" in manifest["physical_boundary"]
        and "do not test Rockbox" in manifest["physical_boundary"],
        {
            "correction": manifest["correction"],
            "flash_safety": manifest["flash_safety"],
            "physical_boundary": manifest["physical_boundary"],
        },
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v50-full-stock-v42-boot-resident-home",
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": sha256(builder.ZIP),
        "apk_sha256": sha256(builder.V50_APK),
        "boot_sha256": sha256(builder.OUT / "boot.img"),
        "system_sha256": sha256(builder.OUT / "system.img"),
        "changed_files_vs_official": changed_vs_official,
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V50 Structural Validation",
        "",
        f"Overall: `{'PASS' if passed else 'FAIL'}`",
        "",
        f"Checks: `{len(checks)}`",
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
                "system_sha256": report["system_sha256"],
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
