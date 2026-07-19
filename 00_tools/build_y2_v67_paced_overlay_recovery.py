#!/usr/bin/env python3
"""Build V67 with paced stock-overlay recovery and preserved Rockbox settings."""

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


v66 = load_module(
    "v66_builder_base",
    ROOT / "00_tools" / "build_y2_v66_route_quiescence.py",
)
boot_tools = v66.boot_tools
FILES = v66.FILES
OFFICIAL = v66.OFFICIAL
ROUTE_GUARD = "sbin/y2v40routeguard.sh"

V66_ZIP = ROOT / "12_build_outputs" / "y2-v66-route-quiescence.zip"
V66_ZIP_SHA256 = "7569277666541C141C24515917FD7AD9FBBA86E9BBE3C5C1AD72F9810B51A7A7"
V66_RECOVERY_SHA256 = "FA871E8A763D38B67E3F00063A59273BF1485624FD1AE795D332CE7924A10860"

OUT = ROOT / "12_build_outputs" / "y2-v67-paced-overlay-recovery"
ZIP = ROOT / "12_build_outputs" / "y2-v67-paced-overlay-recovery.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v67-paced-overlay-recovery.zip.sha256.txt"
REPORT_JSON = "y2-v67-paced-overlay-recovery.json"
REPORT_MD = "y2-v67-paced-overlay-recovery.md"
BUILD_TIMESTAMP_UTC = "2026-07-19T00:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 19, 12, 0, 0)
CPIO_MTIME = 1784426400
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
        raise RuntimeError(f"V66 {label} anchor drifted")
    return text.replace(before, after, 1)


def replace_identity(text: str) -> str:
    text = text.replace(
        "y2-v66-route-quiescence", "y2-v67-paced-overlay-recovery"
    )
    text = text.replace("Y2_V66_DEBUG", "Y2_V67_DEBUG")
    text = text.replace("Y2 V66", "Y2 V67")
    text = text.replace('y2_v66_"$ROUTE', 'y2_v67_"$ROUTE')
    return text.replace("y2_v66_", "y2_v67_")


def patch_route_guard(text: str) -> str:
    constants_anchor = """QUIESCENCE_BOOT_FAST_SECONDS=16
QUIESCENCE_REARM_FAST_SECONDS=8
USB_STATE_FILE="/sys/class/android_usb/android0/state"
"""
    constants_replacement = """QUIESCENCE_BOOT_FAST_SECONDS=16
QUIESCENCE_REARM_FAST_SECONDS=8
QUIESCENCE_CANCEL_COOLDOWN_SECONDS=2
STOCK_OVERLAY_BACK_COOLDOWN_SECONDS=2
USB_STATE_FILE="/sys/class/android_usb/android0/state"
"""
    text = replace_once(
        text,
        constants_anchor,
        constants_replacement,
        "paced quiescence constants",
    )

    quiescence_start = text.index("quiesce_stock_database() {")
    quiescence_end = text.index("\n\nusb_cable_active() {", quiescence_start)
    old_quiescence = text[quiescence_start:quiescence_end]
    new_quiescence = """quiesce_stock_database() {
    QUIESCENCE_REASON="$1"
    if [ "$ROUTE" != "rockbox" ] ||
        [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]; then
        return
    fi
    if ! stock_database_service_active; then
        return
    fi

    read CANCEL_NOW CANCEL_IDLE < /proc/uptime
    CANCEL_NOW=${CANCEL_NOW%%.*}
    case "$CANCEL_NOW" in
        ''|*[!0-9]*)
            return
            ;;
    esac
    if [ "$LAST_DATABASE_CANCEL_UPTIME" -ge 0 ] &&
        [ "$CANCEL_NOW" -lt $((LAST_DATABASE_CANCEL_UPTIME + QUIESCENCE_CANCEL_COOLDOWN_SECONDS)) ]; then
        return
    fi

    CANCEL_TEMP="$DATA_ROOT/.guard-database-cancel-$ROUTE.txt"
    am startservice -a "$STOCK_DATABASE_CANCEL_ACTION" \
        -n "$STOCK_DATABASE_COMPONENT" > "$CANCEL_TEMP" 2>&1
    CANCEL_RESULT=$?
    LAST_DATABASE_CANCEL_UPTIME=$CANCEL_NOW
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) quiescence=stock-database reason=$QUIESCENCE_REASON cancel_result=$CANCEL_RESULT component=$STOCK_DATABASE_COMPONENT action=cancel-job-only-preserve-service-cleanup"
        cat "$CANCEL_TEMP"
        echo "--- exact stock processes preserved ---"
        stock_process_snapshot
    } >> "$LOG"
    rm -f "$CANCEL_TEMP"
    chmod 0644 "$LOG"
}"""
    text = text.replace(old_quiescence, new_quiescence, 1)

    request_anchor = """request_stock_home_once() {
"""
    request_replacement = """dismiss_stock_overlay_once() {
    DISMISS_REASON="$1"
    if [ "$ROUTE" != "rockbox" ] ||
        [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]; then
        return
    fi

    read DISMISS_NOW DISMISS_IDLE < /proc/uptime
    DISMISS_NOW=${DISMISS_NOW%%.*}
    case "$DISMISS_NOW" in
        ''|*[!0-9]*)
            return
            ;;
    esac
    if [ "$LAST_STOCK_OVERLAY_BACK_UPTIME" -ge 0 ] &&
        [ "$DISMISS_NOW" -lt $((LAST_STOCK_OVERLAY_BACK_UPTIME + STOCK_OVERLAY_BACK_COOLDOWN_SECONDS)) ]; then
        return
    fi

    DISMISS_TEMP="$DATA_ROOT/.guard-stock-overlay-back-$ROUTE.txt"
    input keyevent 4 > "$DISMISS_TEMP" 2>&1
    DISMISS_RESULT=$?
    LAST_STOCK_OVERLAY_BACK_UPTIME=$DISMISS_NOW
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) quiescence=stock-overlay-dismiss reason=$DISMISS_REASON input_result=$DISMISS_RESULT action=back-on-exact-focused-stock-window"
        cat "$DISMISS_TEMP"
    } >> "$LOG"
    rm -f "$DISMISS_TEMP"
    chmod 0644 "$LOG"
}

request_stock_home_once() {
"""
    text = replace_once(
        text,
        request_anchor,
        request_replacement,
        "focused stock overlay dismissal helper",
    )

    loop_init_anchor = """POST_USB_FAST_UNTIL=0
QUIESCENCE_FAST_UNTIL=0
if [ "$ROUTE" = "rockbox" ]; then
"""
    loop_init_replacement = """POST_USB_FAST_UNTIL=0
QUIESCENCE_FAST_UNTIL=0
LAST_DATABASE_CANCEL_UPTIME=-1
LAST_STOCK_OVERLAY_BACK_UPTIME=-1
if [ "$ROUTE" = "rockbox" ]; then
"""
    text = replace_once(
        text,
        loop_init_anchor,
        loop_init_replacement,
        "paced guard state",
    )

    overlay_anchor = """        quiesce_stock_database "stock-overlay-observed"
        if power_is_awake_screen_on; then
            request_target "route-quiescence-stock-overlay"
        fi
"""
    overlay_replacement = """        quiesce_stock_database "stock-overlay-observed"
        if power_is_awake_screen_on; then
            dismiss_stock_overlay_once "stock-overlay-observed"
            request_target "route-quiescence-stock-overlay"
        fi
"""
    text = replace_once(
        text,
        overlay_anchor,
        overlay_replacement,
        "overlay dismissal and target recovery",
    )

    busy_anchor = """                else
                    continue
                fi
"""
    paced_replacement = """                else
                    sleep 1
                    continue
                fi
"""
    text = replace_once(
        text,
        busy_anchor,
        paced_replacement,
        "quiescence loop pacing",
    )
    return text


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    return data if data.endswith(b"\n") else data + b"\n"


def script_payloads() -> dict[str, bytes]:
    payloads: dict[str, bytes] = {}
    for name, data in v66.script_payloads().items():
        text = replace_identity(data.decode("ascii"))
        if name == ROUTE_GUARD:
            text = patch_route_guard(text)
        payloads[name] = script_bytes(text)
    return payloads


def verify_sources() -> None:
    if not V66_ZIP.is_file():
        raise FileNotFoundError(V66_ZIP)
    if sha256(V66_ZIP) != V66_ZIP_SHA256:
        raise RuntimeError("V66 base ZIP drifted")
    with zipfile.ZipFile(V66_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V66 base ZIP failed CRC verification")
        if any(name not in archive.namelist() for name in FILES):
            raise RuntimeError("V66 base ZIP is incomplete")
        if sha256_bytes(archive.read("recovery.img")) != V66_RECOVERY_SHA256:
            raise RuntimeError("V66 recovery image drifted")
    script_payloads()


def compose_from_v66() -> None:
    verify_sources()
    expected_parent = (ROOT / "12_build_outputs").resolve()
    if OUT.resolve().parent != expected_parent:
        raise RuntimeError(f"Refusing unsafe output path: {OUT}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V66_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def recovery_parser():
    return v66.recovery_parser()


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    parser = recovery_parser()
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V66 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    base_payloads = v66.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map or entry_map[name]["data"] != base_payloads[name]:
            raise RuntimeError(f"Embedded V66 script drifted: {name}")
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
        raise RuntimeError("V67 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if any(final_entries[name]["data"] != data for name, data in payloads.items()):
        raise RuntimeError("V67 embedded scripts failed post-repack verification")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V67 recovery kernel or MediaTek label changed")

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
    with zipfile.ZipFile(V66_ZIP) as archive:
        base_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v66_sha256": base_hashes[name],
            "matches_v66": output_hash == base_hashes[name],
        }

    manifest = {
        "build": "y2-v67-paced-overlay-recovery",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V66_ZIP.relative_to(ROOT)),
            "sha256": V66_ZIP_SHA256,
            "physical_result": (
                "V66 retained playback, volume, sleep/wake, power menu, USB export, "
                "and Rockbox return, but regressed clean presentation: stock root "
                "and media dialogs appeared after Rockbox boot, and USB return "
                "showed black transitions plus top-row artifacts."
            ),
        },
        "root_cause": (
            "V66's new sixteen-second quiescence window used an unpaced continue "
            "path, repeatedly running dumpsys and service probes without sleeping. "
            "It also sent CANCEL_SCAN and immediately stopped the service, preventing "
            "the service's coroutine completion path from reliably dismissing its "
            "dialog. The separate BootCompletedReceiver storage prompt was not a "
            "service window and therefore was not covered by service stop."
        ),
        "purpose": (
            "Restore bounded one-second guard pacing, use the stock service's own "
            "cancel action without immediately destroying its cleanup path, dismiss "
            "only an exact focused stock window with Back, and immediately restore "
            "the existing Rockbox task."
        ),
        "behavior_delta": (
            "Only the Rockbox-route guard changes. Quiescence loops sleep one second; "
            "database cancellation is cooldown-limited to once per two seconds; "
            "am stopservice is removed; and a focused com.innioasis.y2 overlay can "
            "receive one cooldown-limited Back event before Rockbox task reassertion."
        ),
        "theme_contract": (
            "V67 retains V41's generated-and-stale-only default-config rule and exact "
            "V66 system/APK payload. User-selected SNAZZ3 or another complete theme "
            "must survive USB return and a full power-off cold Rockbox boot."
        ),
        "safety_boundary": (
            "No package force-stop, process signal, component disable, clear-data, "
            "preferred-HOME mutation, stock APK modification, platform media "
            "service stop, forged boot completion, or action before real "
            "sys.boot_completed=1. Back is emitted only when the focused window "
            "belongs to com.innioasis.y2 and the Rockbox route is awake."
        ),
        "firmware_delta": (
            "Exact V66 except recovery.img. Inside recovery, only the route, guard, "
            "and early diagnostic script identities change; only the guard gains "
            "paced cancellation and focused-overlay dismissal. LK, boot, system, "
            "userdata, Rockbox APK/native payload, recovery kernel/init/environment, "
            "and USB launcher are exact V66."
        ),
        "next_physical_gate": [
            "Pass stock baseline, then flash complete V67 with Download Only.",
            "Cold boot Volume Down and require Rockbox without stock root or dialogs.",
            "Require no sustained black transition and record any top-row residue.",
            "Confirm playback, both volume directions, sleep/wake, and power menu.",
            "Select SNAZZ3 and return to Rockbox root.",
            "Run USB export, ten-second mount, safe eject, disable, and unplug.",
            "Require one direct responsive SNAZZ3 Rockbox return without stock dialogs.",
            "Power off fully, cold boot Volume Down, and require SNAZZ3 still selected.",
            "Repeat one final sleep/wake and preserve Y2_V67_DEBUG evidence.",
        ],
        "known_remaining_gates": [
            "A clean physical pass is required; offline validation cannot prove window timing.",
            "Top-row framebuffer residue remains a release blocker if still visible.",
            "The public update profile must preserve settings/themes without a destructive baseline.",
            "Editable boot mappings, centre wake latency, recovery, and long-duration regression remain.",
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
                "# Y2 V67 Paced Overlay Recovery",
                "",
                "V67 removes V66's unpaced guard loop, preserves the stock scan",
                "service cleanup path, and dismisses only an exact focused stock",
                "overlay before restoring Rockbox.",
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
    compose_from_v66()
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
                    if not item["matches_v66"]
                ],
                "recovery": recovery_patch,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
