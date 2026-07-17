#!/usr/bin/env python3
"""Build V59 as a bounded Android boot-completion bridge over exact V58."""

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


v58 = load_module(
    "v58_builder_base",
    ROOT / "00_tools" / "build_y2_v58_inline_focus_takeover.py",
)
boot_tools = v58.boot_tools
FILES = v58.FILES
OFFICIAL = v58.OFFICIAL

V58_ZIP = ROOT / "12_build_outputs" / "y2-v58-inline-focus-takeover.zip"
V58_ZIP_SHA256 = "E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662"
V58_RECOVERY_SHA256 = "266D633AF87034330C30B115C88639439BD8B7F5DB5E090B94351266299AE51D"
V59_GUARD = ROOT / "00_tools" / "y2v59routeguard.sh"

OUT = ROOT / "12_build_outputs" / "y2-v59-boot-completion-bridge"
ZIP = ROOT / "12_build_outputs" / "y2-v59-boot-completion-bridge.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v59-boot-completion-bridge.zip.sha256.txt"
REPORT_JSON = "y2-v59-boot-completion-bridge.json"
REPORT_MD = "y2-v59-boot-completion-bridge.md"
BUILD_TIMESTAMP_UTC = "2026-07-17T07:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 17, 7, 0, 0)
CPIO_MTIME = 1784271600
PARTITION_SIZE = 16 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def normalized_text(path: Path) -> str:
    return path.read_text(encoding="ascii").replace("\r\n", "\n")


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    if not data.endswith(b"\n"):
        data += b"\n"
    return data


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one match, found {count}")
    return text.replace(old, new, 1)


def transform_route() -> str:
    text = v58.transform_route()
    text = replace_once(
        text,
        'BUILD="y2-v58-inline-focus-takeover"',
        'BUILD="y2-v59-boot-completion-bridge"',
        "route build identity",
    )
    text = replace_once(
        text,
        'DATA_ROOT="/data/local/tmp/Y2_V58_DEBUG"',
        'DATA_ROOT="/data/local/tmp/Y2_V59_DEBUG"',
        "route data root",
    )
    text = replace_once(
        text,
        'INHERITED_V57_ROOT="/data/local/tmp/Y2_V57_DEBUG"',
        'INHERITED_V58_ROOT="/data/local/tmp/Y2_V58_DEBUG"\n'
        'INHERITED_V57_ROOT="/data/local/tmp/Y2_V57_DEBUG"',
        "route inherited V58 root",
    )
    text = text.replace("Y2 V58", "Y2 V59")
    text = text.replace("Y2_V58_DEBUG/$SESSION", "Y2_V59_DEBUG/$SESSION")
    text = text.replace('y2_v58_"$ROUTE', 'y2_v59_"$ROUTE')

    text = replace_once(
        text,
        '        "$DATA_ROOT"/inline-takeover-*.txt \\\n'
        '        "$DATA_ROOT"/early-latest.txt \\\n'
        '        "$INHERITED_V57_ROOT"/guard-*.txt \\\n',
        '        "$DATA_ROOT"/inline-takeover-*.txt \\\n'
        '        "$DATA_ROOT"/boot-completion-bridge-*.txt \\\n'
        '        "$DATA_ROOT"/early-latest.txt \\\n'
        '        "$INHERITED_V58_ROOT"/guard-*.txt \\\n'
        '        "$INHERITED_V58_ROOT"/route-dispatched-*.txt \\\n'
        '        "$INHERITED_V58_ROOT"/inline-takeover-*.txt \\\n'
        '        "$INHERITED_V58_ROOT"/boot-completion-bridge-*.txt \\\n'
        '        "$INHERITED_V58_ROOT"/usb-*.txt \\\n'
        '        "$INHERITED_V57_ROOT"/guard-*.txt \\\n',
        "route bridge and inherited V58 support evidence",
    )

    helper_start = text.index("kill_stock_processes_inline() {\n")
    helper_end = text.index("\n\ncapture_filtered_logcat() {", helper_start)
    preserve_helper = r'''record_stock_processes_inline() {
    STOCK_ROWS=$(stock_process_snapshot)
    if [ -z "$STOCK_ROWS" ]; then
        log_inline "inline=stock-process-preservation action=no-exact-stock-process-present"
        return
    fi
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) inline=stock-processes-preserved-for-home-idle"
        echo "$STOCK_ROWS"
        echo "inline=stock-process-preservation target_foreground=proved action=observe-only-no-kill"
    } >> "$INLINE_LOG"
    chmod 0644 "$INLINE_LOG"
}'''
    text = text[:helper_start] + preserve_helper + text[helper_end:]

    text = replace_once(
        text,
        "inline=target-foreground-proved elapsed=$ELAPSED "
        "action=exact-stock-process-cleanup-before-heavy-capture",
        "inline=target-foreground-proved elapsed=$ELAPSED "
        "action=preserve-stock-processes-for-home-idle-before-heavy-capture",
        "inline action description",
    )
    text = replace_once(
        text,
        "            kill_stock_processes_inline",
        "            record_stock_processes_inline",
        "inline preservation call",
    )
    text = replace_once(
        text,
        "capture_full_snapshot target-first-foreground-after-inline-takeover",
        "capture_full_snapshot target-first-foreground-after-stock-preservation",
        "inline capture label",
    )
    text = replace_once(
        text,
        '        dumpsys activity activities 2>/dev/null | grep -E '
        '"mResumedActivity|mFocusedActivity"\n'
        '        echo "--- relevant processes ---"',
        '        dumpsys activity activities 2>/dev/null | grep -E '
        '"mResumedActivity|mFocusedActivity|mBooting=|mBooted=|mState=BOOTING"\n'
        '        echo "--- power gate ---"\n'
        '        dumpsys power 2>/dev/null | grep -E '
        '"mWakefulness=|mBootCompleted=|mSystemReady=|mDisplayReady=|'
        'mScreenOn=|mWakeLockSummary="\n'
        '        echo "--- relevant processes ---"',
        "route state boot and power gate evidence",
    )

    if 'kill -9 "$PID"' in text:
        raise RuntimeError("V59 route retained an exact stock process kill")
    if "force-stop" in text or "pm disable" in text:
        raise RuntimeError("V59 route retained package mutation")
    if "y2-v58-inline-focus-takeover" in text:
        raise RuntimeError("V59 route retained the V58 current build identity")
    if "/Y2_V58_DEBUG/$SESSION" in text or 'y2_v58_"$ROUTE' in text:
        raise RuntimeError("V59 route retained a V58 current output path")
    return text


def transform_guard() -> str:
    text = normalized_text(V59_GUARD)
    if 'kill -9 "$PID"' in text or "force-stop" in text or "pm disable" in text:
        raise RuntimeError("V59 guard contains forbidden process/package mutation")
    if "setprop sys.boot_completed" in text:
        raise RuntimeError("V59 guard must observe, never forge, boot completion")
    return text


def transform_early() -> str:
    text = v58.transform_early()
    text = replace_once(
        text,
        'BUILD="y2-v58-inline-focus-takeover"',
        'BUILD="y2-v59-boot-completion-bridge"',
        "early build identity",
    )
    text = replace_once(
        text,
        'DATA_ROOT="/data/local/tmp/Y2_V58_DEBUG"',
        'DATA_ROOT="/data/local/tmp/Y2_V59_DEBUG"',
        "early data root",
    )
    text = text.replace("Y2 V58", "Y2 V59")
    text = text.replace("Y2_V58_DEBUG/$SESSION", "Y2_V59_DEBUG/$SESSION")
    text = text.replace('y2_v58_"$ROUTE', 'y2_v59_"$ROUTE')
    text = replace_once(
        text,
        'for SUPPORT in "$DATA_ROOT"/guard-*.txt '
        '"$DATA_ROOT"/route-dispatched-*.txt '
        '"$DATA_ROOT"/inline-takeover-*.txt; do',
        'for SUPPORT in "$DATA_ROOT"/guard-*.txt '
        '"$DATA_ROOT"/route-dispatched-*.txt '
        '"$DATA_ROOT"/inline-takeover-*.txt '
        '"$DATA_ROOT"/boot-completion-bridge-*.txt; do',
        "early bridge support evidence",
    )
    text = replace_once(
        text,
        '            echo "screen_state=$(cat /sys/power/state 2>/dev/null)"\n'
        '            echo "--- mounts ---"',
        '            echo "screen_state=$(cat /sys/power/state 2>/dev/null)"\n'
        '            echo "--- power gate ---"\n'
        '            dumpsys power 2>/dev/null | grep -E '
        '"mWakefulness=|mBootCompleted=|mSystemReady=|mDisplayReady=|'
        'mScreenOn=|mWakeLockSummary="\n'
        '            echo "--- Android boot activity state ---"\n'
        '            dumpsys activity activities 2>/dev/null | grep -E '
        '"mBooting=|mBooted=|mState=BOOTING|SplashActivity|MainActivity"\n'
        '            echo "--- mounts ---"',
        "early power and boot state evidence",
    )
    if "y2-v58-inline-focus-takeover" in text:
        raise RuntimeError("V59 early logger retained the V58 build identity")
    if "/Y2_V58_DEBUG/$SESSION" in text or 'y2_v58_"$ROUTE' in text:
        raise RuntimeError("V59 early logger retained a V58 current output path")
    return text


def script_payloads() -> dict[str, bytes]:
    return {
        "sbin/y2v36route.sh": script_bytes(transform_route()),
        "sbin/y2v40routeguard.sh": script_bytes(transform_guard()),
        "sbin/y2v54earlydiag.sh": script_bytes(transform_early()),
    }


def verify_sources() -> None:
    missing = [str(path) for path in (V58_ZIP, V59_GUARD) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V59 inputs: " + ", ".join(missing))
    actual = sha256(V58_ZIP)
    if actual != V58_ZIP_SHA256:
        raise RuntimeError(f"V58 ZIP drifted: {actual} != {V58_ZIP_SHA256}")
    with zipfile.ZipFile(V58_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V58 base ZIP failed CRC verification")
        missing_members = [name for name in FILES if name not in archive.namelist()]
        if missing_members:
            raise RuntimeError("V58 base ZIP is missing: " + ", ".join(missing_members))
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V58_RECOVERY_SHA256:
        raise RuntimeError(
            f"V58 recovery drifted: {recovery_hash} != {V58_RECOVERY_SHA256}"
        )
    script_payloads()


def compose_from_v58() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V58_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V58_RECOVERY_SHA256:
        raise RuntimeError("Composed V58 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    parser = v58.v57.v56.v55.v54.v53.v52.v40.v39_builder
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V58 recovery CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}
    v58_payloads = v58.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map:
            raise RuntimeError(f"V58 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        if before_script != v58_payloads[name]:
            raise RuntimeError(f"Embedded V58 script drifted: {name}")
        if before_script == after_script:
            raise RuntimeError(f"V59 script is unchanged from V58: {name}")
        entry_map[name]["data"] = after_script
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME
        changes[name] = {
            "before_sha256": sha256_bytes(before_script),
            "after_sha256": sha256_bytes(after_script),
            "size": len(after_script),
        }

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V59 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, payload in payloads.items():
        if final_entries[name]["data"] != payload:
            raise RuntimeError(f"V59 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V59 recovery kernel or MediaTek ramdisk label changed")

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
    with zipfile.ZipFile(V58_ZIP) as archive:
        v58_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v58_sha256": v58_hashes[name],
            "matches_v58": output_hash == v58_hashes[name],
        }

    manifest = {
        "build": "y2-v59-boot-completion-bridge",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "physical_basis": {
            "v58_stock_gate": "passed",
            "v58_rockbox_route": (
                "passed; Rockbox remained interactive and the operator selected SNAZZ3"
            ),
            "v58_power_input": (
                "six short-power requests reached goToSleepNoUpdateLocked"
            ),
            "v58_power_gate": (
                "mBootCompleted=false, mWakefulness=Awake and mScreenOn=true "
                "through every request; no persistent Rockbox wake lock"
            ),
            "v58_home_lifecycle": (
                "stock HOME PID 1175 was killed before HOME idle; Activity Manager "
                "remained mBooting=true and user 0 remained BOOTING"
            ),
            "v58_sd_evidence": (
                "48 files, 11,948,973 bytes, 48/48 source-to-copy SHA-256 matches"
            ),
        },
        "correction": (
            "Retain V58's early route and selected-target proof, preserve every stock "
            "process, allow one bounded HOME-idle boot-completion bridge, then return "
            "the selected target. Never reassert while power is asleep/screen-off."
        ),
        "unchanged": (
            "All V58 firmware members except recovery.img; within recovery, kernel, "
            "MediaTek label, init files, USB guard, and every CPIO entry except the "
            "route, foreground guard, and early diagnostic scripts."
        ),
        "diagnostics": {
            "internal": "/data/local/tmp/Y2_V59_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V59_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V59_DEBUG/<session>/",
            ],
            "route_window_seconds": 300,
            "early_window_seconds": 600,
            "new": [
                "boot-completion bridge timeline keyed by full boot ID and route",
                "natural HOME reclaim and single explicit HOME fallback records",
                "Activity Manager boot state and PowerManager boot gate samples",
                "sleep-aware target guard that holds all starts while power is off",
            ],
            "retained": [
                "validated current-boot dispatch signal and selected-target proof",
                "full logcat, Activity Manager events, and raw input",
                "power, display, window, process, package, storage, dmesg, and memory",
                "app markers, bounded SD copies, and explicit completion records",
            ],
        },
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "Restore/pass official stock, flash complete V59, pass the full no-key "
            "stock gate, then perform one disconnected Volume Down boot. Confirm "
            "Rockbox, observe any bounded stock bridge, and test three sleep/wake "
            "cycles before USB."
        ),
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V59 Boot-Completion Bridge",
                "",
                "V59 is exact V58 except for three scripts inside recovery.img.",
                "It preserves stock processes, allows one bounded Android HOME-idle",
                "boot-completion bridge, returns Rockbox, and suppresses guard starts",
                "while the device is asleep. All V58 diagnostics remain and bridge,",
                "boot-state, and power-gate evidence is added.",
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
    compose_from_v58()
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
                    if not item["matches_v58"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
