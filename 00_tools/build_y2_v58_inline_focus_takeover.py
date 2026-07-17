#!/usr/bin/env python3
"""Build V58 as an inline foreground-proof takeover over exact V57."""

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


v57 = load_module(
    "v57_builder_base",
    ROOT / "00_tools" / "build_y2_v57_focus_proof_guard.py",
)
boot_tools = v57.boot_tools
FILES = v57.FILES
OFFICIAL = v57.OFFICIAL

V57_ZIP = ROOT / "12_build_outputs" / "y2-v57-focus-proof-guard.zip"
V57_ZIP_SHA256 = "BFCB33BB733A618278F8CC9CC16FEEB72EADE9A74E608E2EE7DBEAB6C694593A"
V57_RECOVERY_SHA256 = "3229F3B9F1BE822DFE0FB578C054288C382AFA0382688B6B3338D4EA58296DE2"

OUT = ROOT / "12_build_outputs" / "y2-v58-inline-focus-takeover"
ZIP = ROOT / "12_build_outputs" / "y2-v58-inline-focus-takeover.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v58-inline-focus-takeover.zip.sha256.txt"
REPORT_JSON = "y2-v58-inline-focus-takeover.json"
REPORT_MD = "y2-v58-inline-focus-takeover.md"
BUILD_TIMESTAMP_UTC = "2026-07-17T06:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 17, 6, 0, 0)
CPIO_MTIME = 1784268000
PARTITION_SIZE = 16 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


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
    text = v57.transform_route()
    text = replace_once(
        text,
        'BUILD="y2-v57-focus-proof-guard"',
        'BUILD="y2-v58-inline-focus-takeover"',
        "route build identity",
    )
    text = replace_once(
        text,
        'DATA_ROOT="/data/local/tmp/Y2_V57_DEBUG"',
        'DATA_ROOT="/data/local/tmp/Y2_V58_DEBUG"',
        "route data root",
    )
    text = replace_once(
        text,
        'INHERITED_V56_ROOT="/data/local/tmp/Y2_V56_DEBUG"',
        'INHERITED_V57_ROOT="/data/local/tmp/Y2_V57_DEBUG"\n'
        'INHERITED_V56_ROOT="/data/local/tmp/Y2_V56_DEBUG"',
        "route inherited V57 root",
    )
    text = text.replace("Y2 V57", "Y2 V58")
    text = text.replace("Y2_V57_DEBUG/$SESSION", "Y2_V58_DEBUG/$SESSION")
    text = text.replace('y2_v57_"$ROUTE', 'y2_v58_"$ROUTE')

    target_config = r'''CANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"

STOCK_PACKAGE="com.innioasis.y2"
case "$ROUTE" in
    rockbox)
        TARGET_PACKAGE="org.rockbox"
        TARGET_CLASS="RockboxActivity"
        TARGET_COMPONENT="org.rockbox/.RockboxActivity"
        ;;
    settings)
        TARGET_PACKAGE="org.rockbox"
        TARGET_CLASS="Y2BootSettingsActivity"
        TARGET_COMPONENT="org.rockbox/.Y2BootSettingsActivity"
        ;;
    *)
        TARGET_PACKAGE=""
        TARGET_CLASS=""
        TARGET_COMPONENT=""
        ;;
esac'''
    canonical_line = next(
        line
        for line in text.splitlines()
        if line.startswith('CANONICAL_BOOTCLASSPATH="')
    )
    text = replace_once(
        text,
        canonical_line,
        target_config,
        "route target configuration",
    )

    foreground_helper = r'''foreground_snapshot() {
    dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity"
    dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp"
}'''
    inline_helpers = foreground_helper + r'''

snapshot_has_target() {
    if [ -z "$TARGET_PACKAGE" ] || [ -z "$TARGET_CLASS" ]; then
        return 1
    fi
    echo "$1" | grep -F "$TARGET_PACKAGE" | grep -F "$TARGET_CLASS" >/dev/null 2>&1
}

stock_process_snapshot() {
    ps 2>/dev/null | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                echo "$USER $PID $PPID $VSIZE $RSS $WCHAN $PC $STATE $NAME $REST"
                ;;
        esac
    done
}

log_inline() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$INLINE_LOG"
    chmod 0644 "$INLINE_LOG"
}

kill_stock_processes_inline() {
    STOCK_ROWS=$(stock_process_snapshot)
    if [ -z "$STOCK_ROWS" ]; then
        log_inline "inline=stock-cleanup action=no-exact-stock-process-present"
        return
    fi
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) inline=stock-processes-before-cleanup"
        echo "$STOCK_ROWS"
    } >> "$INLINE_LOG"
    ps 2>/dev/null | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                log_inline "inline=stock-cleanup target_foreground=proved process=$NAME pid=$PID action=kill-exact-process"
                kill -9 "$PID" >> "$INLINE_LOG" 2>&1
                RESULT=$?
                log_inline "inline=stock-cleanup process=$NAME pid=$PID action=kill-result result=$RESULT"
                ;;
        esac
    done
}'''
    text = replace_once(
        text,
        foreground_helper,
        inline_helpers,
        "route inline takeover helpers",
    )

    text = replace_once(
        text,
        '        "$DATA_ROOT"/route-dispatched-*.txt \\\n'
        '        "$DATA_ROOT"/early-latest.txt \\\n'
        '        "$INHERITED_V56_ROOT"/guard-*.txt \\\n',
        '        "$DATA_ROOT"/route-dispatched-*.txt \\\n'
        '        "$DATA_ROOT"/inline-takeover-*.txt \\\n'
        '        "$DATA_ROOT"/early-latest.txt \\\n'
        '        "$INHERITED_V57_ROOT"/guard-*.txt \\\n'
        '        "$INHERITED_V57_ROOT"/route-dispatched-*.txt \\\n'
        '        "$INHERITED_V57_ROOT"/inline-takeover-*.txt \\\n'
        '        "$INHERITED_V57_ROOT"/usb-*.txt \\\n'
        '        "$INHERITED_V56_ROOT"/guard-*.txt \\\n',
        "route support evidence",
    )

    signal_tail = (
        'chmod 0644 "$DISPATCH_SIGNAL"\n'
        'echo "dispatch_signal=$DISPATCH_SIGNAL" >> "$OUT/08-route-dispatch.txt"\n\n'
        "ROCKBOX_FOREGROUND=0"
    )
    inline_start = (
        'chmod 0644 "$DISPATCH_SIGNAL"\n'
        'echo "dispatch_signal=$DISPATCH_SIGNAL" >> "$OUT/08-route-dispatch.txt"\n'
        'INLINE_LOG="$DATA_ROOT/inline-takeover-$BOOT_ID-$ROUTE.txt"\n'
        "{\n"
        '    echo "build=$BUILD"\n'
        '    echo "route=$ROUTE"\n'
        '    echo "session=$SESSION"\n'
        '    echo "boot_id=$BOOT_ID"\n'
        '    echo "dispatch_signal=$DISPATCH_SIGNAL"\n'
        '    echo "target_package=$TARGET_PACKAGE"\n'
        '    echo "target_class=$TARGET_CLASS"\n'
        '    echo "target_component=$TARGET_COMPONENT"\n'
        '    echo "stock_package=$STOCK_PACKAGE"\n'
        '    echo "policy=validated-current-boot-dispatch-plus-same-snapshot-target-proof"\n'
        '    echo "started_date=$(date 2>/dev/null)"\n'
        '    echo "started_uptime=$(cat /proc/uptime 2>/dev/null)"\n'
        '} > "$INLINE_LOG"\n'
        'chmod 0644 "$INLINE_LOG"\n'
        'echo "inline_takeover_log=$INLINE_LOG" >> "$OUT/08-route-dispatch.txt"\n\n'
        "TARGET_FOREGROUND=0"
    )
    text = replace_once(
        text,
        signal_tail,
        inline_start,
        "route inline log start",
    )
    text = text.replace("ROCKBOX_FOREGROUND", "TARGET_FOREGROUND")
    text = text.replace("FIRST_FOREGROUND_ELAPSED", "FIRST_TARGET_FOREGROUND_ELAPSED")
    text = text.replace("rockbox_foreground", "target_foreground")
    text = text.replace("first_foreground_elapsed", "first_target_foreground_elapsed")

    old_foreground_branch = r'''    if echo "$CURRENT_FOCUS" | grep -F "org.rockbox" | grep -F "RockboxActivity" >/dev/null 2>&1; then
        if [ "$TARGET_FOREGROUND" -eq 0 ]; then
            TARGET_FOREGROUND=1
            FIRST_TARGET_FOREGROUND_ELAPSED="$ELAPSED"
            echo "event=rockbox-first-foreground elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)" >> "$OUT/09-route-outcome-timeline.txt"
            capture_full_snapshot rockbox-first-foreground
            copy_all_storage small
        fi
    fi'''
    new_foreground_branch = r'''    if snapshot_has_target "$CURRENT_FOCUS"; then
        if [ "$TARGET_FOREGROUND" -eq 0 ]; then
            TARGET_FOREGROUND=1
            FIRST_TARGET_FOREGROUND_ELAPSED="$ELAPSED"
            {
                echo "event=target-first-foreground elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
                echo "target_package=$TARGET_PACKAGE target_class=$TARGET_CLASS target_component=$TARGET_COMPONENT"
            } >> "$OUT/09-route-outcome-timeline.txt"
            {
                echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) inline=target-foreground-proved elapsed=$ELAPSED action=exact-stock-process-cleanup-before-heavy-capture"
                echo "--- foreground proof ---"
                echo "$CURRENT_FOCUS"
            } >> "$INLINE_LOG"
            kill_stock_processes_inline
            INLINE_AM_RESULT="$OUT/.inline-am-$ROUTE.txt"
            am start -n "$TARGET_COMPONENT" > "$INLINE_AM_RESULT" 2>&1
            INLINE_RESULT=$?
            INLINE_HAS_START=0
            if grep -E "Starting:|Warning: Activity not started" "$INLINE_AM_RESULT" >/dev/null 2>&1; then
                INLINE_HAS_START=1
            fi
            {
                echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) inline=target-reassert result=$INLINE_RESULT has_start_output=$INLINE_HAS_START component=$TARGET_COMPONENT"
                cat "$INLINE_AM_RESULT"
                echo "--- post-action foreground ---"
                foreground_snapshot
                echo "--- post-action exact stock processes ---"
                stock_process_snapshot
            } >> "$INLINE_LOG"
            rm -f "$INLINE_AM_RESULT"
            chmod 0644 "$INLINE_LOG"
            capture_full_snapshot target-first-foreground-after-inline-takeover
            copy_all_storage small
        fi
    fi'''
    text = replace_once(
        text,
        old_foreground_branch,
        new_foreground_branch,
        "route inline foreground action",
    )

    if "y2-v57-focus-proof-guard" in text:
        raise RuntimeError("V58 route retained the V57 build identity")
    if "/Y2_V57_DEBUG/$SESSION" in text or 'y2_v57_"$ROUTE' in text:
        raise RuntimeError("V58 route retained a V57 current-output path")
    if "force-stop" in text:
        raise RuntimeError("V58 route must not force-stop packages")
    return text


def transform_guard() -> str:
    text = v57.script_payloads()["sbin/y2v40routeguard.sh"].decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-v57-focus-proof-guard"',
        'BUILD="y2-v58-inline-focus-takeover"',
        "guard build identity",
    )
    text = replace_once(
        text,
        'DATA_ROOT="/data/local/tmp/Y2_V57_DEBUG"',
        'DATA_ROOT="/data/local/tmp/Y2_V58_DEBUG"',
        "guard data root",
    )
    text = replace_once(
        text,
        'DISPATCH_SIGNAL="$DATA_ROOT/route-dispatched-$BOOT_ID-$ROUTE.txt"',
        'DISPATCH_SIGNAL="$DATA_ROOT/route-dispatched-$BOOT_ID-$ROUTE.txt"\n'
        'INLINE_LOG="$DATA_ROOT/inline-takeover-$BOOT_ID-$ROUTE.txt"',
        "guard inline log reference",
    )
    text = replace_once(
        text,
        'cat "$DISPATCH_SIGNAL" >> "$LOG" 2>/dev/null\n',
        'cat "$DISPATCH_SIGNAL" >> "$LOG" 2>/dev/null\n'
        'if [ -f "$INLINE_LOG" ]; then\n'
        '    echo "--- inline takeover evidence at guard signal confirmation ---" >> "$LOG"\n'
        '    cat "$INLINE_LOG" >> "$LOG" 2>/dev/null\n'
        "fi\n",
        "guard inline evidence",
    )
    if "y2-v57-focus-proof-guard" in text or "Y2_V57_DEBUG" in text:
        raise RuntimeError("V58 guard retained a V57 current identity")
    return text


def transform_early() -> str:
    text = v57.transform_early()
    text = replace_once(
        text,
        'BUILD="y2-v57-focus-proof-guard"',
        'BUILD="y2-v58-inline-focus-takeover"',
        "early build identity",
    )
    text = replace_once(
        text,
        'DATA_ROOT="/data/local/tmp/Y2_V57_DEBUG"',
        'DATA_ROOT="/data/local/tmp/Y2_V58_DEBUG"',
        "early data root",
    )
    text = text.replace("Y2 V57", "Y2 V58")
    text = text.replace("Y2_V57_DEBUG/$SESSION", "Y2_V58_DEBUG/$SESSION")
    text = text.replace('y2_v57_"$ROUTE', 'y2_v58_"$ROUTE')
    text = replace_once(
        text,
        'for SUPPORT in "$DATA_ROOT"/guard-*.txt '
        '"$DATA_ROOT"/route-dispatched-*.txt; do',
        'for SUPPORT in "$DATA_ROOT"/guard-*.txt '
        '"$DATA_ROOT"/route-dispatched-*.txt '
        '"$DATA_ROOT"/inline-takeover-*.txt; do',
        "early inline support evidence",
    )
    if "y2-v57-focus-proof-guard" in text:
        raise RuntimeError("V58 early logger retained the V57 build identity")
    return text


def script_payloads() -> dict[str, bytes]:
    return {
        "sbin/y2v36route.sh": script_bytes(transform_route()),
        "sbin/y2v40routeguard.sh": script_bytes(transform_guard()),
        "sbin/y2v54earlydiag.sh": script_bytes(transform_early()),
    }


def verify_sources() -> None:
    if not V57_ZIP.is_file():
        raise FileNotFoundError(f"Missing exact V57 base: {V57_ZIP}")
    actual = sha256(V57_ZIP)
    if actual != V57_ZIP_SHA256:
        raise RuntimeError(f"V57 ZIP drifted: {actual} != {V57_ZIP_SHA256}")
    with zipfile.ZipFile(V57_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V57 base ZIP failed CRC verification")
        missing = [name for name in FILES if name not in archive.namelist()]
        if missing:
            raise RuntimeError("V57 base ZIP is missing: " + ", ".join(missing))
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V57_RECOVERY_SHA256:
        raise RuntimeError(
            f"V57 recovery drifted: {recovery_hash} != {V57_RECOVERY_SHA256}"
        )
    script_payloads()


def compose_from_v57() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V57_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V57_RECOVERY_SHA256:
        raise RuntimeError("Composed V57 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    parser = v57.v56.v55.v54.v53.v52.v40.v39_builder
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V57 recovery CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}
    v57_payloads = v57.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map:
            raise RuntimeError(f"V57 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        if before_script != v57_payloads[name]:
            raise RuntimeError(f"Embedded V57 script drifted: {name}")
        if before_script == after_script:
            raise RuntimeError(f"V58 script is unchanged from V57: {name}")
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
        raise RuntimeError("V58 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, payload in payloads.items():
        if final_entries[name]["data"] != payload:
            raise RuntimeError(f"V58 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V58 recovery kernel or MediaTek ramdisk label changed")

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
    with zipfile.ZipFile(V57_ZIP) as archive:
        v57_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v57_sha256": v57_hashes[name],
            "matches_v57": output_hash == v57_hashes[name],
        }

    manifest = {
        "build": "y2-v58-inline-focus-takeover",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "physical_basis": {
            "v57_stock_gate": "passed",
            "v57_route_dispatch": "passed and output-validated",
            "v57_inline_foreground_proof": (
                "route process proved Rockbox focused at uptime 19.43 seconds"
            ),
            "v57_race": (
                "stock requested MainActivity 586 ms after RockboxActivity creation; "
                "Rockbox resumed for 91 ms before pause"
            ),
            "v57_guard_miss": (
                "separate guard noticed the signal about 620 ms after creation and "
                "then sampled only stock"
            ),
            "v57_sd_evidence": (
                "48 files, 54,352,390 bytes, 48/48 source-to-copy SHA-256 matches"
            ),
        },
        "correction": (
            "At the route process's existing immediate selected-target foreground proof, "
            "record proof and exact stock process rows, kill only exact "
            "com.innioasis.y2 process names, reassert the selected target, and only then "
            "perform heavy diagnostics. No target proof means no stock cleanup."
        ),
        "unchanged": (
            "All V57 firmware members except recovery.img; within recovery, kernel, "
            "MediaTek label, init files, USB guard, and every CPIO entry except the "
            "route, foreground guard, and early diagnostic scripts."
        ),
        "diagnostics": {
            "internal": "/data/local/tmp/Y2_V58_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V58_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V58_DEBUG/<session>/",
            ],
            "route_window_seconds": 300,
            "early_window_seconds": 600,
            "retained": [
                "validated current-boot dispatch signal",
                "rapid Activity and Window Manager foreground proof",
                "separate foreground guard and target reassertion",
                "full logcat and Activity Manager events buffer",
                "process, package, power, display, storage, dmesg, and memory snapshots",
                "bounded full-copy checkpoints and explicit completion records",
            ],
            "new": [
                "dedicated inline-takeover proof and action record",
                "exact pre/post stock process rows and per-PID kill result",
                "inline target-reassert command output",
                "V57 inherited guard, dispatch, and inline evidence collection",
            ],
        },
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "Restore/pass official stock, flash complete V58, pass the full no-key "
            "stock gate, then perform one disconnected Volume Down boot. Power off and "
            "preserve V58 evidence after the first result."
        ),
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V58 Inline Focus Takeover",
                "",
                "V58 is exact V57 except for three scripts inside recovery.img.",
                "It acts on exact stock process names only after the route process",
                "records same-snapshot selected-target foreground proof, then reasserts",
                "that target before any heavy capture. All V57 diagnostics remain.",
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
    compose_from_v57()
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
                    if not item["matches_v57"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
