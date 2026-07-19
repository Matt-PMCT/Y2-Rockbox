#!/usr/bin/env python3
"""Build V68: event-driven stock scan cancellation plus clean/faster Rockbox return."""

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


v67 = load_module(
    "v67_builder_base",
    ROOT / "00_tools" / "build_y2_v67_paced_overlay_recovery.py",
)
boot_tools = v67.boot_tools
FILES = v67.FILES
OFFICIAL = v67.OFFICIAL
ROUTE_GUARD = v67.ROUTE_GUARD

V67_ZIP = ROOT / "12_build_outputs" / "y2-v67-paced-overlay-recovery.zip"
V67_ZIP_SHA256 = "4D53BA76B2AB3A2FD4899BFA79A859624A766330A9C84575B58426C7456E6484"
V67_RECOVERY_SHA256 = "01ED5A63096FA25621AF1FB755FB9B1B3E82AB88A03DD3C294ADC906940A8F4A"
V68_SYSTEM = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v68-clean-return"
    / "system.img"
)

OUT = ROOT / "12_build_outputs" / "y2-v68-clean-scan-display-return"
ZIP = ROOT / "12_build_outputs" / "y2-v68-clean-scan-display-return.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v68-clean-scan-display-return.zip.sha256.txt"
REPORT_JSON = "y2-v68-clean-scan-display-return.json"
REPORT_MD = "y2-v68-clean-scan-display-return.md"
BUILD_TIMESTAMP_UTC = "2026-07-19T07:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 19, 17, 0, 0)
CPIO_MTIME = 1784444400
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
        raise RuntimeError(f"V67 {label} anchor drifted")
    return text.replace(before, after, 1)


def replace_identity(text: str) -> str:
    text = text.replace(
        "y2-v67-paced-overlay-recovery",
        "y2-v68-clean-scan-display-return",
    )
    text = text.replace("Y2_V67_DEBUG", "Y2_V68_DEBUG")
    text = text.replace("Y2 V67", "Y2 V68")
    text = text.replace('y2_v67_"$ROUTE', 'y2_v68_"$ROUTE')
    return text.replace("y2_v67_", "y2_v68_")


def patch_route_guard(text: str) -> str:
    helper_anchor = """request_stock_home_once() {
"""
    helper = r"""stock_scan_event_guard() {
    EVENT_LOG="$DATA_ROOT/scan-event-guard-$BOOT_ID-$ROUTE.txt"
    {
        echo "build=$BUILD event_guard=start route=$ROUTE source=ActivityThread ACTION_REFRESH_DATABASE"
        echo "policy=cancel-exact-stock-database-job-only-no-component-disable-no-process-stop"
    } > "$EVENT_LOG"
    chmod 0644 "$EVENT_LOG"

    logcat -b main -v time ActivityThread:D '*:S' 2>/dev/null |
    while IFS= read EVENT_LINE; do
        case "$EVENT_LINE" in
            *SVC-SERVICE_ARGS*ACTION_REFRESH_DATABASE*DatabaseRefreshService*)
                if [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" != "rockbox" ]; then
                    echo "build=$BUILD event_guard=exit reason=route-changed line=$EVENT_LINE" >> "$EVENT_LOG"
                    chmod 0644 "$EVENT_LOG"
                    break
                fi
                EVENT_TEMP="$DATA_ROOT/.scan-event-cancel-$BOOT_ID.txt"
                am startservice -a "$STOCK_DATABASE_CANCEL_ACTION" \
                    -n "$STOCK_DATABASE_COMPONENT" > "$EVENT_TEMP" 2>&1
                EVENT_RESULT=$?
                {
                    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) event_guard=refresh-detected cancel_result=$EVENT_RESULT action=immediate-cancel-job-only"
                    echo "$EVENT_LINE"
                    cat "$EVENT_TEMP"
                } >> "$EVENT_LOG"
                rm -f "$EVENT_TEMP"
                chmod 0644 "$EVENT_LOG"
                ;;
        esac
    done
}

request_stock_home_once() {
"""
    text = replace_once(
        text,
        helper_anchor,
        helper,
        "event-driven scan guard helper",
    )

    start_anchor = """log_event "guard=dispatch-signal-confirmed waited_seconds=$SIGNAL_WAIT signal_present=yes"
cat "$DISPATCH_SIGNAL" >> "$LOG" 2>/dev/null
if [ -f "$INLINE_LOG" ]; then
"""
    start_replacement = """log_event "guard=dispatch-signal-confirmed waited_seconds=$SIGNAL_WAIT signal_present=yes"
cat "$DISPATCH_SIGNAL" >> "$LOG" 2>/dev/null
if [ "$ROUTE" = "rockbox" ]; then
    stock_scan_event_guard &
    STOCK_SCAN_EVENT_GUARD_PID=$!
    log_event "event_guard=started pid=$STOCK_SCAN_EVENT_GUARD_PID trigger=dispatch-signal-confirmed"
fi
if [ -f "$INLINE_LOG" ]; then
"""
    text = replace_once(
        text,
        start_anchor,
        start_replacement,
        "event-driven scan guard start",
    )

    polling_anchor = """    elif [ "$ROUTE" = "rockbox" ] && [ "$CURRENT_BOOT_COMPLETED" = "1" ] &&
        [ "$QUIESCENCE_FAST_UNTIL" -gt 0 ]; then
        quiesce_stock_database "bounded-fast-window"
    fi
"""
    polling_replacement = """    elif [ "$ROUTE" = "rockbox" ] && [ "$CURRENT_BOOT_COMPLETED" = "1" ] &&
        [ "$QUIESCENCE_FAST_UNTIL" -gt 0 ]; then
        # The streaming ActivityThread guard cancels each exact refresh event.
        # Keep this window only for rapid foreground recovery; avoid repeated
        # dumpsys/service calls on the MT6582.
        :
    fi
"""
    text = replace_once(
        text,
        polling_anchor,
        polling_replacement,
        "remove repeated service polling",
    )
    return text


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    return data if data.endswith(b"\n") else data + b"\n"


def script_payloads() -> dict[str, bytes]:
    payloads: dict[str, bytes] = {}
    for name, data in v67.script_payloads().items():
        text = replace_identity(data.decode("ascii"))
        if name == ROUTE_GUARD:
            text = patch_route_guard(text)
        payloads[name] = script_bytes(text)
    return payloads


def verify_sources() -> None:
    if not V67_ZIP.is_file() or sha256(V67_ZIP) != V67_ZIP_SHA256:
        raise RuntimeError("V67 base ZIP missing or drifted")
    if not V68_SYSTEM.is_file():
        raise FileNotFoundError(V68_SYSTEM)
    with zipfile.ZipFile(V67_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V67 base ZIP failed CRC verification")
        if any(name not in archive.namelist() for name in FILES):
            raise RuntimeError("V67 base ZIP is incomplete")
        if sha256_bytes(archive.read("recovery.img")) != V67_RECOVERY_SHA256:
            raise RuntimeError("V67 recovery image drifted")
    script_payloads()


def compose() -> None:
    verify_sources()
    expected_parent = (ROOT / "12_build_outputs").resolve()
    if OUT.resolve().parent != expected_parent:
        raise RuntimeError(f"Refusing unsafe output path: {OUT}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V67_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))
    shutil.copy2(V68_SYSTEM, OUT / "system.img")


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    parser = v67.recovery_parser()
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V67 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    base_payloads = v67.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map or entry_map[name]["data"] != base_payloads[name]:
            raise RuntimeError(f"Embedded V67 script drifted: {name}")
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
        raise RuntimeError("V68 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if any(final_entries[name]["data"] != data for name, data in payloads.items()):
        raise RuntimeError("V68 embedded scripts failed post-repack verification")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V68 recovery kernel or MediaTek label changed")
    return {
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "size": len(after),
        "partition_limit": PARTITION_SIZE,
        "kernel_unchanged": True,
        "changed_cpio_entries": sorted(payloads),
        "scripts": changes,
    }


def write_reports(recovery_patch: dict[str, object]) -> dict[str, object]:
    with zipfile.ZipFile(V67_ZIP) as archive:
        base_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v67_sha256": base_hashes[name],
            "matches_v67": output_hash == base_hashes[name],
        }

    manifest = {
        "build": "y2-v68-clean-scan-display-return",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V67_ZIP.relative_to(ROOT)),
            "sha256": V67_ZIP_SHA256,
            "physical_result": (
                "V67 passed stock baseline, Rockbox boot, playback, volume, sleep/wake, "
                "power menu, USB export/return, SNAZZ3 selection, and cold-boot theme "
                "persistence. Release blockers were transient stock scan windows, stale "
                "top-row pixels, and a roughly four-second black USB return."
            ),
        },
        "evidence_root_cause": {
            "stock_scan": (
                "DatabaseRefreshService traversed both storage roots. Refresh producers "
                "could restart it after V67's two-second cooldown cancellation, so visual "
                "dismissal did not prove the scan had stopped."
            ),
            "artifacts": (
                "RockboxFramebuffer copied a full bitmap but locked a dirty Android canvas, "
                "leaving pixels outside the clipped region stale until surface recreation."
            ),
            "black_return": (
                "Rockbox was expectedly killed by Android for media unmount, then waited a "
                "fixed five-second storage-settle gate before process/task return."
            ),
        },
        "behavior_delta": [
            "Stream exact ActivityThread ACTION_REFRESH_DATABASE events and immediately send the stock service's own CANCEL_SCAN action.",
            "Remove repeated fast-window service dumpsys/cancel polling; exact-overlay Back/reassert remains as fallback.",
            "Promote native dirty updates to full Android-surface posts and clear the surface before the first Rockbox frame.",
            "Reduce USB return settle from five seconds to two seconds while retaining primary/secondary readability gates.",
        ],
        "database_contract": (
            "The Innioasis stock scan is not Rockbox's database. Rockbox Files reads storage "
            "directly; Rockbox Database uses its own .rockbox/database_*.tcd tagcache. "
            "Android mount, MediaProvider, SystemUI USB, and vold behavior remain intact."
        ),
        "theme_contract": (
            "SNAZZ3 persistence is now physically proven across USB and a full cold boot. "
            "V68 preserves the generated-and-stale-only config rule and never overwrites a "
            "valid user-selected theme."
        ),
        "safety_boundary": (
            "No component disable, package force-stop, process signal, clear-data, stock APK "
            "modification, platform media stop, or forged boot completion. Cancellation is "
            "Rockbox-route-only and uses the stock scanner's documented in-app action."
        ),
        "next_three_tests": [
            {
                "focus": "Clean cold boot",
                "pass": "No stock scan/storage windows, black flash, or upper artifacts before responsive SNAZZ3 root.",
            },
            {
                "focus": "Clean fast USB round trip",
                "pass": "Both drives export; after safe eject/disable, SNAZZ3 returns in about two to three seconds without stock UI or residue.",
            },
            {
                "focus": "Persistence and regression",
                "pass": "Change to a second complete theme, cold power-cycle, then pass playback, volume, sleep/wake, and power menu.",
            },
        ],
        "firmware_delta": (
            "Only recovery.img and system.img differ from V67. Recovery changes route/debug "
            "identities plus the event-driven scan guard. System changes Rockbox Java classes; "
            "V65 native playback libraries are retained byte-for-byte. LK, boot, userdata, "
            "recovery kernel/init/environment, stock APK, and USB launcher are unchanged."
        ),
        "recovery_image": recovery_patch,
        "files": files,
        "flash_safety": "Complete ZIP, Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "# Y2 V68 Clean Scan, Display, and Return\n\n"
        "V68 combines event-driven stock scan cancellation, full-surface Rockbox "
        "redraw, and a guarded two-second USB return.\n\n"
        "Use only the complete ZIP with Download Only. Never use Format All.\n",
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
    compose()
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
                    if not item["matches_v67"]
                ],
                "recovery": recovery_patch,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
