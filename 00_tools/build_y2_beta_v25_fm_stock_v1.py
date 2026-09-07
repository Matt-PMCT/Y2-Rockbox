#!/usr/bin/env python3
"""Build the first Beta V2.5 candidate on official Y2 FM Stock 3.2.0.

This is a five-target, test-only package.  It deliberately excludes the
preloader, partition tables, SEC_RO, cache and userdata from the write set.
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
WORK = ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v1"
OFFICIAL_ARCHIVE = (
    WORKSPACE / "MAC support/analysis/official-y2-fm-20260813/"
    "y2_v3.2.0_FM-20260813.zip"
)
OFFICIAL_ARCHIVE_SHA256 = (
    "A9E04111FC8B87C54324E7BC111F1A75D0080DE3EA07FA48C82EC30933D833C0"
)
FM_STOCK = (
    WORKSPACE / "MAC support/analysis/official-y2-fm-20260813/extracted/"
    "y2_v3.2.0_FM-20260813"
)
FM_RAW = (
    WORKSPACE / "MAC support/analysis/official-y2-fm-20260813/"
    "system-fm-3.2.0.raw.img"
)
FM_RAW_SHA256 = (
    "1DAE7A2A47A921243359EC255F0A65A0A7722687D30742FCE628929F8432DC84"
)
STOCK_317 = (
    WORKSPACE / "MAC support/analysis/official-y2-fm-20260813/stock-3.1.7"
)
BETA_V2 = (
    WORKSPACE / "Rbox Y2 Windows/BETA-V2-PUBLISH-READY-20260906/"
    "public-release-replacements/Y2-Rockbox-Beta-v0.2.0-UPDATE-ONLY.zip"
)
BETA_V2_SHA256 = (
    "409DDB4D2D18111FB8C3AB619F10F04B916B6B2A3FC04D1D38011324563F326A"
)
BETA_V2_RAW = (
    WORKSPACE / "agent-worktrees/P18-mac-class-a/build-intermediates/"
    "beta-v2-mac-class-a/system/system.raw.img"
)
BETA_V2_RAW_SHA256 = (
    "805ED8A23E1DF13867C5EE789117CA90C6680779D20DD8884AD413DDD98FB00C"
)
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v1"
VERSION_CODE = 128
USE_ACCEPTED_BETA_V2_BOOT_PRESENTATION = False
APK = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}.apk"
)
FULL = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}-full.zip"
)
FULL_SHA256 = (
    "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"
)
SUBMODULE = ROOT / "11_rockbox_android/rockbox-y1"
EXPECTED_PARENT = "5073CC9D380F8D01016ACE6DCEEA89E0684038C1"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
ZIP_TIMESTAMP = (2026, 9, 7, 8, 0, 0)
FS_TIMESTAMP = "1788768000"

BOOT_TOOLS_PATH = ROOT / "00_tools/build_y2_v29_firmware_debug_root.py"
spec = importlib.util.spec_from_file_location("y2_boot_tools", BOOT_TOOLS_PATH)
BOOT_TOOLS = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(BOOT_TOOLS)

WRITE_TARGETS = ("UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID")
PACKAGE_MEMBERS = (
    "MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img",
    "logo.bin", "system.img",
)
CODEC_LIBS = (
    "liba52.so", "liba52_rm.so", "libaac.so", "libaac_bsf.so",
    "libadx.so", "libaiff.so", "libalac.so", "libape.so", "libasap.so",
    "libatrac3_oma.so", "libatrac3_rm.so", "libau.so", "libay.so",
    "libcook.so", "libflac.so", "libgbs.so", "libhes.so", "libkss.so",
    "libmisc.so", "libmod.so", "libmpa.so", "libmpc.so", "libnsf.so",
    "libopus.so", "libraac.so", "librockbox.so", "libsgc.so",
    "libshorten.so", "libsid.so", "libsmaf.so", "libspc.so",
    "libspeex.so", "libtta.so", "libvgm.so", "libvorbis.so",
    "libvox.so", "libvtx.so", "libwav.so", "libwav64.so",
    "libwavpack.so", "libwma.so", "libwmapro.so",
)
SYSTEM_OVERLAY = (
    "/app/Rockbox.apk", "/bin/bootanimation", "/bin/y2_clock_set",
    "/bin/y2_volume_hold", "/etc/y2_boot_route_broker.sh",
    "/media/bootanimation.zip", "/usr/keylayout/mtk-tpd-kpd.kl",
    "/usr/keylayout/mtk-tpd.kl",
) + tuple(f"/lib/{name}" for name in CODEC_LIBS)


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def data_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def command(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    if Path(fallback).is_file():
        return fallback
    raise RuntimeError(f"required command unavailable: {name}")


def run_debugfs(tool: str, image: Path, request: str, cwd: Path,
                write: bool = False) -> str:
    args = [tool]
    if write:
        args.append("-w")
    args.extend(["-R", request, str(image)])
    result = subprocess.run(args, cwd=cwd, check=True, capture_output=True,
                            text=True,
                            env=dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP))
    return result.stdout + result.stderr


def parse_ramdisk(image: bytes) -> tuple[dict, bytes, list[dict]]:
    parts = BOOT_TOOLS.parse_boot_image(image)
    ramdisk = parts["ramdisk"]
    if len(ramdisk) < 512 or ramdisk[512:514] != b"\x1f\x8b":
        raise RuntimeError("unexpected MTK ramdisk wrapper")
    payload_size = struct.unpack("<I", ramdisk[4:8])[0]
    cpio = gzip.decompress(ramdisk[512:512 + payload_size])
    return parts, ramdisk[:512], BOOT_TOOLS.parse_cpio_newc(cpio)


def entry_contract(entry: dict) -> tuple:
    return (
        entry["mode"], entry["uid"], entry["gid"], entry["nlink"],
        entry["data"], entry["devmajor"], entry["devminor"],
        entry["rdevmajor"], entry["rdevminor"],
    )


def merge_beta_ramdisk(name: str, old_stock: bytes, beta: bytes,
                       fm_stock: bytes) -> tuple[bytes, dict]:
    _old_parts, _old_header, old_entries = parse_ramdisk(old_stock)
    _beta_parts, _beta_header, beta_entries = parse_ramdisk(beta)
    fm_parts, fm_header, fm_entries = parse_ramdisk(fm_stock)
    old_map = {entry["name"]: entry for entry in old_entries}
    beta_map = {entry["name"]: entry for entry in beta_entries}
    fm_map = {entry["name"]: entry for entry in fm_entries}
    delta = sorted(
        entry for entry in set(old_map) | set(beta_map)
        if entry != "TRAILER!!!" and (
            entry not in old_map or entry not in beta_map
            or entry_contract(old_map[entry]) != entry_contract(beta_map[entry])
        )
    )
    result = []
    emitted = set()
    for entry in fm_entries:
        entry_name = entry["name"]
        if entry_name == "TRAILER!!!":
            continue
        if entry_name in delta:
            if entry_name in beta_map:
                result.append(dict(beta_map[entry_name]))
                emitted.add(entry_name)
        else:
            result.append(dict(entry))
            emitted.add(entry_name)
    for entry_name in delta:
        if entry_name in beta_map and entry_name not in emitted:
            result.append(dict(beta_map[entry_name]))
            emitted.add(entry_name)
    trailer = dict(beta_map.get("TRAILER!!!", fm_map["TRAILER!!!"]))
    trailer["data"] = b""
    result.append(trailer)
    new_cpio = BOOT_TOOLS.build_cpio_newc(result)
    new_ramdisk = BOOT_TOOLS.build_mtk_ramdisk(fm_header, new_cpio)
    output = BOOT_TOOLS.build_boot_image(fm_parts, new_ramdisk)
    verify_parts, _header, verify_entries = parse_ramdisk(output)
    verify_map = {entry["name"]: entry for entry in verify_entries}
    for entry_name in delta:
        if entry_name in beta_map:
            if entry_contract(verify_map[entry_name]) != entry_contract(
                    beta_map[entry_name]):
                raise RuntimeError(f"{name} Beta overlay mismatch: {entry_name}")
        elif entry_name in verify_map:
            raise RuntimeError(f"{name} deleted entry returned: {entry_name}")
    if verify_parts["kernel"] != fm_parts["kernel"]:
        raise RuntimeError(f"{name} changed the FM 3.2.0 kernel")
    return output, {
        "beta_v2_ramdisk_delta": delta,
        "fm_kernel_sha256": data_hash(fm_parts["kernel"]),
        "output_kernel_sha256": data_hash(verify_parts["kernel"]),
        "fm_only_ramdisk_entries_preserved": sorted(
            entry for entry in set(fm_map) | set(old_map)
            if entry not in delta and entry != "TRAILER!!!"
            and (entry not in old_map or entry not in fm_map
                 or entry_contract(old_map[entry]) != entry_contract(fm_map[entry]))
        ),
    }


def patch_system_broker(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = re.sub(r'^BUILD="[^"]+"$', f'BUILD="y2-{BUILD_ID}-broker"',
                  text, count=1, flags=re.MULTILINE)
    anchor = 'USB_CLEANUP_RESPONSE_URI="content://org.rockbox.y2.bootroutes/usb_cleanup_response"\n'
    addition = anchor + (
        'FM_REQUEST_URI="content://org.rockbox.y2.bootroutes/fm_request"\n'
        'FM_RESPONSE_URI="content://org.rockbox.y2.bootroutes/fm_response"\n'
        'FM_ACTIVITY="com.innioasis.y2/com.innioasis.y1.fm.FMMainActivity"\n'
        'FM_PACKAGE="com.innioasis.y2"\n'
        'FM_STOP_ACTION="com.mediatek.fm.STOP_FM"\n'
    )
    if text.count(anchor) != 1:
        raise RuntimeError("system broker URI anchor drifted")
    text = text.replace(anchor, addition, 1)
    before_boot = "CURRENT_BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)\n"
    fm_functions = r'''consume_fm_request() {
    "$CONTENT" delete --uri "$FM_REQUEST_URI" >/dev/null 2>&1
}

stock_process_pids() {
    [ -x /system/bin/ps ] || return 2
    FM_PS_OUTPUT=$(/system/bin/ps 2>&1)
    [ "$?" -eq 0 ] || return 2
    FM_PS_HEADER=${FM_PS_OUTPUT%%
*}
    set -- $FM_PS_HEADER
    if [ "$#" -eq 8 ] && [ "$1" = USER ] && [ "$2" = PID ] \
            && [ "$3" = PPID ] && [ "$4" = VSIZE ] && [ "$5" = RSS ] \
            && [ "$6" = WCHAN ] && [ "$7" = PC ] && [ "$8" = NAME ]; then
        FM_PS_COLUMNS=8
    elif [ "$#" -eq 9 ] && [ "$1" = USER ] && [ "$2" = PID ] \
            && [ "$3" = PPID ] && [ "$4" = VSIZE ] && [ "$5" = RSS ] \
            && [ "$6" = WCHAN ] && [ "$7" = PC ] && [ "$8" = S ] \
            && [ "$9" = NAME ]; then
        FM_PS_COLUMNS=9
    else
        return 2
    fi
    echo "$FM_PS_OUTPUT" | {
      FM_PS_FIRST=1
      while IFS= read -r FM_PS_LINE; do
        if [ "$FM_PS_FIRST" -eq 1 ]; then FM_PS_FIRST=0; continue; fi
        set -- $FM_PS_LINE
        [ "$#" -eq "$FM_PS_COLUMNS" ] || exit 2
        FM_PS_PID="$2"
        FM_PS_NAME=""
        for FM_PS_FIELD in "$@"; do FM_PS_NAME="$FM_PS_FIELD"; done
        case "$FM_PS_PID" in ""|*[!0-9]*) exit 2 ;; esac
        case "$3" in ""|*[!0-9]*) exit 2 ;; esac
        case "$4" in ""|*[!0-9]*) exit 2 ;; esac
        case "$5" in ""|*[!0-9]*) exit 2 ;; esac
        case "$FM_PS_NAME" in
            "$FM_PACKAGE"|"$FM_PACKAGE":*)
                [ "$FM_PS_PID" -gt 1 ] 2>/dev/null || exit 2
                echo "$FM_PS_PID"
                ;;
        esac
      done
    }
}

kill_stock_processes() {
    FM_STOCK_PIDS=$(stock_process_pids)
    [ "$?" -eq 0 ] || return 2
    for FM_STOCK_PID in $FM_STOCK_PIDS; do
        kill -9 "$FM_STOCK_PID" 2>/dev/null || return 2
    done
    return 0
}

stock_process_running() {
    FM_STOCK_PIDS=$(stock_process_pids)
    [ "$?" -eq 0 ] || return 2
    [ -n "$FM_STOCK_PIDS" ] && return 0
    return 1
}

fm_antenna_connected() {
    [ -r /sys/class/switch/h2w/state ] || return 1
    FM_ANTENNA_STATE=$(cat /sys/class/switch/h2w/state 2>/dev/null)
    case "$FM_ANTENNA_STATE" in 1|2) return 0 ;; *) return 1 ;; esac
}

fm_request_fresh() {
    FM_UPTIME=$(cat /proc/uptime 2>/dev/null)
    FM_UPTIME_SECONDS=${FM_UPTIME%%.*}
    case "$FM_UPTIME_SECONDS" in ""|*[!0-9]*) return 1 ;; esac
    FM_NOW_UPPER_MS=$(((FM_UPTIME_SECONDS + 1) * 1000 - 1))
    FM_REQUEST_AGE_UPPER_MS=$((FM_NOW_UPPER_MS - FM_REQUEST_ID))
    [ "$FM_REQUEST_AGE_UPPER_MS" -ge 0 ] \
        && [ "$FM_REQUEST_AGE_UPPER_MS" -le 10000 ]
}

write_fm_session() {
    FM_SESSION_STATE="$1"
    umask 077
    {
        echo "version=1"
        echo "boot_id=$EXPECTED_BOOT_ID"
        echo "request_id=$FM_REQUEST_ID"
        echo "state=$FM_SESSION_STATE"
        echo "component=$FM_ACTIVITY"
    } > "$FM_SESSION_FILE.tmp" || return 1
    mv "$FM_SESSION_FILE.tmp" "$FM_SESSION_FILE" || return 1
    chmod 0600 "$FM_SESSION_FILE"
}

process_fm_request() {
    if ! query_mailbox "$FM_REQUEST_URI" fm; then
        log_event "fm_broker=query-failed reason=$QUERY_ERROR"
        return 1
    fi
    [ "$QUERY_HAS_REQUEST" -eq 1 ] || return 0
    query_value protocol_version; FM_PROTOCOL="$QUERY_VALUE"
    query_value boot_id; FM_BOOT_ID="$QUERY_VALUE"
    query_value request_id; FM_REQUEST_ID="$QUERY_VALUE"
    query_value operation; FM_OPERATION="$QUERY_VALUE"
    FM_VALID=1
    [ "$FM_PROTOCOL" = "$PROTOCOL_VERSION" ] || FM_VALID=0
    [ "$FM_BOOT_ID" = "$EXPECTED_BOOT_ID" ] || FM_VALID=0
    [ "$ROUTE" = "rockbox" ] || FM_VALID=0
    case "$FM_REQUEST_ID" in ""|*[!0-9]*) FM_VALID=0 ;; esac
    case "$FM_OPERATION" in launch|stop) ;; *) FM_VALID=0 ;; esac
    if [ "$FM_VALID" -ne 1 ]; then
        write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-invalid-request || consume_fm_request
        log_event "fm_broker=rejected request_id=$FM_REQUEST_ID operation=$FM_OPERATION route=$ROUTE"
        return 1
    fi
    FM_SESSION_FILE="${LOG%/*}/fm-session-$EXPECTED_BOOT_ID.txt"
    case "$FM_OPERATION" in
        launch)
            if [ -f "$FM_SESSION_FILE" ]; then
                FM_SESSION_BOOT=$(read_kv "$FM_SESSION_FILE" boot_id)
                FM_SESSION_REQUEST=$(read_kv "$FM_SESSION_FILE" request_id)
                FM_SESSION_STATE=$(read_kv "$FM_SESSION_FILE" state)
                if [ "$FM_SESSION_BOOT" = "$EXPECTED_BOOT_ID" ] \
                        && [ "$FM_SESSION_REQUEST" = "$FM_REQUEST_ID" ]; then
                    if [ "$FM_SESSION_STATE" = cleaned ]; then
                        write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-launch-cleaned
                        return $?
                    fi
                    if [ "$FM_SESSION_STATE" = launch-intent ]; then
                        kill_stock_processes
                        FM_KILL_STATUS=$?
                        sleep 1
                        stock_process_running
                        FM_PROCESS_STATUS=$?
                        if [ "$FM_KILL_STATUS" -eq 0 ] \
                                && [ "$FM_PROCESS_STATUS" -eq 1 ]; then
                            write_fm_session cleaned || return 1
                            write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-launch-cleaned
                            return $?
                        fi
                        write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-process-state-unknown
                        return 1
                    fi
                    if [ "$FM_SESSION_STATE" != launched ]; then
                        write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-process-state-unknown
                        return 1
                    fi
                    stock_process_running
                    FM_PROCESS_STATUS=$?
                    if [ "$FM_PROCESS_STATUS" -eq 0 ]; then
                        write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" ok
                        return $?
                    fi
                    if [ "$FM_PROCESS_STATUS" -eq 1 ]; then
                        write_fm_session cleaned || return 1
                        write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-launch-cleaned
                        return $?
                    fi
                    write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-process-state-unknown
                    return 1
                fi
                if [ "$FM_SESSION_STATE" = cleaned ]; then
                    rm -f "$FM_SESSION_FILE"
                else
                    write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-session-active || consume_fm_request
                    return 1
                fi
            fi
            if ! fm_request_fresh; then
                write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-invalid-request || consume_fm_request
                return 1
            fi
            if ! fm_antenna_connected; then
                write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-no-antenna || consume_fm_request
                log_event "fm_broker=launch-rejected request_id=$FM_REQUEST_ID reason=no-wired-antenna state=$FM_ANTENNA_STATE"
                return 1
            fi
            if ! write_fm_session launch-intent; then
                write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-launch-cleaned || consume_fm_request
                return 1
            fi
            FM_OUTPUT=$(am start -f 0x34000000 -n "$FM_ACTIVITY" 2>&1)
            FM_EXIT=$?
            case "$FM_OUTPUT" in *"Error:"*|*"Exception"*|*"Permission Denial"*) FM_OK=0 ;; *) [ "$FM_EXIT" -eq 0 ] && FM_OK=1 || FM_OK=0 ;; esac
            if [ "$FM_OK" -eq 1 ]; then
                write_fm_session launched || FM_OK=0
            fi
            if [ "$FM_OK" -eq 1 ] && write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" ok; then
                log_event "fm_broker=launched request_id=$FM_REQUEST_ID output=$FM_OUTPUT"
                return 0
            fi
            kill_stock_processes
            FM_KILL_STATUS=$?
            sleep 1
            stock_process_running
            FM_PROCESS_STATUS=$?
            if [ "$FM_KILL_STATUS" -eq 0 ] && [ "$FM_PROCESS_STATUS" -eq 1 ]; then
                write_fm_session cleaned || return 1
                write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-launch-cleaned || consume_fm_request
            else
                write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-process-state-unknown || consume_fm_request
            fi
            log_event "fm_broker=launch-failed request_id=$FM_REQUEST_ID exit=$FM_EXIT output=$FM_OUTPUT"
            return 1
            ;;
        stop)
            if ! fm_request_fresh; then
                write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-invalid-request || consume_fm_request
                return 1
            fi
            FM_OUTPUT=$(am broadcast --user 0 -a "$FM_STOP_ACTION" -p "$FM_PACKAGE" 2>&1)
            FM_EXIT=$?
            sleep 1
            kill_stock_processes
            FM_KILL_STATUS=$?
            sleep 1
            stock_process_running
            FM_PROCESS_STATUS=$?
            [ "$FM_KILL_STATUS" -eq 0 ] && [ "$FM_PROCESS_STATUS" -eq 1 ] && FM_OK=1 || FM_OK=0
            if [ "$FM_OK" -eq 1 ] && write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" ok; then
                rm -f "$FM_SESSION_FILE"
                log_event "fm_broker=stopped request_id=$FM_REQUEST_ID broadcast_exit=$FM_EXIT output=$FM_OUTPUT"
                return 0
            fi
            write_response "$FM_RESPONSE_URI" "$FM_REQUEST_ID" error-stop-fallback || consume_fm_request
            log_event "fm_broker=stop-failed request_id=$FM_REQUEST_ID broadcast_exit=$FM_EXIT kill_status=$FM_KILL_STATUS process_status=$FM_PROCESS_STATUS output=$FM_OUTPUT"
            return 1
            ;;
    esac
}

'''
    if text.count(before_boot) != 1:
        raise RuntimeError("system broker boot-ID anchor drifted")
    text = text.replace(before_boot, fm_functions + before_boot, 1)
    poll = '    poll)\n        process_usb_cleanup_request\n'
    if text.count(poll) != 1:
        raise RuntimeError("system broker poll anchor drifted")
    text = text.replace(poll, '    poll)\n        process_usb_cleanup_request\n'
                        '        process_fm_request\n', 1)
    forbidden = ("switchAntenna", "FM_ANA", "STREAM_FM", "mmkv",
                 "Y2FMAudioBridge", "input grab")
    if any(token in text for token in forbidden):
        raise RuntimeError("obsolete FM workaround entered clean broker")
    return text.encode("ascii")


def build_system() -> tuple[bytes, dict]:
    system_dir = WORK / "system"
    system_dir.mkdir(parents=True)
    raw = system_dir / "system.v25.raw.img"
    sparse_fill = system_dir / "system.v25.fill.img"
    sparse = system_dir / "system.img"
    shutil.copyfile(FM_RAW, raw)
    debugfs = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    img2simg = command("img2simg", "/opt/homebrew/bin/img2simg")
    payload_dir = system_dir / "payloads"
    payload_dir.mkdir()
    with zipfile.ZipFile(APK) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V2.5 APK CRC failed")
        new_native = archive.read("lib/armeabi/librockbox.so")
        dex = archive.read("classes.dex")
    if BUILD_ID.encode() not in dex or b"FMRadioBroker" not in dex:
        raise RuntimeError("V2.5 FM identity absent from APK")
    payloads: dict[str, Path] = {}
    for index, target in enumerate(SYSTEM_OVERLAY):
        output = payload_dir / f"accepted-{index:02d}-{Path(target).name}"
        run_debugfs(debugfs, BETA_V2_RAW, f"dump {target} {output.name}",
                    payload_dir)
        payloads[target] = output
    apk_payload = payload_dir / "Rockbox-v25.apk"
    shutil.copyfile(APK, apk_payload)
    payloads["/app/Rockbox.apk"] = apk_payload
    native_payload = payload_dir / "librockbox-v25.so"
    native_payload.write_bytes(new_native)
    payloads["/lib/librockbox.so"] = native_payload
    broker_payload = payload_dir / "y2_boot_route_broker-v25.sh"
    broker_payload.write_bytes(patch_system_broker(
        payloads["/etc/y2_boot_route_broker.sh"].read_bytes()))
    payloads["/etc/y2_boot_route_broker.sh"] = broker_payload
    context = payload_dir / "system-file.selinux"
    context.write_bytes(b"u:object_r:system_file:s0\0")
    for target in SYSTEM_OVERLAY:
        source = payloads[target]
        run_debugfs(debugfs, raw, f"rm {target}", system_dir, True)
        run_debugfs(debugfs, raw, f"write payloads/{source.name} {target}",
                    system_dir, True)
        mode = "0100755" if target.startswith("/bin/") else "0100644"
        run_debugfs(debugfs, raw, f"sif {target} mode {mode}", system_dir, True)
        run_debugfs(debugfs, raw,
                    f"ea_set -f payloads/{context.name} {target} security.selinux",
                    system_dir, True)
        readback = payload_dir / f"readback-{Path(target).name}"
        run_debugfs(debugfs, raw, f"dump {target} payloads/{readback.name}",
                    system_dir)
        if readback.read_bytes() != source.read_bytes():
            raise RuntimeError(f"system readback mismatch: {target}")
    fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                          capture_output=True,
                          env=dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP))
    fsck_text = fsck.stdout + fsck.stderr
    (system_dir / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or "Pass 5" not in fsck_text:
        raise RuntimeError("V2.5 system filesystem validation failed")
    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True)
    subprocess.run(["python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
                    str(sparse_fill), "--rewrite-no-fill", str(sparse)],
                   check=True, capture_output=True, text=True)
    vendor_checks = {}
    for target in (
        "/app/FMRadio.apk", "/priv-app/MyLauncher.apk",
        "/lib/hw/audio.primary.default.so", "/lib/libfmcust.so",
        "/lib/libfmjni.so",
    ):
        source = payload_dir / ("fm-source-" + target.strip("/").replace("/", "-"))
        result = payload_dir / ("v25-" + target.strip("/").replace("/", "-"))
        run_debugfs(debugfs, FM_RAW, f"dump {target} {source.name}", payload_dir)
        run_debugfs(debugfs, raw, f"dump {target} {result.name}", payload_dir)
        if source.read_bytes() != result.read_bytes():
            raise RuntimeError(f"FM Stock vendor file drifted: {target}")
        vendor_checks[target] = file_hash(result)
    return sparse.read_bytes(), {
        "raw_sha256": file_hash(raw),
        "sparse_sha256": file_hash(sparse),
        "apk_sha256": file_hash(APK),
        "overlay_paths": list(SYSTEM_OVERLAY),
        "vendor_fm_files_preserved": vendor_checks,
        "fsck": "all five phases passed read-only",
    }


def five_target_scatter(source: bytes) -> bytes:
    text = source.decode("utf-8")
    blocks = re.split(r"(\n\s*\n)", text)
    output = []
    enabled = []
    for block in blocks:
        match = re.search(r"(?m)^\s*partition_name:\s*(\S+)\s*$", block)
        if match:
            name = match.group(1).upper()
            wanted = "true" if name in WRITE_TARGETS else "false"
            block, count = re.subn(
                r"(?m)^(\s*is_download:\s*)(?:true|false)(\s*)$",
                rf"\g<1>{wanted}\g<2>", block, count=1)
            if count != 1:
                raise RuntimeError(f"scatter is_download missing: {name}")
            if wanted == "true":
                enabled.append(name)
        output.append(block)
    if tuple(enabled) != WRITE_TARGETS:
        raise RuntimeError(f"unexpected write targets: {enabled}")
    return "".join(output).encode("utf-8")


def zip_info(name: str) -> zipfile.ZipInfo:
    info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o100644 << 16
    info.create_system = 3
    return info


def main() -> None:
    required = {
        OFFICIAL_ARCHIVE: OFFICIAL_ARCHIVE_SHA256,
        FM_RAW: FM_RAW_SHA256,
        BETA_V2: BETA_V2_SHA256,
        BETA_V2_RAW: BETA_V2_RAW_SHA256,
        FULL: FULL_SHA256,
    }
    for path, expected in required.items():
        if not path.is_file() or file_hash(path) != expected:
            raise RuntimeError(f"missing or drifted locked input: {path}")
    if not APK.is_file():
        raise RuntimeError("fresh V2.5 APK is missing")
    parent = subprocess.run(
        ["git", "-C", str(SUBMODULE), "rev-parse", "HEAD^"], check=True,
        capture_output=True, text=True).stdout.strip().upper()
    if parent != EXPECTED_PARENT:
        raise RuntimeError(f"V2.5 source is not directly based on P17: {parent}")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BETA_V2) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Beta V2 package CRC failed")
        beta = {name: archive.read(name) for name in archive.namelist()}
    boot, boot_report = merge_beta_ramdisk(
        "boot.img", (STOCK_317 / "boot.img").read_bytes(),
        beta["boot.img"], (FM_STOCK / "boot.img").read_bytes())
    recovery, recovery_report = merge_beta_ramdisk(
        "recovery.img", (STOCK_317 / "recovery.img").read_bytes(),
        beta["recovery.img"], (FM_STOCK / "recovery.img").read_bytes())
    system, system_report = build_system()
    payloads = {
        "MT6582_Android_scatter.txt": five_target_scatter(
            (FM_STOCK / "MT6582_Android_scatter.txt").read_bytes()),
        "lk.bin": (beta["lk.bin"] if USE_ACCEPTED_BETA_V2_BOOT_PRESENTATION
                   else (FM_STOCK / "lk.bin").read_bytes()),
        "boot.img": boot,
        "recovery.img": recovery,
        "logo.bin": (beta["logo.bin"] if USE_ACCEPTED_BETA_V2_BOOT_PRESENTATION
                     else (FM_STOCK / "logo.bin").read_bytes()),
        "system.img": system,
    }
    enabled_contract = {
        "UBOOT": {"file_name": "lk.bin", "linear_start_addr": "0x3120000",
                  "physical_start_addr": "0x1d20000", "partition_size": "0x60000",
                  "region": "EMMC_USER"},
        "BOOTIMG": {"file_name": "boot.img", "linear_start_addr": "0x3180000",
                    "physical_start_addr": "0x1d80000", "partition_size": "0x1000000",
                    "region": "EMMC_USER"},
        "RECOVERY": {"file_name": "recovery.img", "linear_start_addr": "0x4180000",
                     "physical_start_addr": "0x2d80000", "partition_size": "0x1000000",
                     "region": "EMMC_USER"},
        "LOGO": {"file_name": "logo.bin", "linear_start_addr": "0x5800000",
                 "physical_start_addr": "0x4400000", "partition_size": "0x300000",
                 "region": "EMMC_USER"},
        "ANDROID": {"file_name": "system.img", "linear_start_addr": "0x6580000",
                    "physical_start_addr": "0x5180000", "partition_size": "0x33400000",
                    "region": "EMMC_USER"},
    }
    manifest = {
        "schema": 2,
        "status": "PHYSICAL TEST CANDIDATE - NOT RELEASE APPROVED",
        "product_identity": {"model": "Y2", "product": "Innioasis Y2",
                             "project": "eastaeon82_wet_kk", "soc": "MT6582"},
        "build_identity": {
            "build_id": BUILD_ID,
            "rockbox_parent_commit": EXPECTED_PARENT.lower(),
            "rockbox_candidate_commit": subprocess.run(
                ["git", "-C", str(SUBMODULE), "rev-parse", "HEAD"], check=True,
                capture_output=True, text=True).stdout.strip(),
            "version_code": VERSION_CODE,
        },
        "source": {
            "accepted_beta_v2_update_only_sha256": BETA_V2_SHA256.lower(),
            "official_fm_stock_3.2.0_archive_sha256": OFFICIAL_ARCHIVE_SHA256.lower(),
            "official_fm_stock_3.2.0_system_raw_sha256": FM_RAW_SHA256.lower(),
            "boot_presentation_source": (
                "accepted Beta V2 UBOOT/LOGO"
                if USE_ACCEPTED_BETA_V2_BOOT_PRESENTATION
                else "official FM Stock 3.2.0 UBOOT/LOGO"
            ),
        },
        "enabled_partitions": enabled_contract,
        "files": {name: {"sha256": data_hash(data).lower(), "size": len(data)}
                  for name, data in payloads.items()},
        "image_contract": {
            "system_format": "Android sparse",
            "system_sparse_sha256": data_hash(system).lower(),
            "system_decoded_sha256": system_report["raw_sha256"].lower(),
            "system_decoded_size": 859832320,
            "write_lengths": {
                "UBOOT": hex(len(payloads["lk.bin"])),
                "BOOTIMG": hex(len(boot)),
                "RECOVERY": hex(len(recovery)),
                "LOGO": hex(len(payloads["logo.bin"])),
                "ANDROID": "0x33400000",
            },
        },
        "installer_contract": {
            "class": "state-preserving update-only physical test",
            "format_all_permitted": False,
            "erase_omitted_partitions_permitted": False,
            "post_write_verification_required": True,
        },
        "supported_baselines": [
            "physically accepted Beta V2 P17",
            "official FM Stock 3.2.0 after separate baseline qualification",
        ],
        "verification_contract": {
            "automatic_retry": False,
            "prewrite": "logical EMMC_USER MBR at 0x01400000 length 0x200",
            "postwrite": "five-range readback; sparse-aware ANDROID filesystem/content verification",
        },
        "development_contract": {
            "only_feature_gate": "FM radio through signed Stock 3.2.0 frontend",
            "preserved_targets": ["PRELOADER", "MBR", "EBR1", "SEC_RO",
                                  "EBR2", "CACHE", "USRDATA"],
            "removed_failed_experiments": [
                "manual antenna forcing", "manual FM stream/device gain writes",
                "custom FM frontend", "FM side-key input grab", "theme/MMKV edits",
                "seeded FM preferences", "generic FM application fallback",
            ],
            "boot": boot_report, "recovery": recovery_report,
            "system": system_report,
        },
        "physical_status": "not tested",
        "publication_authorized": False,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    payloads["UPDATE-MANIFEST.json"] = manifest_bytes
    sums = "".join(
        f"{data_hash(payloads[name]).lower()}  {name}\n"
        for name in sorted(PACKAGE_MEMBERS)
    ).encode("ascii")
    payloads["SHA256SUMS.txt"] = sums
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt"):
            archive.writestr(zip_info(name), payloads[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V2.5 package CRC failed")
    package_hash = file_hash(OUT)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_bytes(manifest_bytes)
    with zipfile.ZipFile(OUT) as archive:
        writer_members = [
            {"name": info.filename, "size": info.file_size,
             "sha256": data_hash(archive.read(info)).lower()}
            for info in archive.infolist()
        ]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": package_hash.lower(),
                   "member_count": len(writer_members)},
        "members": writer_members,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "READY_FOR_OFFLINE_VALIDATION_ONLY",
        "package": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": package_hash, "manifest": str(MANIFEST),
        "writer_manifest": str(WRITER_MANIFEST),
        "write_targets": list(WRITE_TARGETS), "device_accessed": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
