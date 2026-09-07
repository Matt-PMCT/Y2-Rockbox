#!/usr/bin/env python3
"""Build FM Stage 2 V8 after the first physical FM launch diagnosis.

V8 keeps the Stock 3.2.0 kernel, system and signed FM frontend, restores the
accepted Beta V2 LK/logo presentation, gives the init broker a complete Android
runtime environment, bounds every content-provider client, and narrows the
existing hidden-Stock suppression to an authenticated FM-only session.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "fm_stage2_v2", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v2.py")
V2 = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(V2)
BASE = V2.BASE
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v8"
BASE.BUILD_ID = BUILD_ID
BASE.VERSION_CODE = 135
BASE.EXPECTED_PARENT = "E39601BB26A311F44D88029F787ED2EB14399D76"
BASE.USE_ACCEPTED_BETA_V2_BOOT_PRESENTATION = True
BASE.WORK = ROOT / f"build-intermediates/{BUILD_ID}"
BASE.APK = (ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
            f"rockbox-y2-{BUILD_ID}.apk")
BASE.FULL = (ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
             f"rockbox-y2-{BUILD_ID}-full.zip")
BASE.OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
BASE.REPORT = BASE.WORK / "build-report.json"
BASE.MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
BASE.WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"

CANONICAL_ENV = '''CANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"
BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"
BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"
ANDROID_ROOT="/system"
ANDROID_DATA="/data"
ANDROID_STORAGE="/storage"
export BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE
'''


def replace_once(text: str, before: str, after: str, label: str) -> str:
    if text.count(before) != 1:
        raise RuntimeError(f"{label} anchor count was {text.count(before)}")
    return text.replace(before, after, 1)


ORIGINAL_BROKER_PATCH = BASE.patch_system_broker


def patch_system_broker_v8(source: bytes) -> bytes:
    text = ORIGINAL_BROKER_PATCH(source).decode("ascii")
    text = replace_once(
        text,
        'READINESS_PROPERTY="y2.boot_save.ready"\n\nACTION="$1"\n',
        'READINESS_PROPERTY="y2.boot_save.ready"\n'
        'FM_EXPORT_ROOTS="/storage/sdcard0 /storage/sdcard1"\n'
        'CONTENT_TIMEOUT_TICKS=50\n\n' + CANONICAL_ENV + '\nACTION="$1"\n',
        "broker environment",
    )
    bounded = r'''bounded_content() {
    CONTENT_OUTPUT="/data/local/tmp/.y2-content-$$.txt"
    rm -f "$CONTENT_OUTPUT"
    "$CONTENT" "$@" > "$CONTENT_OUTPUT" 2>&1 &
    CONTENT_PID=$!
    CONTENT_WAIT=0
    while kill -0 "$CONTENT_PID" 2>/dev/null; do
        if [ "$CONTENT_WAIT" -ge "$CONTENT_TIMEOUT_TICKS" ]; then
            kill "$CONTENT_PID" 2>/dev/null
            /system/bin/toolbox sleep 0.1
            kill -9 "$CONTENT_PID" 2>/dev/null
            wait "$CONTENT_PID" 2>/dev/null
            cat "$CONTENT_OUTPUT" 2>/dev/null
            rm -f "$CONTENT_OUTPUT"
            return 124
        fi
        /system/bin/toolbox sleep 0.1
        CONTENT_WAIT=$((CONTENT_WAIT + 1))
    done
    wait "$CONTENT_PID" 2>/dev/null
    CONTENT_EXIT=$?
    cat "$CONTENT_OUTPUT" 2>/dev/null
    rm -f "$CONTENT_OUTPUT"
    return "$CONTENT_EXIT"
}

export_fm_log() {
    for FM_EXPORT_ROOT in $FM_EXPORT_ROOTS; do
        if grep -F " $FM_EXPORT_ROOT " /proc/mounts >/dev/null 2>&1; then
            FM_EXPORT="$FM_EXPORT_ROOT/y2_beta_v25_fm_v8_root_broker-$EXPECTED_BOOT_ID.txt"
            cp "$LOG" "$FM_EXPORT.tmp" 2>/dev/null \
                && chmod 0644 "$FM_EXPORT.tmp" 2>/dev/null \
                && mv "$FM_EXPORT.tmp" "$FM_EXPORT" 2>/dev/null
        fi
    done
}

'''
    text = replace_once(text, "log_event() {\n", bounded + "log_event() {\n",
                        "bounded content helper")
    text = replace_once(
        text,
        '    chmod 0644 "$LOG"\n}\n\nread_kv() {',
        '    chmod 0644 "$LOG"\n    export_fm_log\n}\n\nread_kv() {',
        "continuous FM log export",
    )
    text = text.replace('"$CONTENT" query', 'bounded_content query')
    text = text.replace('"$CONTENT" insert', 'bounded_content insert')
    text = text.replace('"$CONTENT" delete', 'bounded_content delete')
    text = replace_once(
        text,
        'case "$FM_REQUEST_ID" in ""|*[!0-9]*) FM_VALID=0 ;; esac',
        'case "$FM_REQUEST_ID" in ""|0|0*|*[!0-9]*) FM_VALID=0 ;; esac',
        "canonical FM request ID",
    )
    if any(token in text for token in (
            '"$CONTENT" query', '"$CONTENT" insert', '"$CONTENT" delete')):
        raise RuntimeError("unbounded content invocation remains")
    return text.encode("ascii")


BASE.patch_system_broker = patch_system_broker_v8


def patch_presentation_guard(source: bytes) -> bytes:
    text = source.decode("ascii")
    anchor = "ROCKBOX_MEDIA_RECEIVER='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'\n"
    text = replace_once(text, anchor, anchor + CANONICAL_ENV,
                        "presentation broker environment")
    text = text.replace("y2-beta-v2.5-stock-3.2.0-stage1-v3-direct-title-ready",
                        "y2-beta-v2.5-fm-stock-3.2.0-v8-runtime-env")
    return text.encode("ascii")


def patch_usb_guard(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = text.replace("y2-beta2-p15-v3-active-rockbox-usb-stock-suppression",
                        "y2-beta-v2.5-fm-v8-authenticated-fm-exception")
    text = replace_once(
        text,
        'STOCK_PROCESS_PATTERN="[c]om.innioasis.y2"\nSUPPRESSION_COUNT=0\n',
        'STOCK_PROCESS_PATTERN="[c]om.innioasis.y2"\n'
        'FM_ACTIVITY="com.innioasis.y2/com.innioasis.y1.fm.FMMainActivity"\n'
        'SUPPRESSION_COUNT=0\nFM_ALLOW_LOGGED=0\n',
        "FM guard constants",
    )
    fm_policy = r'''
fm_session_allows_stock() {
    FM_SESSION_FILE="$DATA_ROOT/fm-session-$BOOT_ID.txt"
    [ -r "$FM_SESSION_FILE" ] || return 1
    set -- $(ls -ln "$FM_SESSION_FILE" 2>/dev/null)
    [ "$1" = "-rw-------" ] || return 1
    [ "$2" = "0" ] && [ "$3" = "0" ] || return 1
    [ "$(read_kv "$FM_SESSION_FILE" version)" = "1" ] || return 1
    [ "$(read_kv "$FM_SESSION_FILE" boot_id)" = "$BOOT_ID" ] || return 1
    [ "$(read_kv "$FM_SESSION_FILE" component)" = "$FM_ACTIVITY" ] || return 1
    FM_SESSION_REQUEST=$(read_kv "$FM_SESSION_FILE" request_id)
    case "$FM_SESSION_REQUEST" in ""|0|0*|*[!0-9]*) return 1 ;; esac
    FM_SESSION_STATE=$(read_kv "$FM_SESSION_FILE" state)
    case "$FM_SESSION_STATE" in
        launched)
            dumpsys activity activities 2>/dev/null \
                | grep -F "mFocusedActivity:" \
                | grep -F " $FM_ACTIVITY " >/dev/null 2>&1
            return $?
            ;;
        launch-intent)
            FM_UPTIME=$(cat /proc/uptime 2>/dev/null)
            FM_UPTIME_SECONDS=${FM_UPTIME%%.*}
            case "$FM_UPTIME_SECONDS" in ""|*[!0-9]*) return 1 ;; esac
            FM_AGE_UPPER_MS=$((((FM_UPTIME_SECONDS + 1) * 1000 - 1) - FM_SESSION_REQUEST))
            [ "$FM_AGE_UPPER_MS" -ge 0 ] && [ "$FM_AGE_UPPER_MS" -le 15000 ]
            return $?
            ;;
        *) return 1 ;;
    esac
}

'''
    text = replace_once(text, "suppress_hidden_stock() {\n",
                        fm_policy + "suppress_hidden_stock() {\n",
                        "FM session policy")
    text = replace_once(
        text,
        '    if ps | grep "$STOCK_PROCESS_PATTERN" >/dev/null 2>&1; then\n'
        '        SUPPRESSION_OUTPUT=$(am force-stop "$STOCK_PACKAGE" 2>&1)\n',
        '    if ps | grep "$STOCK_PROCESS_PATTERN" >/dev/null 2>&1; then\n'
        '        if fm_session_allows_stock; then\n'
        '            if [ "$FM_ALLOW_LOGGED" -eq 0 ]; then\n'
        '                log_event "usb=$STATE action=allow-authenticated-fm-session request_id=$FM_SESSION_REQUEST state=$FM_SESSION_STATE component=$FM_ACTIVITY"\n'
        '                FM_ALLOW_LOGGED=1\n'
        '            fi\n'
        '            return 0\n'
        '        fi\n'
        '        FM_ALLOW_LOGGED=0\n'
        '        SUPPRESSION_OUTPUT=$(am force-stop "$STOCK_PACKAGE" 2>&1)\n',
        "FM-only suppression exception",
    )
    return text.encode("ascii")


ORIGINAL_MERGE = BASE.merge_beta_ramdisk


def merge_with_v8_runtime(name: str, old_stock: bytes, beta: bytes,
                          fm_stock: bytes):
    image, report = ORIGINAL_MERGE(name, old_stock, beta, fm_stock)
    parts, header, entries = BASE.parse_ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    changes = {}
    for path, patcher in (
        ("sbin/y2v40routeguard.sh", patch_presentation_guard),
        ("sbin/y2v39usbguard.sh", patch_usb_guard),
    ):
        before = entry_map[path]["data"]
        after = patcher(before)
        entry_map[path]["data"] = after
        entry_map[path]["mode"] = 0o100750
        changes[path] = {"before_sha256": BASE.data_hash(before),
                         "after_sha256": BASE.data_hash(after)}
    rebuilt = BASE.BOOT_TOOLS.build_boot_image(
        parts, BASE.BOOT_TOOLS.build_mtk_ramdisk(
            header, BASE.BOOT_TOOLS.build_cpio_newc(entries)))
    final_parts, _header, final_entries = BASE.parse_ramdisk(rebuilt)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in changes:
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name} V8 runtime patch readback failed: {path}")
    if final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{name} V8 runtime patch changed Stock 3.2 kernel")
    report["v8_runtime_repairs"] = changes
    return rebuilt, report


BASE.merge_beta_ramdisk = merge_with_v8_runtime


if __name__ == "__main__":
    BASE.main()
