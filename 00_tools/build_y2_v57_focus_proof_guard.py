#!/usr/bin/env python3
"""Build V57 as a recovery-only foreground-proof correction over exact V56."""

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


v56 = load_module(
    "v56_builder_base",
    ROOT / "00_tools" / "build_y2_v56_bootclasspath_bounded_route.py",
)
boot_tools = v56.boot_tools
FILES = v56.FILES
OFFICIAL = v56.OFFICIAL

V56_ZIP = ROOT / "12_build_outputs" / "y2-v56-bootclasspath-bounded-route.zip"
V56_ZIP_SHA256 = "4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7"
V56_RECOVERY_SHA256 = "60BE4CCFBCDFEC0DE32935C61CA7B3003FE146A9455F1AC17D98F559D482DAB2"

V56_ROUTE = ROOT / "00_tools" / "y2v56route.sh"
V56_EARLY = ROOT / "00_tools" / "y2v56earlydiag.sh"
V57_GUARD = ROOT / "00_tools" / "y2v57routeguard.sh"

OUT = ROOT / "12_build_outputs" / "y2-v57-focus-proof-guard"
ZIP = ROOT / "12_build_outputs" / "y2-v57-focus-proof-guard.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v57-focus-proof-guard.zip.sha256.txt"
REPORT_JSON = "y2-v57-focus-proof-guard.json"
REPORT_MD = "y2-v57-focus-proof-guard.md"
BUILD_TIMESTAMP_UTC = "2026-07-17T05:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 17, 5, 0, 0)
CPIO_MTIME = 1784264400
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
    text = normalized_text(V56_ROUTE)
    text = replace_once(
        text,
        'BUILD="y2-v56-bootclasspath-bounded-route"',
        'BUILD="y2-v57-focus-proof-guard"',
        "route build",
    )
    text = replace_once(
        text,
        'DATA_ROOT="/data/local/tmp/Y2_V56_DEBUG"',
        'DATA_ROOT="/data/local/tmp/Y2_V57_DEBUG"',
        "route data root",
    )
    text = replace_once(
        text,
        "BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null | cut -c1-8)",
        "BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)",
        "route boot id",
    )
    text = text.replace("Y2 V56", "Y2 V57")
    text = text.replace("Y2_V56_DEBUG", "Y2_V57_DEBUG")
    text = text.replace("y2_v56_", "y2_v57_")
    text = replace_once(
        text,
        'INHERITED_V55_ROOT="/data/local/tmp/Y2_V55_DEBUG"',
        'INHERITED_V56_ROOT="/data/local/tmp/Y2_V56_DEBUG"\n'
        'INHERITED_V55_ROOT="/data/local/tmp/Y2_V55_DEBUG"',
        "route inherited V56 root",
    )

    text = replace_once(
        text,
        'logcat -v threadtime -f "$OUT/20-logcat-live.txt" >/dev/null 2>&1 &\n'
        "LOGCAT_PID=$!\n"
        'getevent -lt > "$OUT/21-input-events-live.txt" 2>&1 &\n'
        "INPUT_PID=$!",
        'logcat -v threadtime -f "$OUT/20-logcat-live.txt" >/dev/null 2>&1 &\n'
        "LOGCAT_PID=$!\n"
        'getevent -lt > "$OUT/21-input-events-live.txt" 2>&1 &\n'
        "INPUT_PID=$!\n"
        'logcat -b events -v threadtime -f "$OUT/23-activity-events-live.txt" '
        ">/dev/null 2>&1 &\n"
        "EVENTS_PID=$!",
        "route live captures",
    )
    text = replace_once(
        text,
        '            small:20-logcat-live.txt|small:21-input-events-live.txt|small:33-dmesg.txt)',
        '            small:20-logcat-live.txt|small:21-input-events-live.txt|'
        'small:23-activity-events-live.txt|small:33-dmesg.txt)',
        "route growing-file exclusions",
    )
    text = replace_once(
        text,
        '    kill "$INPUT_PID" >/dev/null 2>&1\n'
        '    kill "$LOGCAT_PID" >/dev/null 2>&1\n'
        '    wait "$INPUT_PID" >/dev/null 2>&1\n'
        '    wait "$LOGCAT_PID" >/dev/null 2>&1',
        '    kill "$INPUT_PID" >/dev/null 2>&1\n'
        '    kill "$LOGCAT_PID" >/dev/null 2>&1\n'
        '    kill "$EVENTS_PID" >/dev/null 2>&1\n'
        '    wait "$INPUT_PID" >/dev/null 2>&1\n'
        '    wait "$LOGCAT_PID" >/dev/null 2>&1\n'
        '    wait "$EVENTS_PID" >/dev/null 2>&1',
        "route live-capture shutdown",
    )
    text = replace_once(
        text,
        '        "$DATA_ROOT"/guard-*.txt \\\n'
        '        "$DATA_ROOT"/early-latest.txt \\\n',
        '        "$DATA_ROOT"/guard-*.txt \\\n'
        '        "$DATA_ROOT"/route-dispatched-*.txt \\\n'
        '        "$DATA_ROOT"/early-latest.txt \\\n'
        '        "$INHERITED_V56_ROOT"/guard-*.txt \\\n'
        '        "$INHERITED_V56_ROOT"/usb-*.txt \\\n',
        "route support evidence",
    )
    text = replace_once(
        text,
        '        head -n 12 /proc/meminfo 2>/dev/null',
        '        cat /proc/meminfo 2>/dev/null',
        "route memory snapshot",
    )
    text = replace_once(
        text,
        '} > "$OUT/06-bootclasspath-command-audit.txt"\n\n',
        '} > "$OUT/06-bootclasspath-command-audit.txt"\n'
        "{\n"
        '    echo "Recovery command availability audit"\n'
        "    for TOOL in head cut expr grep cat dumpsys am logcat getevent ps sleep; do\n"
        '        if command -v "$TOOL" >/dev/null 2>&1; then\n'
        '            echo "tool=$TOOL available=yes path=$(command -v "$TOOL" 2>/dev/null)"\n'
        "        else\n"
        '            echo "tool=$TOOL available=no"\n'
        "        fi\n"
        "    done\n"
        '} > "$OUT/06-recovery-tool-availability.txt" 2>&1\n\n',
        "route tool audit",
    )
    text = replace_once(
        text,
        "capture_filtered_logcat() {",
        "foreground_snapshot() {\n"
        '    dumpsys activity activities 2>/dev/null | grep -E '
        '"mResumedActivity|mFocusedActivity"\n'
        '    dumpsys window windows 2>/dev/null | grep -E '
        '"mCurrentFocus|mFocusedApp"\n'
        "}\n\n"
        "capture_filtered_logcat() {",
        "route foreground helper",
    )
    text = replace_once(
        text,
        "} >> \"$OUT/08-route-dispatch.txt\"\n"
        "copy_all_storage small\n\n"
        "capture_full_snapshot post-dispatch\n"
        "ROCKBOX_FOREGROUND=0",
        "} >> \"$OUT/08-route-dispatch.txt\"\n"
        'DISPATCH_SIGNAL="$DATA_ROOT/route-dispatched-$BOOT_ID-$ROUTE.txt"\n'
        "{\n"
        '    echo "build=$BUILD"\n'
        '    echo "route=$ROUTE"\n'
        '    echo "session=$SESSION"\n'
        '    echo "boot_id=$BOOT_ID"\n'
        '    echo "dispatch_phase=$DISPATCH_PHASE"\n'
        '    echo "broadcast_output_validated=yes"\n'
        '    echo "created_date=$(date 2>/dev/null)"\n'
        '    echo "created_uptime=$(cat /proc/uptime 2>/dev/null)"\n'
        '} > "$DISPATCH_SIGNAL"\n'
        'chmod 0644 "$DISPATCH_SIGNAL"\n'
        'echo "dispatch_signal=$DISPATCH_SIGNAL" >> "$OUT/08-route-dispatch.txt"\n\n'
        "ROCKBOX_FOREGROUND=0",
        "route dispatch signal and immediate monitoring",
    )

    loop_start = text.index('while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]; do\n')
    loop_end_marker = (
        '\n{\n'
        '    echo "outcome=completed-window"\n'
        '    echo "rockbox_foreground=$ROCKBOX_FOREGROUND"'
    )
    loop_end = text.index(loop_end_marker, loop_start)
    new_loop = r'''while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]; do
    CURRENT_FOCUS=$(foreground_snapshot)
    {
        echo "elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
        echo "$CURRENT_FOCUS"
    } >> "$OUT/09-route-outcome-timeline.txt"
    if echo "$CURRENT_FOCUS" | grep -F "org.rockbox" | grep -F "RockboxActivity" >/dev/null 2>&1; then
        if [ "$ROCKBOX_FOREGROUND" -eq 0 ]; then
            ROCKBOX_FOREGROUND=1
            FIRST_FOREGROUND_ELAPSED="$ELAPSED"
            echo "event=rockbox-first-foreground elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)" >> "$OUT/09-route-outcome-timeline.txt"
            capture_full_snapshot rockbox-first-foreground
            copy_all_storage small
        fi
    fi

    SHOULD_SAMPLE=0
    if [ "$ELAPSED" -le 30 ]; then
        SHOULD_SAMPLE=1
    else
        REMAINDER=$((ELAPSED % 5))
        if [ "$REMAINDER" -eq 0 ]; then
            SHOULD_SAMPLE=1
        fi
    fi
    if [ "$SHOULD_SAMPLE" -eq 1 ]; then
        capture_state_sample "$ELAPSED"
    fi

    case "$ELAPSED" in
        5|10|15|30|60|120|180|300)
            capture_app_markers
            capture_support_logs
            capture_full_snapshot "elapsed-$ELAPSED"
            case "$ELAPSED" in
                15|60|180|300) copy_all_storage full ;;
                *) copy_all_storage small ;;
            esac
            ;;
    esac
    ELAPSED=$((ELAPSED + 1))
    sleep 1
done
'''
    text = text[:loop_start] + new_loop + text[loop_end:]

    unsupported_invocations = (
        "| head",
        "\nhead ",
        " head -",
        "| cut",
        "\ncut ",
        " cut -",
        "$(expr",
        "\nexpr ",
    )
    if any(token in text for token in unsupported_invocations):
        raise RuntimeError("V57 route still contains an unsupported command")
    if "y2-v56-bootclasspath-bounded-route" in text or "Y2 V56" in text:
        raise RuntimeError("V57 route still contains a V56 build identity")
    return text


def transform_early() -> str:
    text = normalized_text(V56_EARLY)
    text = replace_once(
        text,
        'BUILD="y2-v56-bootclasspath-bounded-route"',
        'BUILD="y2-v57-focus-proof-guard"',
        "early build",
    )
    text = replace_once(
        text,
        'DATA_ROOT="/data/local/tmp/Y2_V56_DEBUG"',
        'DATA_ROOT="/data/local/tmp/Y2_V57_DEBUG"',
        "early data root",
    )
    text = replace_once(
        text,
        "BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null | cut -c1-8)",
        "BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)",
        "early boot id",
    )
    text = text.replace("Y2 V56", "Y2 V57")
    text = text.replace("Y2_V56_DEBUG", "Y2_V57_DEBUG")
    text = text.replace("y2_v56_", "y2_v57_")
    text = replace_once(
        text,
        'cat /proc/$$/environ > "$OUT/04-environment.bin" 2>/dev/null\n'
        'touch "$OUT/05-early-timeline.txt" "$OUT/06-early-copy-events.txt"',
        'cat /proc/$$/environ > "$OUT/04-environment.bin" 2>/dev/null\n'
        "{\n"
        '    echo "Recovery command availability audit"\n'
        "    for TOOL in head cut expr grep cat dumpsys am logcat getevent ps sleep; do\n"
        '        if command -v "$TOOL" >/dev/null 2>&1; then\n'
        '            echo "tool=$TOOL available=yes path=$(command -v "$TOOL" 2>/dev/null)"\n'
        "        else\n"
        '            echo "tool=$TOOL available=no"\n'
        "        fi\n"
        "    done\n"
        '} > "$OUT/04-recovery-tool-availability.txt" 2>&1\n'
        'touch "$OUT/05-early-timeline.txt" "$OUT/06-early-copy-events.txt"',
        "early tool audit",
    )
    text = replace_once(
        text,
        'logcat -v threadtime -f "$OUT/20-logcat-early-live.txt" >/dev/null 2>&1 &\n'
        "LOGCAT_PID=$!\n"
        'getevent -lt > "$OUT/21-input-events-early-live.txt" 2>&1 &\n'
        "INPUT_PID=$!",
        'logcat -v threadtime -f "$OUT/20-logcat-early-live.txt" >/dev/null 2>&1 &\n'
        "LOGCAT_PID=$!\n"
        'getevent -lt > "$OUT/21-input-events-early-live.txt" 2>&1 &\n'
        "INPUT_PID=$!\n"
        'logcat -b events -v threadtime -f "$OUT/22-activity-events-early-live.txt" '
        ">/dev/null 2>&1 &\n"
        "EVENTS_PID=$!",
        "early live captures",
    )
    text = replace_once(
        text,
        '            small:20-logcat-early-live.txt|small:21-input-events-early-live.txt)',
        '            small:20-logcat-early-live.txt|small:21-input-events-early-live.txt|'
        'small:22-activity-events-early-live.txt)',
        "early growing-file exclusions",
    )
    text = replace_once(
        text,
        '    for SUPPORT in "$DATA_ROOT"/guard-*.txt; do',
        '    for SUPPORT in "$DATA_ROOT"/guard-*.txt '
        '"$DATA_ROOT"/route-dispatched-*.txt; do',
        "early support evidence",
    )
    text = replace_once(
        text,
        '            dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -n 8\n'
        '            echo "--- memory ---"\n'
        "            head -n 12 /proc/meminfo 2>/dev/null",
        '            dumpsys activity activities 2>/dev/null | grep -E '
        '"mResumedActivity|mFocusedActivity"\n'
        '            dumpsys window windows 2>/dev/null | grep -E '
        '"mCurrentFocus|mFocusedApp"\n'
        '            echo "--- memory ---"\n'
        "            cat /proc/meminfo 2>/dev/null",
        "early focus and memory",
    )
    text = replace_once(
        text,
        'kill "$INPUT_PID" >/dev/null 2>&1\n'
        'kill "$LOGCAT_PID" >/dev/null 2>&1\n'
        'wait "$INPUT_PID" >/dev/null 2>&1\n'
        'wait "$LOGCAT_PID" >/dev/null 2>&1',
        'kill "$INPUT_PID" >/dev/null 2>&1\n'
        'kill "$LOGCAT_PID" >/dev/null 2>&1\n'
        'kill "$EVENTS_PID" >/dev/null 2>&1\n'
        'wait "$INPUT_PID" >/dev/null 2>&1\n'
        'wait "$LOGCAT_PID" >/dev/null 2>&1\n'
        'wait "$EVENTS_PID" >/dev/null 2>&1',
        "early live-capture shutdown",
    )
    unsupported_invocations = (
        "| head",
        "\nhead ",
        " head -",
        "| cut",
        "\ncut ",
        " cut -",
        "$(expr",
        "\nexpr ",
    )
    if any(token in text for token in unsupported_invocations):
        raise RuntimeError("V57 early logger still contains an unsupported command")
    if "V56" in text or "v56" in text:
        raise RuntimeError("V57 early logger still contains a V56 identity")
    return text


def script_payloads() -> dict[str, bytes]:
    return {
        "sbin/y2v36route.sh": script_bytes(transform_route()),
        "sbin/y2v40routeguard.sh": script_bytes(normalized_text(V57_GUARD)),
        "sbin/y2v54earlydiag.sh": script_bytes(transform_early()),
    }


def verify_sources() -> None:
    expected = (V56_ZIP, V56_ROUTE, V56_EARLY, V57_GUARD)
    missing = [str(path) for path in expected if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V57 inputs: " + ", ".join(missing))
    actual_v56 = sha256(V56_ZIP)
    if actual_v56 != V56_ZIP_SHA256:
        raise RuntimeError(f"V56 ZIP drifted: {actual_v56} != {V56_ZIP_SHA256}")
    with zipfile.ZipFile(V56_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V56 base ZIP failed CRC verification")
        missing_members = [name for name in FILES if name not in archive.namelist()]
        if missing_members:
            raise RuntimeError(
                "V56 base ZIP is missing firmware members: "
                + ", ".join(missing_members)
            )
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V56_RECOVERY_SHA256:
        raise RuntimeError(
            f"V56 recovery drifted: {recovery_hash} != {V56_RECOVERY_SHA256}"
        )
    script_payloads()


def compose_from_v56() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V56_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V56_RECOVERY_SHA256:
        raise RuntimeError("Composed V56 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    parser = v56.v55.v54.v53.v52.v40.v39_builder
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V56 recovery CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}

    payloads = script_payloads()
    script_changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map:
            raise RuntimeError(f"V56 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        if before_script == after_script:
            raise RuntimeError(f"V57 script is unchanged from V56: {name}")
        entry_map[name]["data"] = after_script
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME
        script_changes[name] = {
            "before_sha256": sha256_bytes(before_script),
            "after_sha256": sha256_bytes(after_script),
            "size": len(after_script),
        }

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V57 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, payload in payloads.items():
        if final_entries[name]["data"] != payload:
            raise RuntimeError(f"V57 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V57 recovery kernel or MediaTek ramdisk label changed")

    return {
        "image": "recovery.img",
        "changed_cpio_entries": sorted(payloads),
        "mtk_label": label,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
        "partition_limit": PARTITION_SIZE,
        "scripts": script_changes,
    }


def write_reports(recovery_patch: dict[str, object]) -> dict[str, object]:
    with zipfile.ZipFile(V56_ZIP) as archive:
        v56_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v56_sha256": v56_hashes[name],
            "matches_v56": output_hash == v56_hashes[name],
        }

    manifest = {
        "build": "y2-v57-focus-proof-guard",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "physical_basis": {
            "v56_stock_gate": "passed",
            "v56_route_dispatch": "passed and output-validated",
            "v56_rockbox_visible": (
                "RockboxActivity resumed, gained focus, and was reported displayed"
            ),
            "v56_failure": (
                "stock SplashActivity started MainActivity 499 ms after Rockbox was "
                "reported displayed; Rockbox was paused but remained healthy"
            ),
            "v56_guard_failure": (
                "unsupported head made focus snapshots empty, shorthand-only matching "
                "did not accept the expanded component, and one-second cadence could "
                "miss the 0.68-second focus window"
            ),
            "v56_sd_evidence": (
                "36 files, 4,663,114 bytes, 36/36 source-to-copy SHA-256 matches"
            ),
        },
        "correction": (
            "Replace the same three recovery scripts. Publish a current-boot signal "
            "after an output-validated route broadcast, then perform a bounded rapid "
            "Activity/Window Manager foreground proof sweep. Match package and class "
            "independently, record proof before process-only stock cleanup, remove "
            "head/cut/expr dependencies, begin outcome sampling before heavy snapshots, "
            "and add events-buffer and tool-availability evidence."
        ),
        "unchanged": (
            "All V56 firmware members except recovery.img; within recovery, kernel, "
            "MediaTek label, init files, USB guard, and every CPIO entry except the "
            "route, foreground guard, and early diagnostic scripts."
        ),
        "diagnostics": {
            "internal": "/data/local/tmp/Y2_V57_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V57_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V57_DEBUG/<session>/",
            ],
            "route_window_seconds": 300,
            "early_window_seconds": 600,
            "new": [
                "current-boot route-dispatch signal",
                "bounded foreground proof probes",
                "proof-before-cleanup and stock-process action log",
                "Activity Manager events buffer",
                "recovery command availability",
                "immediate lightweight outcome sampling",
            ],
        },
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "Restore/pass official stock, flash complete V57, pass the full no-key "
            "stock gate, then perform one disconnected Volume Down boot. Stop at the "
            "first failure and preserve V57 plus inherited evidence."
        ),
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V57 Current-Boot Focus-Proof Guard",
                "",
                "V57 is exact V56 except for three scripts inside recovery.img.",
                "It proves the selected activity foreground around the validated route",
                "dispatch before exact process-only stock cleanup, removes unsupported",
                "recovery tools, and adds bounded foreground/events diagnostics.",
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
    compose_from_v56()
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
                    if not item["matches_v56"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
