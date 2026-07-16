#!/usr/bin/env python3
"""Structurally validate the V43 stock-power-isolation package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V42 = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb"
OUT = ROOT / "12_build_outputs" / "y2-v43-stock-power-isolation"
ZIP = ROOT / "12_build_outputs" / "y2-v43-stock-power-isolation.zip"
APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v43"
    / "rockbox-y2-v43-stock-power-isolation.apk"
)
V42_APK = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v42-boot-scoped-usb"
    / "Rockbox.v42.apk"
)
SYSTEM_BUILD = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v43-stock-power-isolation"
)
ANDROID = ROOT / "11_rockbox_android" / "rockbox-y1" / "android"
SOURCE = ANDROID / "src" / "org" / "rockbox"
LOG_DIR = ROOT / "Progress logs" / "v43-offline-validation"
JSON_OUT = LOG_DIR / "v43-structural-validation.json"
MD_OUT = LOG_DIR / "v43-structural-validation.md"
AAPT = ROOT / "00_tools" / "android-sdk" / "build-tools" / "19.1.0" / "aapt.exe"
PARTITION_SIZE = 16 * 1024 * 1024


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v42_validator = load_module(
    "v42_validator", ROOT / "00_tools" / "validate_y2_v42_boot_scoped_usb.py"
)
builder = load_module(
    "v43_builder", ROOT / "00_tools" / "build_y2_v43_stock_power_isolation.py"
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
        "y2-v43-stock-power-isolation.json",
        "y2-v43-stock-power-isolation.md",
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
        name for name in builder.FILES if sha256(OUT / name) != sha256(V42 / name)
    ]
    check("only_system_changed_from_v42", changed == ["system.img"], changed)
    unchanged = set(builder.FILES) - {"system.img"}
    check(
        "all_other_firmware_exact_v42",
        all(sha256(OUT / name) == sha256(V42 / name) for name in unchanged),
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
        "v40_route_guards_unchanged",
        sha256(OUT / "boot.img") == sha256(V42 / "boot.img")
        and sha256(OUT / "recovery.img") == sha256(V42 / "recovery.img"),
        "normal and alternate boot images are byte-identical to V42",
    )

    check(
        "system_matches_verified_v43_build",
        sha256(OUT / "system.img") == sha256(SYSTEM_BUILD / "system.img"),
        sha256(OUT / "system.img"),
    )
    chunk_counts, block_size, total_chunks = (
        v42_validator.v41_validator.v40_validator.v39_validator.sparse_chunk_types(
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
    current_native = native_hashes(APK)
    previous_native = native_hashes(V42_APK)
    check(
        "native_libraries_exact_v42",
        current_native == previous_native and len(current_native) == 42,
        {"library_count": len(current_native)},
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
        b"y2_rockbox_v43_stock_power_isolation_marker.txt",
        b"RockboxActivity:clear wake window flags reason=",
        b"RockboxActivity:finish route denied reason=",
        b"FirmwareHome:stock isolation",
        b"RockboxService:onStartCommand return=START_NOT_STICKY",
        b"BootState:beginFirmwareRouteSession",
        b"ignore mounted event without USB return",
    )
    check(
        "apk_v43_power_isolation_markers",
        all(marker in dex for marker in required_dex_markers),
        [marker.decode("ascii") for marker in required_dex_markers],
    )
    check(
        "apk_v42_marker_replaced",
        b"y2_rockbox_v42_boot_scoped_usb_marker.txt" not in dex,
        "V43 uses a distinct evidence marker",
    )

    activity_source = source_text("RockboxActivity.java")
    service_source = source_text("RockboxService.java")
    home_source = source_text("Y2FirmwareHomeActivity.java")
    state_source = source_text("Y2BootState.java")
    storage_source = source_text("Y2StorageReceiver.java")
    route_source = source_text("Y2FirmwareRouteReceiver.java")
    marker_source = source_text("Y2Marker.java")
    all_java = "\n".join(
        path.read_text(encoding="utf-8", errors="replace")
        for path in sorted(ANDROID.rglob("*.java"))
    )

    check(
        "no_window_wake_flag_acquisition",
        "addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED" not in all_java
        and "addFlags(WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON" not in all_java
        and "setFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON" not in all_java,
        "no Java activity acquires SHOW_WHEN_LOCKED, TURN_SCREEN_ON, or KEEP_SCREEN_ON",
    )
    check(
        "no_java_wake_lock_or_global_timeout",
        "newWakeLock" not in all_java
        and "PowerManager.WakeLock" not in all_java
        and "SCREEN_OFF_TIMEOUT" not in all_java
        and "STAY_ON_WHILE_PLUGGED_IN" not in all_java,
        "audit found no Java wake lock or global display-timeout mutation",
    )
    check(
        "rockbox_activity_clears_wake_flags",
        "clearWakeWindowFlags(\"onCreate\")" in activity_source
        and "clearWakeWindowFlags(\"onResume\")" in activity_source
        and "clearWakeWindowFlags(\"onPause\")" in activity_source
        and "clearWakeWindowFlags(\"onStop\")" in activity_source
        and "clearWakeWindowFlags(\"onDestroy\")" in activity_source
        and "FLAG_SHOW_WHEN_LOCKED" in activity_source
        and "FLAG_TURN_SCREEN_ON" in activity_source
        and "FLAG_KEEP_SCREEN_ON" in activity_source
        and "getWindow().clearFlags" in activity_source,
        "Rockbox clears all relevant window wake flags across its lifecycle",
    )
    check(
        "rockbox_activity_reentry_route_guard",
        'ensureRockboxRoute("storage-gate")' in activity_source
        and 'ensureRockboxRoute("start-service")' in activity_source
        and 'ensureRockboxRoute("onNewIntent")' in activity_source
        and 'ensureRockboxRoute("onResume")' in activity_source
        and "Y2BootState.canLaunchRockbox" in activity_source
        and "finish();" in activity_source,
        "storage waits, service start, new intent, and resume all revalidate firmware authority",
    )
    check(
        "rockbox_service_non_sticky",
        "return START_NOT_STICKY;" in service_source
        and "return START_STICKY;" not in service_source,
        "Android cannot recreate RockboxService after process loss without a new explicit start",
    )
    stock_block = home_source.index("Y2BootState.blockRockboxLaunch")
    stop_delayed = home_source.index("Y2BootLaunchService.class")
    start_stock = home_source.index("startActivity(stock)")
    stop_rockbox = home_source.index("RockboxService.class")
    check(
        "stock_route_cleanup_order",
        stock_block < stop_delayed < start_stock < stop_rockbox
        and "firmware-home-stock" in home_source,
        "block launch, cancel delayed work, start stock, then stop any existing Rockbox runtime",
    )
    check(
        "firmware_home_never_forces_wake",
        "getWindow().addFlags(WindowManager.LayoutParams" not in home_source
        and 'clearWakeWindowFlags("onCreate")' in home_source
        and 'clearWakeWindowFlags("onResume")' in home_source
        and 'clearWakeWindowFlags("onPause")' in home_source,
        "the high-priority HOME shield only clears display wake flags",
    )
    check(
        "v43_marker_contract",
        'BUILD_VERSION = "43"' in marker_source
        and "y2_rockbox_v43_stock_power_isolation_marker.txt" in marker_source
        and "y2_rockbox_v43_stock_power_isolation_snapshot.txt" in marker_source,
        "V43 evidence files are uniquely named",
    )

    reset_anchor = state_source.index("public static void beginFirmwareRouteSession")
    reset_body = state_source[reset_anchor : reset_anchor + 3000]
    check(
        "v42_boot_scoped_usb_state_preserved",
        "KEY_FIRMWARE_SESSION_BOOT_ID" in reset_body
        and "KEY_FIRMWARE_SESSION_BOOT_WALL_MS" in reset_body
        and ".putBoolean(KEY_USB_RETURN_PENDING, false)" in reset_body
        and ".putBoolean(KEY_STORAGE_RETURN_CANDIDATE, false)" in reset_body
        and ".putBoolean(KEY_ROCKBOX_USB_SESSION_READY, false)" in reset_body
        and "beginFirmwareRouteSession" in home_source
        and "beginFirmwareRouteSession" in route_source,
        "V42 boot/session scoping remains intact",
    )
    route_guard = storage_source.index(
        "if (!Y2BootState.BOOT_ROCKBOX.equals(route))"
    )
    first_marker_write = storage_source.index("Y2Marker.write(context")
    mounted_branch = storage_source.index("Intent.ACTION_MEDIA_MOUNTED.equals(action)")
    check(
        "stock_and_settings_storage_isolation_preserved",
        route_guard < first_marker_write < mounted_branch,
        "non-Rockbox routes return before marker-file access, state mutation, or service launch",
    )
    check(
        "rockbox_usb_session_eligibility_preserved",
        "markRockboxUsbSessionReady" in service_source
        and "native-main-begin" in service_source
        and "isRockboxUsbSessionReady" in state_source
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
        and '|| "android.intent.action.UMS_DISCONNECTED".equals(action)'
        not in storage_source,
        "UMS_DISCONNECTED alone neither launches nor cancels a mounted return candidate",
    )
    check(
        "v41_theme_and_database_fixes_preserved",
        "boolean shouldWrite = generated && !current;" in service_source
        and 'strm.write("tagcache_autoupdate: off\\n");' in service_source
        and "if (size > 12L)" in service_source
        and "reason=recoverable-payload" in service_source,
        "user config ownership and conservative tagcache-temp handling remain intact",
    )
    check(
        "v41_relaunch_guard_preserved",
        "MAX_RAPID_FAILURES = 2" in state_source
        and "RAPID_FAILURE_WINDOW_MS = 30000L" in state_source
        and "hold black shield reason=rapid-relaunch-blocked" in home_source,
        "the bounded same-boot rapid-process-loss guard remains present",
    )

    manifest = json.loads(
        (OUT / "y2-v43-stock-power-isolation.json").read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V43 manifest",
    )
    check(
        "manifest_records_v42_physical_failure",
        manifest["base"] == "y2-v42-boot-scoped-usb"
        and "full no-key stock boot still failed"
        in manifest["physical_trigger"]["v42_stock_power_failure"],
        manifest["physical_trigger"],
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v43-stock-power-isolation",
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
        "# Y2 V43 Structural Validation",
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
