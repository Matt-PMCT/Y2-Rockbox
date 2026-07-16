#!/usr/bin/env python3
"""Structurally validate the V42 boot-scoped USB return package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V41 = ROOT / "12_build_outputs" / "y2-v41-usb-stability"
OUT = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb"
ZIP = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb.zip"
APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v42"
    / "rockbox-y2-v42-boot-scoped-usb.apk"
)
V41_APK = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v41-usb-stability"
    / "Rockbox.v41.apk"
)
SYSTEM_BUILD = (
    ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v42-boot-scoped-usb"
)
SOURCE = ROOT / "11_rockbox_android" / "rockbox-y1" / "android" / "src" / "org" / "rockbox"
LOG_DIR = ROOT / "Progress logs" / "v42-offline-validation"
JSON_OUT = LOG_DIR / "v42-structural-validation.json"
MD_OUT = LOG_DIR / "v42-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"
PARTITION_SIZE = 16 * 1024 * 1024


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v41_validator = load_module(
    "v41_validator", ROOT / "00_tools" / "validate_y2_v41_usb_stability.py"
)
builder = load_module(
    "v42_builder", ROOT / "00_tools" / "build_y2_v42_boot_scoped_usb.py"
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
        "y2-v42-boot-scoped-usb.json",
        "y2-v42-boot-scoped-usb.md",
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
        name for name in builder.FILES if sha256(OUT / name) != sha256(V41 / name)
    ]
    check("only_system_changed_from_v41", changed == ["system.img"], changed)
    unchanged = set(builder.FILES) - {"system.img"}
    check(
        "all_other_firmware_exact_v41",
        all(sha256(OUT / name) == sha256(V41 / name) for name in unchanged),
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
        "system_matches_verified_v42_build",
        sha256(OUT / "system.img") == sha256(SYSTEM_BUILD / "system.img"),
        sha256(OUT / "system.img"),
    )
    chunk_counts, block_size, total_chunks = (
        v41_validator.v40_validator.v39_validator.sparse_chunk_types(
            OUT / "system.img"
        )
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
        "native_libraries_exact_v41",
        native_hashes(APK) == native_hashes(V41_APK)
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
        "apk_route_shield_preserved",
        "Y2FirmwareHomeActivity" in aapt_output
        and len(home_category_lines) == 1
        and "android:priority(0x0101001c)=(type 0x10)0x3e8" in aapt_output,
        {"home_category_count": len(home_category_lines), "priority_1000": True},
    )

    with zipfile.ZipFile(APK) as archive:
        dex = archive.read("classes.dex")
    required_dex_markers = (
        b"y2_rockbox_v42_boot_scoped_usb_marker.txt",
        b"BootState:beginFirmwareRouteSession",
        b"action=clear-stale-usb-return",
        b"rockboxUsbSessionReady",
        b"ignore mounted event without USB return",
        b"neutral UMS_DISCONNECTED",
        b"native-main-begin",
    )
    check(
        "apk_v42_boot_scope_markers",
        all(marker in dex for marker in required_dex_markers),
        [marker.decode("ascii") for marker in required_dex_markers],
    )
    check(
        "apk_v41_marker_replaced",
        b"y2_rockbox_v41_usb_stability_marker.txt" not in dex,
        "V42 uses a distinct evidence marker",
    )

    state_source = source_text("Y2BootState.java")
    storage_source = source_text("Y2StorageReceiver.java")
    service_source = source_text("RockboxService.java")
    home_source = source_text("Y2FirmwareHomeActivity.java")
    route_source = source_text("Y2FirmwareRouteReceiver.java")

    reset_anchor = state_source.index("public static void beginFirmwareRouteSession")
    reset_body = state_source[reset_anchor : reset_anchor + 3000]
    check(
        "firmware_boot_clears_stale_usb_state",
        "KEY_FIRMWARE_SESSION_BOOT_ID" in reset_body
        and "KEY_FIRMWARE_SESSION_BOOT_WALL_MS" in reset_body
        and "BOOT_WALL_TOLERANCE_MS" in reset_body
        and ".putBoolean(KEY_USB_RETURN_PENDING, false)" in reset_body
        and ".putBoolean(KEY_EXPECTED_ROCKBOX_EXIT, false)" in reset_body
        and ".putBoolean(KEY_STORAGE_RETURN_CANDIDATE, false)" in reset_body
        and ".putBoolean(KEY_ROCKBOX_USB_SESSION_READY, false)" in reset_body
        and "beginFirmwareRouteSession" in home_source
        and "beginFirmwareRouteSession" in route_source,
        "kernel boot ID plus boot-time fallback bound state; each new route/boot clears V41 USB return before RockboxActivity",
    )
    route_guard = storage_source.index(
        "if (!Y2BootState.BOOT_ROCKBOX.equals(route))"
    )
    first_marker_write = storage_source.index("Y2Marker.write(context")
    mounted_branch = storage_source.index("Intent.ACTION_MEDIA_MOUNTED.equals(action)")
    check(
        "stock_and_settings_storage_isolation",
        route_guard < first_marker_write < mounted_branch,
        "non-Rockbox routes return before marker-file access, state mutation, or service launch",
    )
    check(
        "rockbox_session_eligibility_contract",
        "markRockboxUsbSessionReady" in service_source
        and "native-main-begin" in service_source
        and "isRockboxUsbSessionReady" in state_source
        and "return isRockboxUsbSessionReady(context)" in state_source
        and "if (mediaExport && !Y2BootState.isRockboxUsbSessionReady(context)" in storage_source,
        "only a current Rockbox session that reached native main may arm USB return",
    )
    mounted_pending_guard = storage_source.index(
        "if (!Y2BootState.isUsbReturnPending(context))"
    )
    mounted_state_write = storage_source.index(
        "Y2BootState.noteStorageEvent(context, action, true)"
    )
    check(
        "cold_mount_cannot_launch_rockbox",
        mounted_branch < mounted_pending_guard < mounted_state_write,
        "ordinary mounted/scanner broadcasts are ignored without a pending USB export",
    )
    ums_neutral = storage_source.index("neutral UMS_DISCONNECTED")
    hold_branch = storage_source.index("Intent.ACTION_MEDIA_UNMOUNTED.equals(action)")
    check(
        "ums_disconnected_is_neutral",
        ums_neutral < hold_branch
        and '|| "android.intent.action.UMS_DISCONNECTED".equals(action)' not in storage_source,
        "UMS_DISCONNECTED alone neither launches nor cancels a mounted return candidate",
    )
    check(
        "stock_home_does_not_force_screen_on",
        "if (!Y2BootState.BOOT_STOCK.equals(Y2FirmwareRouteProperty.read()))" in home_source
        and "WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON" in home_source,
        "the route shield requests TURN_SCREEN_ON only for non-stock routes",
    )
    check(
        "v41_theme_and_database_fixes_preserved",
        "boolean shouldWrite = generated && !current;" in service_source
        and 'strm.write("tagcache_autoupdate: off\\n");' in service_source
        and "if (size > 12L)" in service_source
        and "reason=recoverable-payload" in service_source,
        "V42 retains user-config ownership and conservative tagcache-temp handling",
    )
    check(
        "v41_relaunch_guard_preserved",
        "MAX_RAPID_FAILURES = 2" in state_source
        and "RAPID_FAILURE_WINDOW_MS = 30000L" in state_source
        and "hold black shield reason=rapid-relaunch-blocked" in home_source,
        "the bounded same-boot rapid-process-loss guard remains present",
    )

    manifest = json.loads(
        (OUT / "y2-v42-boot-scoped-usb.json").read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V42 manifest",
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v42-boot-scoped-usb",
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
        "# Y2 V42 Structural Validation",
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
        raise SystemExit(1)


if __name__ == "__main__":
    main()
