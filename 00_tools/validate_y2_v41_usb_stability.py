#!/usr/bin/env python3
"""Structurally validate the V41 USB/theme/database stability package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V40 = ROOT / "12_build_outputs" / "y2-v40-route-isolation"
OUT = ROOT / "12_build_outputs" / "y2-v41-usb-stability"
ZIP = ROOT / "12_build_outputs" / "y2-v41-usb-stability.zip"
APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v41"
    / "rockbox-y2-v41-usb-stability.apk"
)
V40_APK = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v40-route-isolation"
    / "Rockbox.v40.apk"
)
SYSTEM_BUILD = (
    ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v41-usb-stability"
)
SOURCE = ROOT / "11_rockbox_android" / "rockbox-y1" / "android" / "src" / "org" / "rockbox"
LOG_DIR = ROOT / "Progress logs" / "v41-offline-validation"
JSON_OUT = LOG_DIR / "v41-structural-validation.json"
MD_OUT = LOG_DIR / "v41-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"
PARTITION_SIZE = 16 * 1024 * 1024


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v40_validator = load_module(
    "v40_validator", ROOT / "00_tools" / "validate_y2_v40_route_isolation.py"
)
builder = load_module(
    "v41_builder", ROOT / "00_tools" / "build_y2_v41_usb_stability.py"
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


def source_text(name: str) -> str:
    return (SOURCE / name).read_text(encoding="utf-8")


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_members = set(builder.FILES) | {
        "y2-v41-usb-stability.json",
        "y2-v41-usb-stability.md",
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
        name for name in builder.FILES if sha256(OUT / name) != sha256(V40 / name)
    ]
    check("only_system_changed_from_v40", changed == ["system.img"], changed)
    unchanged = set(builder.FILES) - {"system.img"}
    check(
        "all_other_firmware_exact_v40",
        all(sha256(OUT / name) == sha256(V40 / name) for name in unchanged),
        sorted(unchanged),
    )
    check(
        "boot_recovery_fit_partitions",
        (OUT / "boot.img").stat().st_size <= PARTITION_SIZE
        and (OUT / "recovery.img").stat().st_size <= PARTITION_SIZE,
        {
            "boot": (OUT / "boot.img").stat().st_size,
            "recovery": (OUT / "recovery.img").stat().st_size,
            "partition": PARTITION_SIZE,
        },
    )

    check(
        "system_matches_verified_v41_build",
        sha256(OUT / "system.img") == sha256(SYSTEM_BUILD / "system.img"),
        sha256(OUT / "system.img"),
    )
    chunk_counts, block_size, total_chunks = v40_validator.v39_validator.sparse_chunk_types(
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
        "native_libraries_exact_v40",
        native_hashes(APK) == native_hashes(V40_APK) and len(native_hashes(APK)) == 42,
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
        "apk_route_shield_preserved",
        "Y2FirmwareHomeActivity" in aapt_output
        and len(home_category_lines) == 1
        and "android:priority(0x0101001c)=(type 0x10)0x3e8" in aapt_output,
        {"home_category_count": len(home_category_lines), "priority_1000": True},
    )

    with zipfile.ZipFile(APK) as archive:
        dex = archive.read("classes.dex")
    required_dex_markers = (
        b"y2_rockbox_v41_usb_stability_marker.txt",
        b"RelaunchGuard:block reason=rapid-process-loss",
        b"DatabaseGuard: action=delete-empty-temp",
        b"org.rockbox.y2.CANCEL_USB_RETURN",
        b"scheduled stable USB return",
        b"activity-storage-gate",
        b"native-main-alive-20s",
    )
    check(
        "apk_v41_stability_markers",
        all(marker in dex for marker in required_dex_markers),
        [marker.decode("ascii") for marker in required_dex_markers],
    )
    check(
        "apk_v40_marker_replaced",
        b"y2_rockbox_v40_route_isolation_marker.txt" not in dex,
        "V41 uses a distinct evidence marker",
    )

    service_source = source_text("RockboxService.java")
    storage_source = source_text("Y2StorageReceiver.java")
    launch_source = source_text("Y2BootLaunchService.java")
    state_source = source_text("Y2BootState.java")
    activity_source = source_text("RockboxActivity.java")
    home_source = source_text("Y2FirmwareHomeActivity.java")
    check(
        "user_config_ownership_contract",
        "boolean shouldWrite = generated && !current;" in service_source
        and "boolean shouldWrite = !current;" not in service_source,
        "only outdated Y2-generated config/shortcut files are rewritten",
    )
    check(
        "default_tagcache_autoupdate_disabled",
        'strm.write("tagcache_autoupdate: off\\n");' in service_source
        and 'strm.write("tagcache_autoupdate: on\\n");' not in service_source,
        "new or upgraded Y2 defaults do not start a background scan",
    )
    check(
        "empty_database_temp_only_contract",
        "if (size > 12L)" in service_source
        and "reason=recoverable-payload" in service_source
        and "action=delete-empty-temp" in service_source,
        "payload-bearing tagcache temp files are preserved; header-only files are removed",
    )
    check(
        "stable_storage_return_contract",
        "REASSERT_SETTLE_DELAY_MS = 5000L" in launch_source
        and "ACTION_CANCEL_USB_RETURN" in launch_source
        and "isLatestStorageEventReturnCandidate" in launch_source
        and "storageEventAgeMs" in activity_source
        and "UMS_DISCONNECTED" in storage_source,
        "hold broadcasts cancel return; mounted/scanner events use a five-second quiet gate",
    )
    check(
        "rapid_relaunch_circuit_breaker_contract",
        "MAX_RAPID_FAILURES = 2" in state_source
        and "RAPID_FAILURE_WINDOW_MS = 30000L" in state_source
        and "KEY_ROCKBOX_RELAUNCH_BLOCKED" in state_source
        and "hold black shield reason=rapid-relaunch-blocked" in home_source,
        "two rapid unhealthy process replacements hold the same-boot black shield",
    )

    manifest = json.loads(
        (OUT / "y2-v41-usb-stability.json").read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V41 manifest",
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v41-usb-stability",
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
        "# Y2 V41 Structural Validation",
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
        raise SystemExit("V41 structural validation failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
