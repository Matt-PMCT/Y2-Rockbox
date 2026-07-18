#!/usr/bin/env python3
"""Build V64 with a cable-session latch and a longer physical capture window."""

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


v63 = load_module(
    "v63_builder_base",
    ROOT / "00_tools" / "build_y2_v63_usb_return_hardening.py",
)
boot_tools = v63.boot_tools
FILES = v63.FILES
OFFICIAL = v63.OFFICIAL
ROUTE_GUARD = v63.ROUTE_GUARD
EARLY_DIAG = "sbin/y2v54earlydiag.sh"

V63_ZIP = ROOT / "12_build_outputs" / "y2-v63-usb-return-hardening.zip"
V63_ZIP_SHA256 = "58185E7D80330130E684713151DFC51AF6339F03ABA4E8E50EA7195D09F20359"
V63_RECOVERY_SHA256 = "A968DD742C0EB79082EC2F9B350B6E55C718404C015159BEDCF4FE64E83A6811"

OUT = ROOT / "12_build_outputs" / "y2-v64-usb-session-latch"
ZIP = ROOT / "12_build_outputs" / "y2-v64-usb-session-latch.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v64-usb-session-latch.zip.sha256.txt"
REPORT_JSON = "y2-v64-usb-session-latch.json"
REPORT_MD = "y2-v64-usb-session-latch.md"
BUILD_TIMESTAMP_UTC = "2026-07-18T09:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 18, 9, 30, 0)
CPIO_MTIME = 1784381400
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
        raise RuntimeError(f"V63 {label} anchor drifted")
    return text.replace(before, after, 1)


def replace_identity(text: str) -> str:
    text = text.replace(
        "y2-v63-usb-return-hardening", "y2-v64-usb-session-latch"
    )
    text = text.replace("Y2_V63_DEBUG", "Y2_V64_DEBUG")
    text = text.replace("Y2 V63", "Y2 V64")
    text = text.replace('y2_v63_"$ROUTE', 'y2_v64_"$ROUTE')
    text = text.replace("y2_v63_", "y2_v64_")
    return text


def patch_route_guard(text: str) -> str:
    text = replace_once(
        text,
        '    echo "usb_return_policy=bounded-eight-second-rapid-focus-guard-then-idle-cadence"\n',
        '    echo "usb_return_policy=session-latched-disconnect-rearm-plus-bounded-rapid-focus-guard"\n',
        "USB return policy",
    )

    loop_anchor = """GUARD_CYCLE=0
USB_ACTIVITY_OBSERVED=0
POST_USB_FAST_UNTIL=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
    if [ "$ROUTE" = "rockbox" ] && [ "$USB_ACTIVITY_OBSERVED" -eq 1 ] &&
        ! snapshot_has_usb_storage_activity "$CURRENT_STATE"; then
        read NOW_UPTIME NOW_IDLE < /proc/uptime
        NOW_UPTIME=${NOW_UPTIME%%.*}
        case "$NOW_UPTIME" in
            ''|*[!0-9]*)
                POST_USB_FAST_UNTIL=0
                ;;
            *)
                POST_USB_FAST_UNTIL=$((NOW_UPTIME + POST_USB_FAST_SECONDS))
                ;;
        esac
        USB_ACTIVITY_OBSERVED=0
        log_event "guard=post-usb-fast-window action=armed seconds=$POST_USB_FAST_SECONDS until=$POST_USB_FAST_UNTIL cycle=$GUARD_CYCLE"
    fi
"""
    loop_replacement = """arm_post_usb_fast_window() {
    ARM_TRIGGER="$1"
    read NOW_UPTIME NOW_IDLE < /proc/uptime
    NOW_UPTIME=${NOW_UPTIME%%.*}
    case "$NOW_UPTIME" in
        ''|*[!0-9]*)
            POST_USB_FAST_UNTIL=0
            ;;
        *)
            POST_USB_FAST_UNTIL=$((NOW_UPTIME + POST_USB_FAST_SECONDS))
            ;;
    esac
    log_event "guard=post-usb-fast-window action=armed trigger=$ARM_TRIGGER seconds=$POST_USB_FAST_SECONDS until=$POST_USB_FAST_UNTIL cycle=$GUARD_CYCLE usb_state=$USB_GUARD_STATE session_latched=$USB_SESSION_LATCHED"
}

GUARD_CYCLE=0
USB_ACTIVITY_OBSERVED=0
USB_SESSION_LATCHED=0
POST_USB_FAST_UNTIL=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
    USB_CABLE_NOW=0
    if [ "$ROUTE" = "rockbox" ] && usb_cable_active; then
        USB_CABLE_NOW=1
        if [ "$USB_SESSION_LATCHED" -eq 0 ]; then
            USB_SESSION_LATCHED=1
            log_event "guard=usb-session action=latched trigger=cable-active cycle=$GUARD_CYCLE usb_state=$USB_GUARD_STATE"
        fi
    fi
    if [ "$ROUTE" = "rockbox" ] && [ "$USB_SESSION_LATCHED" -eq 1 ] &&
        [ "$USB_CABLE_NOW" -eq 0 ]; then
        arm_post_usb_fast_window "cable-disconnected"
        USB_SESSION_LATCHED=0
        USB_ACTIVITY_OBSERVED=0
    elif [ "$ROUTE" = "rockbox" ] && [ "$USB_ACTIVITY_OBSERVED" -eq 1 ] &&
        ! snapshot_has_usb_storage_activity "$CURRENT_STATE"; then
        arm_post_usb_fast_window "activity-closed-cable-still-active"
        USB_ACTIVITY_OBSERVED=0
    fi
"""
    text = replace_once(text, loop_anchor, loop_replacement, "guard loop")

    usb_anchor = """    elif [ "$ROUTE" = "rockbox" ] && snapshot_has_usb_storage_activity "$CURRENT_STATE" && usb_cable_active; then
        USB_ACTIVITY_OBSERVED=1
"""
    usb_replacement = """    elif [ "$ROUTE" = "rockbox" ] && snapshot_has_usb_storage_activity "$CURRENT_STATE" && usb_cable_active; then
        USB_ACTIVITY_OBSERVED=1
        USB_SESSION_LATCHED=1
"""
    return replace_once(text, usb_anchor, usb_replacement, "USB activity latch")


def patch_early_diag(text: str) -> str:
    text = replace_once(text, "MAX_SECONDS=600\n", "MAX_SECONDS=1200\n", "capture limit")
    text = text.replace(
        "0|1|2|3|5|10|15|30|60|120|180|300|600)",
        "0|1|2|3|5|10|15|30|60|120|180|300|600|900|1200)",
    )
    text = text.replace(
        "15|60|180|300|600)",
        "15|60|180|300|600|900|1200)",
    )
    text = replace_once(
        text,
        'echo "completion=bounded-600-seconds"\n',
        'echo "completion=bounded-1200-seconds"\n',
        "capture completion",
    )
    return text


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    return data if data.endswith(b"\n") else data + b"\n"


def script_payloads() -> dict[str, bytes]:
    payloads: dict[str, bytes] = {}
    for name, data in v63.script_payloads().items():
        text = replace_identity(data.decode("ascii"))
        if name == ROUTE_GUARD:
            text = patch_route_guard(text)
        elif name == EARLY_DIAG:
            text = patch_early_diag(text)
        payloads[name] = script_bytes(text)
    return payloads


def verify_sources() -> None:
    if not V63_ZIP.is_file():
        raise FileNotFoundError(V63_ZIP)
    if sha256(V63_ZIP) != V63_ZIP_SHA256:
        raise RuntimeError("V63 base ZIP drifted")
    with zipfile.ZipFile(V63_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V63 base ZIP failed CRC verification")
        if any(name not in archive.namelist() for name in FILES):
            raise RuntimeError("V63 base ZIP is incomplete")
        if sha256_bytes(archive.read("recovery.img")) != V63_RECOVERY_SHA256:
            raise RuntimeError("V63 recovery image drifted")
    script_payloads()


def compose_from_v63() -> None:
    verify_sources()
    expected_parent = (ROOT / "12_build_outputs").resolve()
    if OUT.resolve().parent != expected_parent:
        raise RuntimeError(f"Refusing unsafe output path: {OUT}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V63_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def recovery_parser():
    return v63.recovery_parser()


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    parser = recovery_parser()
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V63 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    base_payloads = v63.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if entry_map[name]["data"] != base_payloads[name]:
            raise RuntimeError(f"Embedded V63 script drifted: {name}")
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
        raise RuntimeError("V64 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if any(final_entries[name]["data"] != data for name, data in payloads.items()):
        raise RuntimeError("V64 embedded scripts failed post-repack verification")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V64 recovery kernel or MediaTek label changed")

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
    with zipfile.ZipFile(V63_ZIP) as archive:
        base_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v63_sha256": base_hashes[name],
            "matches_v63": output_hash == base_hashes[name],
        }

    manifest = {
        "build": "y2-v64-usb-session-latch",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V63_ZIP.relative_to(ROOT)),
            "sha256": V63_ZIP_SHA256,
            "physical_result": (
                "V63 passed stock boot, Rockbox playback, volume, power, and usable "
                "USB storage. Stock still appeared briefly after physical cable "
                "disconnect, including when disconnect followed a successful return."
            ),
        },
        "purpose": (
            "Keep each Rockbox-route USB session latched until physical cable "
            "disconnect, then re-arm the bounded rapid foreground guard so delayed "
            "stock HOME reclaim cannot render after the original activity-close "
            "window has expired."
        ),
        "behavior_delta": (
            "A connected/configured USB cable latches the current USB session. "
            "Closing the USB activity retains the V63 eight-second guard, while the "
            "later physical disconnect starts a fresh eight-second guard and clears "
            "the latch. Idle cadence remains one second. Early diagnostics extend "
            "from 600 to 1200 seconds to capture the complete physical test."
        ),
        "firmware_delta": (
            "Exact V63 except recovery.img. Inside recovery, only the route, guard, "
            "and early diagnostic scripts change. LK, boot, system, userdata, "
            "Rockbox APK/native payload, recovery kernel, init, environment, and USB "
            "launcher are exact V63."
        ),
        "debug_namespace": {
            "internal": "/data/local/tmp/Y2_V64_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V64_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V64_DEBUG/<session>/",
            ],
            "root_latest": "y2_v64_<route>_latest.txt",
            "early_capture_seconds": 1200,
        },
        "next_physical_gate": [
            "Pass official stock baseline first.",
            "Flash complete V64 ZIP with Download Only.",
            "Pass no-key stock and cold Volume Down Rockbox boot.",
            "Confirm playback, both volume directions, sleep/wake, and power menu.",
            "Open USB storage, enable it, wait ten seconds, safely eject, and disable it.",
            "Wait ten seconds after Rockbox returns, then physically unplug the cable.",
            "Require no visible stock root screen after physical unplug.",
            "Repeat by unplugging from the USB screen before enabling storage.",
            "Require Rockbox to return without visible stock and remain usable.",
            "Power off and preserve Y2_V64_DEBUG plus current root marker files.",
        ],
        "known_non_gates": [
            "The initial boot-completion bridge can still expose stock briefly.",
            "Stock media-scan and storage-change dialogs remain assigned to V65 quiescence.",
            "Complete-package flashing can reset user themes/settings; the public update profile must preserve userdata and user storage.",
            "Centre wake remains delayed and is assigned to V66/V67.",
            "Rockbox WPS-to-root key behavior remains a later UX correction.",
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
                "# Y2 V64 USB Session Latch",
                "",
                "V64 retains a USB-session latch until physical cable disconnect.",
                "Disconnect starts a fresh bounded eight-second foreground guard.",
                "Early diagnostics now remain active for twenty minutes.",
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
    compose_from_v63()
    recovery_patch = patch_recovery()
    manifest = write_reports(recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash} *{ZIP.name}\n", encoding="ascii")
    print(
        json.dumps(
            {
                "zip": str(ZIP),
                "size": ZIP.stat().st_size,
                "sha256": zip_hash,
                "recovery": recovery_patch,
                "changed_firmware_members": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_v63"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
