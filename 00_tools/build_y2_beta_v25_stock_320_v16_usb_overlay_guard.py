#!/usr/bin/env python3
"""Build V16 from frozen V15 with title visibility and USB overlay guards."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V15_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v15_overlay_quiesce.py"
SPEC = importlib.util.spec_from_file_location("v15_frozen", V15_PATH)
V15 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V15)

BUILD_ID = "beta-v2.5-stock-3.2.0-v16-usb-overlay-guard"
V15_PACKAGE = V15.OUT
V15_PACKAGE_SHA256 = "80c72963892a4cb747b648554ccd3cd4fc3bc7ff93bae7cb32a6b554c605cdfc"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
ROUTE_GUARD_AUDIT = WORK / "y2v40routeguard.v16.sh"
USB_GUARD_AUDIT = WORK / "y2v39usbguard.v16.sh"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def replace_once(text: str, before: str, after: str, label: str) -> str:
    count = text.count(before)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}")
    return text.replace(before, after, 1)


def v16_route_guard() -> bytes:
    text = V15.v15_guard().decode("ascii")
    text = replace_once(
        text,
        "# Beta V2.5 V15: keep the animation above Rockbox until hidden Stock 3.2's\n"
        "# route-inappropriate StateBarService owner is quiescent for two checks.\n"
        "# Never disable components and never touch the Stock or Settings routes.\n"
        'BUILD="y2-beta-v2.5-v15-pre-reveal-overlay-quiesce"',
        "# Beta V2.5 V16: retain two pre-reveal absence checks at 500 ms intervals,\n"
        "# leaving part of Rockbox's authenticated 2.5-second title dwell visible.\n"
        "# Never disable components and never touch the Stock or Settings routes.\n"
        'BUILD="y2-beta-v2.5-v16-title-visible-usb-overlay-guard"',
        "route guard identity",
    )
    text = replace_once(
        text,
        '[ "$SUPPRESS_ATTEMPT" -lt 8 ] && pause_one_second',
        '[ "$SUPPRESS_ATTEMPT" -lt 8 ] && sleep 0.5',
        "half-second pre-reveal check interval",
    )
    text = text.replace(
        "then require two consecutive absent observations.",
        "then require two consecutive 500 ms absent observations.",
        1,
    )
    return text.encode("ascii")


def v16_usb_guard() -> bytes:
    return r'''#!/system/bin/sh

# Beta V2.5 V16: USB media broadcasts can relaunch Stock 3.2 while Rockbox is
# visible. During one authenticated USB session, remove only exact Stock PIDs
# before their vendor StateBarService can draw. Never mutate package state.
BUILD="y2-beta-v2.5-v16-fast-exact-pid-usb-overlay-guard"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
STATE_FILE="/sys/class/android_usb/android0/state"
ROUTE_PROPERTY="y2.firmware.effective_route"
DISPATCH_PROPERTY="y2.p14.route_dispatched"
SUPPRESSED_PROPERTY="y2.v25.stock_suppressed"
USB_ACTIVITY="com.android.systemui/.usb.UsbStorageActivity"
STOCK_PACKAGE="com.innioasis.y2"
POLL_SECONDS="0.1"
DISCONNECT_REARM_POLLS=10
MAX_KILLS_PER_SESSION=12

mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"
BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
[ -n "$BOOT_ID" ] || BOOT_ID="noid"
LOG="$DATA_ROOT/usb-root-broker-$BOOT_ID.txt"

log_event() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"
    chmod 0644 "$LOG"
}

authority_valid() {
    [ "$BOOT_ID" != "noid" ] &&
        [ "$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)" = "$BOOT_ID" ] &&
        [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ] &&
        [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "rockbox" ] &&
        [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" = "$BOOT_ID" ] &&
        [ "$(getprop "$SUPPRESSED_PROPERTY" 2>/dev/null)" = "$BOOT_ID" ]
}

kill_exact_stock_processes() {
    REASON="$1"
    [ "$SESSION_KILLS" -lt "$MAX_KILLS_PER_SESSION" ] || return 0
    PS_FILE="$DATA_ROOT/.v16-usb-ps-$BOOT_ID-$$"
    ps > "$PS_FILE" 2>/dev/null || return 1
    while read USER PID PPID VSIZE RSS WCHAN PC PROC_STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*) ;;
            *) continue ;;
        esac
        case "$PID" in ''|*[!0-9]*) continue ;; esac
        [ "$PID" -gt 1 ] 2>/dev/null || continue
        if ! authority_valid; then
            log_event "usb=$STATE event=exact-pid-kill-refused process=$NAME pid=$PID reason=authority-changed"
            rm -f "$PS_FILE"
            return 1
        fi
        if [ "$SESSION_KILLS" -ge "$MAX_KILLS_PER_SESSION" ]; then
            log_event "usb=$STATE event=session-kill-cap-reached cap=$MAX_KILLS_PER_SESSION"
            break
        fi
        kill -9 "$PID" >> "$LOG" 2>&1
        RESULT=$?
        SESSION_KILLS=$((SESSION_KILLS + 1))
        log_event "usb=$STATE event=exact-pid-kill process=$NAME pid=$PID reason=$REASON result=$RESULT session_kills=$SESSION_KILLS"
    done < "$PS_FILE"
    rm -f "$PS_FILE"
    return 0
}

# Do nothing until the presentation guard has authenticated this Rockbox boot.
WAIT=0
while [ "$WAIT" -lt 300 ]; do
    authority_valid && break
    WAIT=$((WAIT + 1))
    sleep 0.1
done
if ! authority_valid; then
    log_event "broker=exit reason=current-boot-rockbox-authority-absent wait_polls=$WAIT"
    exit 0
fi

LAST_STATE="unknown"
PROMPTED=0
SESSION_LATCHED=0
SESSION_KILLS=0
DISCONNECT_POLLS=0
log_event "broker=start route=rockbox wait_polls=$WAIT policy=fast-exact-pid-session-bounded poll_seconds=$POLL_SECONDS max_kills=$MAX_KILLS_PER_SESSION"
while authority_valid; do
    STATE=$(cat "$STATE_FILE" 2>/dev/null)
    [ -n "$STATE" ] || STATE="unknown"
    if [ "$STATE" != "$LAST_STATE" ]; then
        log_event "usb_state_change previous=$LAST_STATE current=$STATE config=$(getprop sys.usb.config) framework_state=$(getprop sys.usb.state) session_latched=$SESSION_LATCHED disconnect_polls=$DISCONNECT_POLLS prompted=$PROMPTED"
    fi
    if [ "$STATE" = "CONFIGURED" ] || [ "$STATE" = "CONNECTED" ]; then
        if [ "$SESSION_LATCHED" -eq 0 ]; then
            SESSION_LATCHED=1
            SESSION_KILLS=0
            log_event "usb=$STATE action=session-latched"
        fi
        DISCONNECT_POLLS=0
        kill_exact_stock_processes "connected-session" || break
        if [ "$PROMPTED" -eq 0 ]; then
            RESULT_FILE="$DATA_ROOT/.usb-activity-$BOOT_ID.txt"
            # Do not wait for the activity lifecycle: a blocking -W call would
            # pause exact-PID monitoring during the media-broadcast burst.
            am start -n "$USB_ACTIVITY" > "$RESULT_FILE" 2>&1
            RESULT=$?
            HAS_ERROR=0
            grep -E "Error:|Exception|Permission Denial|does not exist" "$RESULT_FILE" >/dev/null 2>&1 && HAS_ERROR=1
            log_event "usb=$STATE action=root-start result=$RESULT has_error=$HAS_ERROR"
            cat "$RESULT_FILE" >> "$LOG"
            rm -f "$RESULT_FILE"
            [ "$RESULT" -eq 0 ] && [ "$HAS_ERROR" -eq 0 ] && PROMPTED=1
        fi
    elif [ "$SESSION_LATCHED" -eq 1 ]; then
        kill_exact_stock_processes "disconnect-tail" || break
        DISCONNECT_POLLS=$((DISCONNECT_POLLS + 1))
        if [ "$DISCONNECT_POLLS" -ge "$DISCONNECT_REARM_POLLS" ]; then
            SESSION_LATCHED=0
            SESSION_KILLS=0
            DISCONNECT_POLLS=0
            PROMPTED=0
            log_event "usb=$STATE action=session-rearmed stable_polls=$DISCONNECT_REARM_POLLS"
        fi
    else
        PROMPTED=0
    fi
    LAST_STATE="$STATE"
    sleep "$POLL_SECONDS"
done
log_event "broker=exit reason=authority-changed"
exit 0
'''.encode("ascii")


def patch_image(name: str, image: bytes, route_guard: bytes, usb_guard: bytes):
    tools = V15.V14.V13.V12.V7.V6.V5.V4.V3
    parts, mtk_header, entries = tools.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    changes = {}
    for path, data in (
        ("sbin/y2v40routeguard.sh", route_guard),
        ("sbin/y2v39usbguard.sh", usb_guard),
    ):
        before = entry_map[path]["data"]
        entry_map[path]["data"] = data
        entry_map[path]["mode"] = 0o100750
        changes[path] = {"before_sha256": digest(before), "after_sha256": digest(data)}
    cpio = tools.PATCHER.build_cpio_newc(entries)
    ramdisk = tools.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = tools.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_header, final_entries = tools.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    if final_map["sbin/y2v40routeguard.sh"]["data"] != route_guard or final_map["sbin/y2v39usbguard.sh"]["data"] != usb_guard:
        raise RuntimeError(f"{name}: guard reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"] or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"] or final_header[:4] != mtk_header[:4]
            or final_header[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, changes


def main() -> None:
    if file_hash(V15_PACKAGE) != V15_PACKAGE_SHA256:
        raise RuntimeError("frozen, physically tested V15 package drifted")
    route_guard = v16_route_guard()
    usb_guard = v16_usb_guard()
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    ROUTE_GUARD_AUDIT.write_bytes(route_guard)
    USB_GUARD_AUDIT.write_bytes(usb_guard)
    with zipfile.ZipFile(V15_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V15 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], reports[name] = patch_image(name, members[name], route_guard, usb_guard)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["physical_status"] = (
        "V15 reached clean responsive Rockbox root in 28 seconds with working sleep; "
        "title was hidden by guard latency and USB-triggered Stock overlays remained; V16 not tested"
    )
    manifest["build_identity"].update({"build_id": BUILD_ID, "frozen_runtime_base_sha256": V15_PACKAGE_SHA256,
                                         "stage": "visible-title-and-fast-exact-pid-usb-overlay-guard"})
    manifest["v16_usb_overlay_correction"] = {
        "v15_boot_id": "f04f2092-c2d7-4b72-bc97-db9e473dd580",
        "title_correction": "two absence checks retained at 500 ms intervals",
        "usb_correction": "100 ms exact-PID suppression during a bounded authenticated USB session",
        "package_force_stop": False,
        "component_state_mutation": False,
        "userdata_or_media_mutation": False,
        "changed_entries": reports,
    }
    manifest["isolation_contract"]["changed_from_v15"] = [
        "boot.img:sbin/y2v40routeguard.sh", "boot.img:sbin/y2v39usbguard.sh",
        "recovery.img:sbin/y2v40routeguard.sh", "recovery.img:sbin/y2v39usbguard.sh",
    ]
    package_members = V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(package_members)
    ).encode("ascii")
    changed = sorted(name for name in package_members if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V16 payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V16 package CRC failed")
        inventory = [{"name": i.filename, "size": i.file_size, "sha256": digest(archive.read(i))}
                     for i in archive.infolist()]
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    WRITER_MANIFEST.write_text(json.dumps({"output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
                                           "members": inventory}, indent=2, sort_keys=True) + "\n")
    report = {"status": "TEST_ONLY_NOT_FOR_PUBLICATION", "package": str(OUT), "bytes": OUT.stat().st_size,
              "sha256": file_hash(OUT), "base_package_sha256": V15_PACKAGE_SHA256,
              "writer_manifest": str(WRITER_MANIFEST), "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
              "changed_payloads": changed, "route_guard_sha256": digest(route_guard),
              "usb_guard_sha256": digest(usb_guard), "image_reports": reports,
              "device_accessed": False, "physical_tested": False, "publication_authorized": False}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
