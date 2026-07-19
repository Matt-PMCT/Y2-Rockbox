#!/usr/bin/env python3
"""Build V66 with bounded Rockbox-route stock database/UI quiescence."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v65 = load_module(
    "v65_builder_base",
    ROOT / "00_tools" / "build_y2_v65_android_unplug_reassert.py",
)
boot_tools = v65.boot_tools
FILES = v65.FILES
OFFICIAL = v65.OFFICIAL
ROUTE_GUARD = "sbin/y2v40routeguard.sh"

V65_ZIP = ROOT / "12_build_outputs" / "y2-v65-android-unplug-reassert.zip"
V65_ZIP_SHA256 = "BE5AE3678FDE195ED6BD7396DF68F85F6A586AC1A7928DAB266BE7FC8E54D42C"
V65_RECOVERY_SHA256 = "23DC0A8CC8F1293485CFE2DA043CA6B7B4B5934CEAEFE24983AA7E0E55A828C3"

OUT = ROOT / "12_build_outputs" / "y2-v66-route-quiescence"
ZIP = ROOT / "12_build_outputs" / "y2-v66-route-quiescence.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v66-route-quiescence.zip.sha256.txt"
REPORT_JSON = "y2-v66-route-quiescence.json"
REPORT_MD = "y2-v66-route-quiescence.md"
BUILD_TIMESTAMP_UTC = "2026-07-19T00:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 19, 10, 0, 0)
CPIO_MTIME = 1784419200
PARTITION_SIZE = 16 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def replace_once(text: str, before: str, after: str, label: str) -> str:
    if text.count(before) != 1:
        raise RuntimeError(f"V65 {label} anchor drifted")
    return text.replace(before, after, 1)


def replace_identity(text: str) -> str:
    text = text.replace(
        "y2-v65-android-unplug-reassert", "y2-v66-route-quiescence"
    )
    text = text.replace("Y2_V65_DEBUG", "Y2_V66_DEBUG")
    text = text.replace("Y2 V65", "Y2 V66")
    text = text.replace('y2_v65_"$ROUTE', 'y2_v66_"$ROUTE')
    return text.replace("y2_v65_", "y2_v66_")


def patch_route_guard(text: str) -> str:
    constants_anchor = """STOCK_COMPONENT="com.innioasis.y2/com.innioasis.y1.activity.SplashActivity"
USB_STATE_FILE="/sys/class/android_usb/android0/state"
"""
    constants_replacement = """STOCK_COMPONENT="com.innioasis.y2/com.innioasis.y1.activity.SplashActivity"
STOCK_DATABASE_CLASS="com.innioasis.y1.service.DatabaseRefreshService"
STOCK_DATABASE_COMPONENT="com.innioasis.y2/com.innioasis.y1.service.DatabaseRefreshService"
STOCK_DATABASE_CANCEL_ACTION="com.innioasis.y1.CANCEL_SCAN"
QUIESCENCE_BOOT_FAST_SECONDS=16
QUIESCENCE_REARM_FAST_SECONDS=8
USB_STATE_FILE="/sys/class/android_usb/android0/state"
"""
    text = replace_once(
        text,
        constants_anchor,
        constants_replacement,
        "quiescence constants",
    )

    snapshot_anchor = """snapshot_has_usb_storage_activity() {
    echo "$1" | grep -F "$USB_ACTIVITY_PACKAGE" | grep -F "$USB_ACTIVITY_CLASS" >/dev/null 2>&1
}

usb_cable_active() {
"""
    snapshot_replacement = """snapshot_has_usb_storage_activity() {
    echo "$1" | grep -F "$USB_ACTIVITY_PACKAGE" | grep -F "$USB_ACTIVITY_CLASS" >/dev/null 2>&1
}

snapshot_has_stock_overlay() {
    echo "$1" | grep -E "mCurrentFocus|mFocusedApp" |
        grep -F "$STOCK_PACKAGE" >/dev/null 2>&1
}

stock_database_service_active() {
    dumpsys activity services "$STOCK_PACKAGE" 2>/dev/null |
        grep -F "$STOCK_DATABASE_CLASS" >/dev/null 2>&1
}

quiesce_stock_database() {
    QUIESCENCE_REASON="$1"
    if [ "$ROUTE" != "rockbox" ] ||
        [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]; then
        return
    fi
    if ! stock_database_service_active; then
        return
    fi

    CANCEL_TEMP="$DATA_ROOT/.guard-database-cancel-$ROUTE.txt"
    STOP_TEMP="$DATA_ROOT/.guard-database-stop-$ROUTE.txt"
    am startservice -a "$STOCK_DATABASE_CANCEL_ACTION" \
        -n "$STOCK_DATABASE_COMPONENT" > "$CANCEL_TEMP" 2>&1
    CANCEL_RESULT=$?
    am stopservice -n "$STOCK_DATABASE_COMPONENT" > "$STOP_TEMP" 2>&1
    STOP_RESULT=$?
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) quiescence=stock-database reason=$QUIESCENCE_REASON cancel_result=$CANCEL_RESULT stop_result=$STOP_RESULT component=$STOCK_DATABASE_COMPONENT action=cancel-job-and-stop-service-only"
        echo "--- cancel output ---"
        cat "$CANCEL_TEMP"
        echo "--- stop output ---"
        cat "$STOP_TEMP"
        echo "--- exact stock processes preserved ---"
        stock_process_snapshot
    } >> "$LOG"
    rm -f "$CANCEL_TEMP" "$STOP_TEMP"
    chmod 0644 "$LOG"
}

usb_cable_active() {
"""
    text = replace_once(
        text,
        snapshot_anchor,
        snapshot_replacement,
        "stock overlay and database helpers",
    )

    arm_anchor = """arm_post_usb_fast_window() {
    ARM_TRIGGER="$1"
"""
    arm_replacement = """arm_quiescence_fast_window() {
    QUIESCENCE_TRIGGER="$1"
    QUIESCENCE_SECONDS="$2"
    read QUIESCENCE_NOW QUIESCENCE_IDLE < /proc/uptime
    QUIESCENCE_NOW=${QUIESCENCE_NOW%%.*}
    case "$QUIESCENCE_NOW" in
        ''|*[!0-9]*)
            QUIESCENCE_FAST_UNTIL=0
            ;;
        *)
            QUIESCENCE_CANDIDATE=$((QUIESCENCE_NOW + QUIESCENCE_SECONDS))
            if [ "$QUIESCENCE_CANDIDATE" -gt "$QUIESCENCE_FAST_UNTIL" ]; then
                QUIESCENCE_FAST_UNTIL=$QUIESCENCE_CANDIDATE
            fi
            ;;
    esac
    log_event "quiescence=fast-window action=armed trigger=$QUIESCENCE_TRIGGER seconds=$QUIESCENCE_SECONDS until=$QUIESCENCE_FAST_UNTIL cycle=$GUARD_CYCLE"
}

arm_post_usb_fast_window() {
    ARM_TRIGGER="$1"
"""
    text = replace_once(
        text,
        arm_anchor,
        arm_replacement,
        "quiescence fast-window helper",
    )

    loop_init_anchor = """GUARD_CYCLE=0
USB_ACTIVITY_OBSERVED=0
USB_SESSION_LATCHED=0
POST_USB_FAST_UNTIL=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
"""
    loop_init_replacement = """GUARD_CYCLE=0
USB_ACTIVITY_OBSERVED=0
USB_SESSION_LATCHED=0
POST_USB_FAST_UNTIL=0
QUIESCENCE_FAST_UNTIL=0
if [ "$ROUTE" = "rockbox" ]; then
    arm_quiescence_fast_window "post-boot-completion" "$QUIESCENCE_BOOT_FAST_SECONDS"
fi
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
    if [ "$ROUTE" = "rockbox" ] && [ "$CURRENT_BOOT_COMPLETED" = "1" ] &&
        snapshot_has_stock_overlay "$CURRENT_STATE"; then
        {
            echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) quiescence=stock-overlay-observed cycle=$GUARD_CYCLE action=cancel-database-and-reassert-target"
            echo "$CURRENT_STATE"
        } >> "$LOG"
        arm_quiescence_fast_window "stock-overlay-observed" "$QUIESCENCE_REARM_FAST_SECONDS"
        quiesce_stock_database "stock-overlay-observed"
        if power_is_awake_screen_on; then
            request_target "route-quiescence-stock-overlay"
        fi
    elif [ "$ROUTE" = "rockbox" ] && [ "$CURRENT_BOOT_COMPLETED" = "1" ] &&
        [ "$QUIESCENCE_FAST_UNTIL" -gt 0 ]; then
        quiesce_stock_database "bounded-fast-window"
    fi
"""
    text = replace_once(
        text,
        loop_init_anchor,
        loop_init_replacement,
        "guard-loop quiescence entry",
    )

    tail_anchor = """    GUARD_CYCLE=$((GUARD_CYCLE + 1))
    if [ "$POST_USB_FAST_UNTIL" -gt 0 ]; then
"""
    tail_replacement = """    GUARD_CYCLE=$((GUARD_CYCLE + 1))
    if [ "$QUIESCENCE_FAST_UNTIL" -gt 0 ]; then
        read QUIESCENCE_NOW QUIESCENCE_IDLE < /proc/uptime
        QUIESCENCE_NOW=${QUIESCENCE_NOW%%.*}
        case "$QUIESCENCE_NOW" in
            ''|*[!0-9]*)
                log_event "quiescence=fast-window action=clock-invalid-return-idle-cadence cycle=$GUARD_CYCLE"
                QUIESCENCE_FAST_UNTIL=0
                ;;
            *)
                if [ "$QUIESCENCE_NOW" -ge "$QUIESCENCE_FAST_UNTIL" ]; then
                    log_event "quiescence=fast-window action=complete cycle=$GUARD_CYCLE"
                    QUIESCENCE_FAST_UNTIL=0
                else
                    continue
                fi
                ;;
        esac
    fi
    if [ "$POST_USB_FAST_UNTIL" -gt 0 ]; then
"""
    text = replace_once(
        text,
        tail_anchor,
        tail_replacement,
        "combined fast cadence",
    )
    return text


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    return data if data.endswith(b"\n") else data + b"\n"


def script_payloads() -> dict[str, bytes]:
    payloads: dict[str, bytes] = {}
    for name, data in v65.script_payloads().items():
        text = replace_identity(data.decode("ascii"))
        if name == ROUTE_GUARD:
            text = patch_route_guard(text)
        payloads[name] = script_bytes(text)
    return payloads


def verify_sources() -> None:
    if not V65_ZIP.is_file():
        raise FileNotFoundError(V65_ZIP)
    if sha256(V65_ZIP) != V65_ZIP_SHA256:
        raise RuntimeError("V65 base ZIP drifted")
    with zipfile.ZipFile(V65_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V65 base ZIP failed CRC verification")
        if any(name not in archive.namelist() for name in FILES):
            raise RuntimeError("V65 base ZIP is incomplete")
        if sha256_bytes(archive.read("recovery.img")) != V65_RECOVERY_SHA256:
            raise RuntimeError("V65 recovery image drifted")
    script_payloads()


def compose_from_v65() -> None:
    verify_sources()
    expected_parent = (ROOT / "12_build_outputs").resolve()
    if OUT.resolve().parent != expected_parent:
        raise RuntimeError(f"Refusing unsafe output path: {OUT}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V65_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def recovery_parser():
    return v65.v64.recovery_parser()


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    parser = recovery_parser()
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V65 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    base_payloads = v65.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map or entry_map[name]["data"] != base_payloads[name]:
            raise RuntimeError(f"Embedded V65 script drifted: {name}")
        entry_map[name]["data"] = after_script
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME
        changes[name] = {
            "before_sha256": sha256_bytes(base_payloads[name]),
            "after_sha256": sha256_bytes(after_script),
            "size": len(after_script),
        }

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V66 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if any(final_entries[name]["data"] != data for name, data in payloads.items()):
        raise RuntimeError("V66 embedded scripts failed post-repack verification")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V66 recovery kernel or MediaTek label changed")

    return {
        "image": "recovery.img",
        "changed_cpio_entries": sorted(payloads),
        "mtk_label": label,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
        "partition_limit": PARTITION_SIZE,
        "scripts": changes,
    }


def write_reports(recovery_patch: dict[str, object]) -> dict[str, object]:
    with zipfile.ZipFile(V65_ZIP) as archive:
        base_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v65_sha256": base_hashes[name],
            "matches_v65": output_hash == base_hashes[name],
        }

    manifest = {
        "build": "y2-v66-route-quiescence",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V65_ZIP.relative_to(ROOT)),
            "sha256": V65_ZIP_SHA256,
            "physical_result": (
                "V65 passed stock boot, direct Rockbox boot, playback, both volume "
                "directions, sleep/wake, power menu, USB export/return, normal "
                "physical unplug, and unplug-before-enable without visible stock "
                "root UI. Stock media/storage dialogs remained, and a brief upper "
                "menu artifact appeared after the second USB return."
            ),
        },
        "evidence": {
            "capture": (
                "Progress logs/v65-physical-full-pass-stock-popups-menu-artifacts/"
                "sd-capture-20260719"
            ),
            "files": 49,
            "bytes": 46522765,
            "byte_matches": 49,
            "sha256_matches": 49,
        },
        "root_cause": (
            "After real boot completion and again during storage remount, the "
            "platform-signed stock SDReceiver starts its DatabaseRefreshService. "
            "That service creates the visible scan dialog and takes window focus "
            "from Rockbox or the SystemUI USB activity. The stock process must "
            "remain alive because earlier whole-package/process suppression broke "
            "boot completion, sleep/wake, USB return, or later stock boots."
        ),
        "purpose": (
            "Cancel and stop only the stock DatabaseRefreshService while the "
            "firmware route is Rockbox and real Android boot completion is true, "
            "then reassert the existing Rockbox task if a stock overlay takes focus."
        ),
        "behavior_delta": (
            "The root route guard uses a bounded sixteen-second post-boot fast "
            "window and bounded eight-second re-arms after a stock overlay. It "
            "checks whether the exact stock database service is active before "
            "sending its own CANCEL_SCAN action and stopping that service. The "
            "stock process, HOME task, StateBarService, PlayerService, FM service, "
            "Android media provider, SystemUI, USB, power, Bluetooth, and audio "
            "services remain untouched."
        ),
        "safety_boundary": (
            "No package force-stop, process signal, component disable, clear-data, "
            "preferred-HOME mutation, stock APK modification, platform media "
            "service stop, forged boot completion, or action before real "
            "sys.boot_completed=1."
        ),
        "firmware_delta": (
            "Exact V65 except recovery.img. Inside recovery, only the route, guard, "
            "and early diagnostic script identities change; only the guard gains "
            "quiescence behavior. LK, boot, system, userdata, Rockbox APK/native "
            "payload, recovery kernel/init/environment, and USB launcher are exact V65."
        ),
        "quiescence": {
            "route": "rockbox-only",
            "boot_gate": "sys.boot_completed=1",
            "component": (
                "com.innioasis.y2/"
                "com.innioasis.y1.service.DatabaseRefreshService"
            ),
            "cancel_action": "com.innioasis.y1.CANCEL_SCAN",
            "boot_fast_seconds": 16,
            "rearm_fast_seconds": 8,
            "process_preserved": "com.innioasis.y2",
        },
        "debug_namespace": {
            "internal": "/data/local/tmp/Y2_V66_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V66_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V66_DEBUG/<session>/",
            ],
            "root_latest": "y2_v66_<route>_latest.txt",
            "early_capture_seconds": 1200,
        },
        "next_physical_gate": [
            "Flash official stock and pass the complete stock baseline first.",
            "Flash complete V66 ZIP with Download Only; never use Format All.",
            "Pass no-key stock boot, then cold Volume Down Rockbox boot.",
            "Require Rockbox root without stock scan or storage-change dialogs.",
            "Confirm playback, both volume directions, short sleep/wake, and power menu.",
            "Run complete USB enable, eject, disable, ten-second wait, and unplug.",
            "Require direct responsive Rockbox with no stock root UI or scan dialog.",
            "Repeat by unplugging from the USB screen before enabling storage.",
            "Repeat one more short sleep/wake after USB to protect the power gate.",
            "Power off and preserve Y2_V66_DEBUG plus current V66 root marker files.",
        ],
        "known_non_gates": [
            "A transient stock Toast may require a later, separately bounded treatment if service cancellation does not remove it.",
            "The brief upper-menu/top-row artifact is display/framebuffer residue and remains assigned to display polish.",
            "Centre-button wake latency remains the V67 gate.",
        ],
        "recovery_image": recovery_patch,
        "files": files,
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V66 Route Quiescence",
                "",
                "V66 retains V65 and adds bounded, Rockbox-route-only cancellation",
                "of the exact Innioasis database scan service after real Android boot",
                "completion. The stock process and Android platform services remain alive.",
                "",
                "Use only the complete ZIP with Download Only. Never use Format All.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted((*FILES, REPORT_JSON, REPORT_MD)):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (OUT / name).read_bytes())


def main() -> None:
    compose_from_v65()
    recovery_patch = patch_recovery()
    manifest = write_reports(recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash} *{ZIP.name}\n", encoding="ascii")
    print(
        json.dumps(
            {
                "zip": str(ZIP.relative_to(ROOT)),
                "size": ZIP.stat().st_size,
                "sha256": zip_hash,
                "changed_firmware_members": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_v65"]
                ],
                "recovery": recovery_patch,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
