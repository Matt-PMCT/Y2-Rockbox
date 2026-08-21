#!/usr/bin/env python3
"""Build Stock Bluetooth V2 with bounded, quiescent boot diagnostics."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-v2-test.zip"
BASE_SHA256 = "0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA"
IMAGE_WORK = WORK / "beta2-07-bluetooth-stock-v2-images"
OUT = WORK / "beta2-07-bluetooth-stock-v2-test.zip"
OUT_SHA = WORK / "beta2-07-bluetooth-stock-v2-test.zip.sha256.txt"
REPORT = WORK / "beta2-07-bluetooth-stock-v2-build.json"
ZIP_TIMESTAMP = (2026, 8, 20, 12, 0, 0)
CPIO_MTIME = 1787216400

FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)
EARLY_DIAG = "sbin/y2v54earlydiag.sh"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v99 = load(
    "bluetooth_stock_v2_v99_tools",
    ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py",
)
PATCHER = v99.PATCHER
ROUTE_SCRIPT = v99.ROUTE_SCRIPT


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Stock Bluetooth V2 package failed CRC")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise RuntimeError(f"Stock Bluetooth V2 {label} anchor drifted")
    return text.replace(old, new, 1)


def patch_route_script(data: bytes) -> bytes:
    """Retain route ownership while ending forensic work at foreground-ready."""
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-boot-v4"',
        'BUILD="y2-beta2-bluetooth-stock-v2-diagnostics-quiesced"',
        "route identity",
    )

    live_capture = r'''logcat -v threadtime -f "$OUT/20-logcat-live.txt" >/dev/null 2>&1 &
LOGCAT_PID=$!
getevent -lt > "$OUT/21-input-events-live.txt" 2>&1 &
INPUT_PID=$!
logcat -b events -v threadtime -f "$OUT/23-activity-events-live.txt" >/dev/null 2>&1 &
EVENTS_PID=$!
'''
    quiescent_capture = r'''# Beta 2 runtime builds keep only bounded route markers. Continuous logcat and
# getevent collectors caused sustained load and are intentionally not started.
LOGCAT_PID=""
INPUT_PID=""
EVENTS_PID=""
'''
    text = replace_once(
        text, live_capture, quiescent_capture, "live-capture",
    )

    stop_capture = r'''stop_live_capture() {
    kill "$INPUT_PID" >/dev/null 2>&1
    kill "$LOGCAT_PID" >/dev/null 2>&1
    kill "$EVENTS_PID" >/dev/null 2>&1
    wait "$INPUT_PID" >/dev/null 2>&1
    wait "$LOGCAT_PID" >/dev/null 2>&1
    wait "$EVENTS_PID" >/dev/null 2>&1
}
'''
    bounded_stop = r'''stop_live_capture() {
    for CAPTURE_PID in "$INPUT_PID" "$LOGCAT_PID" "$EVENTS_PID"; do
        [ -n "$CAPTURE_PID" ] || continue
        kill "$CAPTURE_PID" >/dev/null 2>&1
        wait "$CAPTURE_PID" >/dev/null 2>&1
    done
}
'''
    text = replace_once(
        text, stop_capture, bounded_stop, "capture-stop",
    )

    finish_capture = r'''finish_capture() {
    COMPLETION="$1"
    REASON="$2"
    capture_filtered_logcat
    capture_support_logs
    capture_app_markers
    stop_live_capture
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "session=$SESSION"
        echo "completion=$COMPLETION"
        echo "reason=$REASON"
        echo "completed_date=$(date 2>/dev/null)"
        echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$OUT/99-capture-complete.txt"
    copy_all_storage full
    sync
    exit 0
}
'''
    bounded_finish = r'''finish_capture() {
    COMPLETION="$1"
    REASON="$2"
    stop_live_capture
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "session=$SESSION"
        echo "completion=$COMPLETION"
        echo "reason=$REASON"
        echo "diagnostic_policy=foreground-ready-quiescence"
        echo "completed_date=$(date 2>/dev/null)"
        echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$OUT/99-capture-complete.txt"
    copy_all_storage small
    sync
    exit 0
}
'''
    text = replace_once(
        text, finish_capture, bounded_finish, "capture-finish",
    )

    readiness_copy = r'''    case "$READINESS_ATTEMPT" in
        0|5|10|15|30|60)
            copy_all_storage small
            ;;
    esac
'''
    text = replace_once(
        text,
        readiness_copy,
        '    # No repeated storage copies while Android services are settling.\n',
        "readiness-copy",
    )
    text = replace_once(
        text,
        "copy_all_storage small\n\nDISPATCH_OK=0",
        "# Route readiness is already recorded internally; defer one small copy "
        "until foreground-ready.\n\nDISPATCH_OK=0",
        "pre-dispatch-copy",
    )

    foreground_capture = r'''            capture_full_snapshot target-first-foreground-after-stock-preservation
            copy_all_storage small
'''
    foreground_finish = r'''            echo "event=runtime-diagnostics-quiesced route=$ROUTE target=$TARGET_COMPONENT" >> "$OUT/09-route-outcome-timeline.txt"
            finish_capture foreground-ready runtime-diagnostics-quiesced
'''
    text = replace_once(
        text, foreground_capture, foreground_finish, "foreground-finish",
    )
    return text.encode("ascii")


def patch_early_diag(data: bytes) -> bytes:
    """Replace the 20-minute duplicate recorder with one tiny boot marker."""
    source = data.decode("ascii")
    required = (
        'BUILD="y2-v81-continuous-handoff"',
        "MAX_SECONDS=1200",
        "logcat -v threadtime -f",
        "getevent -lt",
        'while [ "$ELAPSED" -le "$MAX_SECONDS" ]; do',
    )
    missing = [token for token in required if token not in source]
    if missing:
        raise RuntimeError(f"Stock Bluetooth V2 early-diagnostic anchors drifted: {missing}")
    return r'''#!/system/bin/sh

BUILD="y2-beta2-bluetooth-stock-v2-diagnostics-quiesced"
ROUTE="$1"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
MARKER="$DATA_ROOT/early-latest.txt"

mkdir -p "$DATA_ROOT"
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "diagnostic_policy=single-marker-no-live-collectors"
    echo "boot_id=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)"
    echo "uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$MARKER"
chmod 0644 "$MARKER"
exit 0
'''.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Stock Bluetooth V2 image path: {IMAGE_WORK}")
    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    reports: dict[str, object] = {}
    for name in ("boot.img", "recovery.img"):
        path = IMAGE_WORK / name
        path.write_bytes(members[name])
        entries, *_ = PATCHER.ramdisk(path.read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        payloads = {
            ROUTE_SCRIPT: patch_route_script(source[ROUTE_SCRIPT]),
            EARLY_DIAG: patch_early_diag(source[EARLY_DIAG]),
        }
        reports[name] = PATCHER.patch_image(name, payloads)
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("accepted Bluetooth V2 package is missing or drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Bluetooth V2 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    changed = [
        name for name in FIRMWARE_FILES if members[name] != base_firmware[name]
    ]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected Stock Bluetooth V2 delta: {changed}")

    manifest = {
        "package": "beta2-07-bluetooth-stock-v2-test",
        "release_gate": "Beta v1.2.0 item 7 reopened Stock-UI compatibility",
        "branch": "beta2/07-bluetooth-stock-ui",
        "iteration": "v2",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {
            "package": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": "Rockbox Bluetooth V2 accepted on hardware",
        },
        "evidence": {
            "stock_system_bluetooth_payload": "byte-identical to untouched Stock",
            "failed_trace_load_average": "8.51 to 10.25 during runtime capture",
            "failed_trace_pid_growth": "3688 to 9384 within captured snapshots",
            "failed_trace_duplicate_live_logs": "approximately 20 MiB per session",
            "untouched_stock_result": "native pairing, A2DP, controls and reconnect passed",
        },
        "changes": [
            "retain native signed Stock BluetoothActivity without redirect",
            "stop continuous logcat and input collectors in the route process",
            "replace the duplicate 20-minute early recorder with one small marker",
            "end route diagnostics immediately after the selected UI is foreground",
            "retain routing, component isolation, USB handling and Bluetooth payloads",
        ],
        "preserved": [
            "accepted Bluetooth V2 system image and Rockbox APK byte-for-byte",
            "signed Stock MyLauncher APK and complete Bluetooth stack byte-for-byte",
            "userdata, kernels, preloader, LK, logo, cache and partition layout",
            "native Stock Bluetooth screen and Stock visual identity",
        ],
        "changed_from_bluetooth_v2": changed,
        "boot_image_patches": image_reports,
        "image_sha256": {
            name: sha256_bytes(members[name]) for name in FIRMWARE_FILES
        },
        "device_action": "none",
    }
    members["BETA2-07-BLUETOOTH-STOCK-V2-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 07 - STOCK BLUETOOTH V2\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Native Stock Bluetooth is preserved. Only boot/recovery diagnostics "
        "are made bounded and quiescent.\n"
    ).encode("utf-8")
    members["beta2-07-bluetooth-stock-v2-test.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "changed_from_bluetooth_v2": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
