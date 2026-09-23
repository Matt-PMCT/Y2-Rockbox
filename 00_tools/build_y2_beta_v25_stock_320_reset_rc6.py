#!/usr/bin/env python3
"""Build RC6: move complete Stock isolation ahead of Android boot completion."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RC5_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc5.py"
SPEC = importlib.util.spec_from_file_location("reset_rc5_frozen", RC5_PATH)
RC5 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(RC5)

BUILD_ID = "beta-v2.5-stock-3.2.0-reset-rc6"
BASE_PACKAGE = RC5.OUT
BASE_PACKAGE_SHA256 = "eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
ROUTE_SCRIPT = RC5.ROUTE_SCRIPT
GUARD_SCRIPT = RC5.GUARD_SCRIPT
CPIO_MTIME = 1799798400


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {text.count(old)}")
    return text.replace(old, new, 1)


def patch_route(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc5"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc6"',
        "RC6 route identity",
    )
    text = replace_once(
        text,
        'STOCK_MAIN="com.innioasis.y2/com.innioasis.y1.activity.MainActivity"\n',
        'STOCK_MAIN="com.innioasis.y2/com.innioasis.y1.activity.MainActivity"\n'
        'STOCK_UNMOUNT="com.innioasis.y2/com.innioasis.y1.receiver.UnmountSdcardReceiver"\n'
        'STOCK_STATEBAR="com.innioasis.y2/com.innioasis.y1.service.StateBarService"\n',
        "RC6 seven-component Stock inventory",
    )

    old_wait = '''# Stock 3.2 may reset framework service classes and reconcile system packages
# during its first boot.  Do not dispatch into that moving lifecycle.  This
# wait is bounded; the independent presentation guard owns the visible global
# fail-open if Android never publishes real boot completion.
BOOT_COMPLETE_TICKS=0
while [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ] \\
        && [ "$BOOT_COMPLETE_TICKS" -lt 75 ]; do
    pause_one_second
    BOOT_COMPLETE_TICKS=$((BOOT_COMPLETE_TICKS + 1))
done
echo "boot_complete=$(getprop sys.boot_completed 2>/dev/null) wait_ticks=$BOOT_COMPLETE_TICKS uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
'''

    early = '''# Cleanup commands normally complete in milliseconds. Wait directly while a
# three-second watchdog keeps every Package Manager / Activity Manager client
# bounded independently of the presentation guard's 45/75-second fail-opens.
bounded_cleanup_command() {
    CLEANUP_OUTPUT="$1"
    shift
    CLEANUP_TIMEOUT_MARKER="$CLEANUP_OUTPUT.timeout.$$"
    CLEANUP_COMPLETE_MARKER="$CLEANUP_OUTPUT.complete.$$"
    rm -f "$CLEANUP_TIMEOUT_MARKER" "$CLEANUP_COMPLETE_MARKER"
    "$@" > "$CLEANUP_OUTPUT" 2>&1 &
    CLEANUP_COMMAND_PID=$!
    (
        pause_one_second
        pause_one_second
        pause_one_second
        if [ ! -f "$CLEANUP_COMPLETE_MARKER" ] \\
                && kill -0 "$CLEANUP_COMMAND_PID" 2>/dev/null; then
            : > "$CLEANUP_TIMEOUT_MARKER"
            kill "$CLEANUP_COMMAND_PID" 2>/dev/null
        fi
        rm -f "$CLEANUP_COMPLETE_MARKER"
    ) &
    wait "$CLEANUP_COMMAND_PID" 2>/dev/null
    CLEANUP_COMMAND_EXIT=$?
    : > "$CLEANUP_COMPLETE_MARKER"
    if [ -f "$CLEANUP_TIMEOUT_MARKER" ]; then
        rm -f "$CLEANUP_TIMEOUT_MARKER" "$CLEANUP_COMPLETE_MARKER"
        return 124
    fi
    return "$CLEANUP_COMMAND_EXIT"
}

validate_early_isolation_boundary() {
    [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ] || return 1
    resolve_current_route || return 1
    [ "$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ] || return 1
    [ -z "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" ] || return 1
    return 0
}

# Prevent Stock's application, USB receiver and overlay service from ever
# drawing on a non-Stock route. Package Manager readiness is probed before the
# normal boot-complete wait; no Rockbox package state is changed here.
if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then
    EARLY_PM_READY=0
    EARLY_PM_ATTEMPT=0
    while [ "$EARLY_PM_ATTEMPT" -lt 30 ]; do
        if ! validate_early_isolation_boundary; then
            echo "result=early-isolation-boundary-failed phase=pm-ready attempt=$EARLY_PM_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
            chmod 0644 "$LOG"
            export_log
            exit 0
        fi
        EARLY_PM_RESULT="$DATA_ROOT/.rc6-early-pm-$BOOT_ID-$$.txt"
        bounded_command "$EARLY_PM_RESULT" pm path "$STOCK_PACKAGE"
        EARLY_PM_EXIT=$?
        if [ "$EARLY_PM_EXIT" -eq 0 ] \\
                && grep -F "package:" "$EARLY_PM_RESULT" >/dev/null 2>&1; then
            EARLY_PM_READY=1
        fi
        echo "early_pm_ready attempt=$EARLY_PM_ATTEMPT exit=$EARLY_PM_EXIT accepted=$EARLY_PM_READY uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        cat "$EARLY_PM_RESULT" >> "$LOG"
        rm -f "$EARLY_PM_RESULT"
        [ "$EARLY_PM_READY" -eq 1 ] && break
        EARLY_PM_ATTEMPT=$((EARLY_PM_ATTEMPT + 1))
        pause_one_second
    done
    if [ "$EARLY_PM_READY" -ne 1 ]; then
        echo "result=early-stock-package-timeout attempts=$EARLY_PM_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
        exit 0
    fi

    EARLY_ISOLATION_OK=1
    echo "early_stock_isolation=begin-parallel route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    disable_early_stock_component() {
        EARLY_STEP="$1"
        EARLY_COMPONENT="$2"
        EARLY_RESULT="$DATA_ROOT/.rc6-early-disable-$BOOT_ID-$EARLY_STEP-$$.txt"
        EARLY_STATUS="$DATA_ROOT/.rc6-early-disable-$BOOT_ID-$EARLY_STEP-$$.status"
        bounded_cleanup_command "$EARLY_RESULT" pm disable "$EARLY_COMPONENT"
        echo "$?" > "$EARLY_STATUS"
    }
    disable_early_stock_component 1 "$STOCK_BOOT" & EARLY_PID_1=$!
    disable_early_stock_component 2 "$STOCK_SD" & EARLY_PID_2=$!
    disable_early_stock_component 3 "$STOCK_PLAY" & EARLY_PID_3=$!
    disable_early_stock_component 4 "$STOCK_HOME" & EARLY_PID_4=$!
    disable_early_stock_component 5 "$STOCK_MAIN" & EARLY_PID_5=$!
    disable_early_stock_component 6 "$STOCK_UNMOUNT" & EARLY_PID_6=$!
    disable_early_stock_component 7 "$STOCK_STATEBAR" & EARLY_PID_7=$!
    wait "$EARLY_PID_1" 2>/dev/null
    wait "$EARLY_PID_2" 2>/dev/null
    wait "$EARLY_PID_3" 2>/dev/null
    wait "$EARLY_PID_4" 2>/dev/null
    wait "$EARLY_PID_5" 2>/dev/null
    wait "$EARLY_PID_6" 2>/dev/null
    wait "$EARLY_PID_7" 2>/dev/null
    for EARLY_STEP in 1 2 3 4 5 6 7; do
        EARLY_RESULT="$DATA_ROOT/.rc6-early-disable-$BOOT_ID-$EARLY_STEP-$$.txt"
        EARLY_STATUS="$DATA_ROOT/.rc6-early-disable-$BOOT_ID-$EARLY_STEP-$$.status"
        EARLY_EXIT="$(cat "$EARLY_STATUS" 2>/dev/null)"
        echo "early_stock_isolation=disable-parallel step=$EARLY_STEP exit=$EARLY_EXIT" >> "$LOG"
        cat "$EARLY_RESULT" >> "$LOG"
        rm -f "$EARLY_RESULT" "$EARLY_STATUS"
        [ "$EARLY_EXIT" = "0" ] || EARLY_ISOLATION_OK=0
    done
    EARLY_RESULT="$DATA_ROOT/.rc6-early-force-stop-$BOOT_ID-$$.txt"
    bounded_cleanup_command "$EARLY_RESULT" am force-stop "$STOCK_PACKAGE"
    EARLY_FORCE_EXIT=$?
    echo "early_stock_isolation=force-stop-last package=$STOCK_PACKAGE exit=$EARLY_FORCE_EXIT" >> "$LOG"
    cat "$EARLY_RESULT" >> "$LOG"
    rm -f "$EARLY_RESULT"
    [ "$EARLY_FORCE_EXIT" -eq 0 ] || EARLY_ISOLATION_OK=0
    if [ "$EARLY_ISOLATION_OK" -ne 1 ] \\
            || ! validate_early_isolation_boundary; then
        echo "result=early-stock-isolation-failed-or-revalidation-failed route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
        exit 0
    fi
    setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"
    echo "early_stock_isolation=result-success-ack-before-boot-complete route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
fi

# Do not dispatch into Stock 3.2's moving first-boot lifecycle. This remains
# bounded; early isolation above has already prevented Stock's first draw on
# Rockbox/settings routes.
BOOT_COMPLETE_TICKS=0
while [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ] \\
        && [ "$BOOT_COMPLETE_TICKS" -lt 75 ]; do
    pause_one_second
    BOOT_COMPLETE_TICKS=$((BOOT_COMPLETE_TICKS + 1))
done
echo "boot_complete=$(getprop sys.boot_completed 2>/dev/null) wait_ticks=$BOOT_COMPLETE_TICKS uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
'''
    text = replace_once(text, old_wait, early, "RC6 early isolation insertion")

    text = replace_once(
        text,
        '        pm enable "$STOCK_MAIN" || POLICY_OK=0\n',
        '        pm enable "$STOCK_MAIN" || POLICY_OK=0\n'
        '        pm enable "$STOCK_UNMOUNT" || POLICY_OK=0\n'
        '        pm enable "$STOCK_STATEBAR" || POLICY_OK=0\n',
        "RC6 symmetric Stock enable",
    )

    late_start = text.index("# Cleanup commands normally complete in milliseconds.",
                            text.index('setprop "$DISPATCH_PROPERTY" "$BOOT_ID"'))
    late_end = text.index("\nexit 0", late_start)
    text = text[:late_start] + text[late_end:]

    forbidden = (
        "pre_reveal_cleanup_worker", ".rc4-cleanup-",
        'am force-stop "$ROCKBOX_PACKAGE"', "REDRAW_ACK", "presentation_epoch",
        "dumpsys window", "SurfaceFlinger",
    )
    if any(token in text for token in forbidden):
        raise RuntimeError("forbidden late/redraw/quiescence behavior entered RC6 route")
    if text.count('bounded_cleanup_command "$EARLY_RESULT" pm disable') != 1:
        raise RuntimeError("RC6 parallel disable helper missing")
    if text.count('bounded_cleanup_command "$EARLY_RESULT" am force-stop "$STOCK_PACKAGE"') != 1:
        raise RuntimeError("RC6 Stock force-stop-last missing")
    return text.encode("ascii")


def patch_guard(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc5"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc6"',
        "RC6 guard identity",
    )
    text = replace_once(
        text,
        "# For Rockbox-owned screens, request the exact RC1 isolation sequence and\n"
        "    # wait for a current-boot success ack while bootanimation still covers the\n"
        "    # display.  This loop remains nonblocking: the route worker bounds every\n"
        "    # Android command and the normal elapsed-time fail-open continues below.\n",
        "# For Rockbox-owned screens, require the current-boot early-isolation ACK.\n"
        "    # The route worker published it before boot-complete wait and dispatch; the\n"
        "    # request property remains a diagnostic handshake and performs no late work.\n",
        "RC6 guard early ACK description",
    )
    if any(token in text for token in ("REDRAW_ACK", "presentation_epoch")):
        raise RuntimeError("redraw protocol entered RC6 guard")
    return text.encode("ascii")


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = RC5.RC1.RC0.V2.BASE.parse_ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    before: dict[str, str] = {}
    after: dict[str, str] = {}
    for path, transform in ((ROUTE_SCRIPT, patch_route), (GUARD_SCRIPT, patch_guard)):
        before[path] = digest(entry_map[path]["data"])
        entry_map[path]["data"] = transform(entry_map[path]["data"])
        entry_map[path]["mtime"] = CPIO_MTIME
        after[path] = digest(entry_map[path]["data"])
    cpio = RC5.RC1.RC0.PATCHER.build_cpio_newc(entries)
    ramdisk = RC5.RC1.RC0.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = RC5.RC1.RC0.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_header, final_entries = RC5.RC1.RC0.V2.BASE.parse_ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in (ROUTE_SCRIPT, GUARD_SCRIPT):
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name}:{path} reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"]
            or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"]
            or final_header[:4] != mtk_header[:4]
            or final_header[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {
        "before_sha256": digest(image), "after_sha256": digest(result),
        "changed_ramdisk_payloads": [ROUTE_SCRIPT, GUARD_SCRIPT],
        "before_scripts": before, "after_scripts": after,
        "kernel_unchanged": True,
    }


def main() -> None:
    if not BASE_PACKAGE.is_file() or file_hash(BASE_PACKAGE) != BASE_PACKAGE_SHA256:
        raise RuntimeError("frozen RC5 package is missing or drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BASE_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("RC5 ZIP CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name])

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "parent_commit": RC5.RC1.RC0.V2.git("rev-parse", "HEAD"),
        "main_commit": RC5.RC1.RC0.V2.git("rev-parse", "main"),
        "frozen_runtime_base_sha256": BASE_PACKAGE_SHA256,
        "stage": "reset-v2-runtime-stock-3.2.0-early-seven-target-stock-isolation-no-fm",
    })
    manifest["physical_status"] = "RC5 clean-Stock Rockbox boot exposed a pre-dispatch Stock first-draw race; RC6 not tested"
    manifest["publication_authorized"] = False
    manifest.pop("reset_rc5", None)
    manifest["reset_rc6"] = {
        "scope": "RC5 with seven-target Stock isolation moved before boot-complete wait and dispatch",
        "changed_from_frozen_rc5": image_reports,
        "route_record_requires_current_boot_id": True,
        "route_record_requires_physical_route_match": True,
        "early_pm_readiness_bounded": True,
        "early_isolation_before_boot_complete_wait": True,
        "early_isolation_before_dispatch": True,
        "stock_components_disabled_parallel": 7,
        "stock_force_stop_after_all_disable_results": True,
        "cleanup_ack_before_boot_complete_wait": True,
        "late_cleanup_worker": False,
        "stock_route_reenables_same_components": 7,
        "rockbox_package_mutation_during_startup": False,
        "title_protocol_changed": False,
        "runtime_quiescence_polling": False,
        "continuous_process_kill_loop": False,
        "global_presentation_fail_open_seconds": 75,
        "excluded_lineage": "V9 through V21",
    }
    manifest["isolation_contract"]["changed_from_reset_rc5"] = [
        "boot.img:sbin/y2v36route.sh:early bounded seven-component Stock isolation and ACK before boot-complete wait",
        "boot.img:sbin/y2v40routeguard.sh:identity and early-ACK description only",
        "recovery.img:sbin/y2v36route.sh:early bounded seven-component Stock isolation and ACK before boot-complete wait",
        "recovery.img:sbin/y2v40routeguard.sh:identity and early-ACK description only",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n"
        for name in sorted(RC5.RC1.RC0.V2.PACKAGE_MEMBERS)
    ).encode("ascii")
    changed = sorted(name for name in RC5.RC1.RC0.V2.PACKAGE_MEMBERS
                     if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected RC6 payload delta: {changed}")
    ordered = RC5.RC1.RC0.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(RC5.RC1.RC0.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("RC6 ZIP CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [{"name": info.filename, "size": info.file_size,
                      "sha256": digest(archive.read(info))}
                     for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY", "package": str(OUT),
        "bytes": OUT.stat().st_size, "sha256": file_hash(OUT),
        "base_package_sha256": BASE_PACKAGE_SHA256,
        "changed_payloads": changed, "image_reports": image_reports,
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
