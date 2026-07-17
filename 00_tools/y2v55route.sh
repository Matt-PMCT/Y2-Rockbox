#!/system/bin/sh

BUILD="y2-v55-native-readiness-route"
ROUTE="$1"
ACTION="org.rockbox.y2.FIRMWARE_ROUTE"
DATA_ROOT="/data/local/tmp/Y2_V55_DEBUG"
INHERITED_V54_ROOT="/data/local/tmp/Y2_V54_DEBUG"
MAX_SECONDS=1200
SAMPLE_SECONDS=5
MAX_READINESS_ATTEMPTS=90
STORAGE_SPIN_LIMIT=100000
MAX_BROADCAST_ATTEMPTS=5

STAMP=$(date +%Y%m%d-%H%M%S 2>/dev/null)
if [ -z "$STAMP" ]; then
    STAMP="boot"
fi
BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null | cut -c1-8)
if [ -z "$BOOT_ID" ]; then
    BOOT_ID="noid"
fi
SESSION="$STAMP-$ROUTE-$BOOT_ID-$$"
OUT="$DATA_ROOT/$SESSION"

mkdir -p "$OUT"
chmod 0755 "$DATA_ROOT" "$OUT"
setprop y2.firmware.route "$ROUTE"

{
    echo "Y2 V55 native-readiness route diagnostics"
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "internal_output=$OUT"
    echo "capture_window_seconds=$MAX_SECONDS"
    echo "sample_interval_seconds=$SAMPLE_SECONDS"
    echo "selection_owner=LK keypad matrix plus selected recovery ramdisk"
    echo "readiness=native Binder package/activity checks plus mounted Rockbox storage"
    echo "java_pm_probe=absent"
    echo "date=$(date 2>/dev/null)"
    echo "uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "id=$(id 2>/dev/null)"
    echo "selinux=$(getenforce 2>/dev/null)"
    echo "ro.bootmode=$(getprop ro.bootmode 2>/dev/null)"
    echo "ro.factorytest=$(getprop ro.factorytest 2>/dev/null)"
    echo "sys.boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
    echo "sys.usb.config=$(getprop sys.usb.config 2>/dev/null)"
    echo "sys.usb.state=$(getprop sys.usb.state 2>/dev/null)"
} > "$OUT/00-summary.txt" 2>&1

cat /proc/cmdline > "$OUT/01-proc-cmdline.txt" 2>&1
getprop > "$OUT/02-getprop-initial.txt" 2>&1
cat /proc/bootprof > "$OUT/03-bootprof.txt" 2>&1
cat /proc/lk_env > "$OUT/04-lk-env.txt" 2>&1
touch "$OUT/05-native-readiness.txt"
chmod 0644 "$OUT"/*.txt

echo "$SESSION" > "$DATA_ROOT/latest-session.txt"
echo "$OUT" > "$DATA_ROOT/latest-session-path.txt"
chmod 0644 "$DATA_ROOT/latest-session.txt" "$DATA_ROOT/latest-session-path.txt"

logcat -v threadtime -f "$OUT/20-logcat-live.txt" >/dev/null 2>&1 &
LOGCAT_PID=$!
getevent -lt > "$OUT/21-input-events-live.txt" 2>&1 &
INPUT_PID=$!

copy_support_logs() {
    for FILE in "$DATA_ROOT"/guard-*.txt "$DATA_ROOT"/usb-*.txt; do
        if [ -f "$FILE" ]; then
            cp "$FILE" "$OUT/" 2>/dev/null
        fi
    done
    if [ -f "$INHERITED_V54_ROOT/guard-rockbox.txt" ]; then
        cp "$INHERITED_V54_ROOT/guard-rockbox.txt" \
            "$OUT/inherited-v54-guard-rockbox.txt" 2>/dev/null
    fi
    if [ -f "$INHERITED_V54_ROOT/usb-rockbox.txt" ]; then
        cp "$INHERITED_V54_ROOT/usb-rockbox.txt" \
            "$OUT/inherited-v54-usb-rockbox.txt" 2>/dev/null
    fi
}

copy_to_shared_storage() {
    TARGET="$1"
    if mount | grep " $TARGET " >/dev/null 2>&1; then
        SHARED="$TARGET/Y2_V55_DEBUG/$SESSION"
        MARKER="$TARGET/y2_v55_"$ROUTE"_latest.txt"
        mkdir -p "$SHARED"
        copy_support_logs
        cp "$OUT"/*.txt "$SHARED/" 2>/dev/null
        {
            echo "build=$BUILD"
            echo "route=$ROUTE"
            echo "session=$SESSION"
            echo "shared_copy=$SHARED"
            echo "copied_date=$(date 2>/dev/null)"
            echo "copied_uptime=$(cat /proc/uptime 2>/dev/null)"
        } > "$MARKER"
        chmod 0644 "$SHARED"/*.txt "$MARKER" 2>/dev/null
        echo "date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET result=copied path=$SHARED" >> "$OUT/23-copy-events.txt"
    else
        echo "date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET result=not-mounted" >> "$OUT/23-copy-events.txt"
    fi
}

copy_all_storage() {
    copy_to_shared_storage /storage/sdcard0
    copy_to_shared_storage /storage/sdcard1
    chmod 0644 "$OUT"/*.txt 2>/dev/null
    sync
}

stop_live_capture() {
    kill "$INPUT_PID" >/dev/null 2>&1
    kill "$LOGCAT_PID" >/dev/null 2>&1
    wait "$INPUT_PID" >/dev/null 2>&1
    wait "$LOGCAT_PID" >/dev/null 2>&1
}

finish_early() {
    REASON="$1"
    stop_live_capture
    copy_support_logs
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "session=$SESSION"
        echo "completion=fail-safe"
        echo "reason=$REASON"
        echo "completed_date=$(date 2>/dev/null)"
        echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$OUT/99-capture-complete.txt"
    copy_all_storage
    sync
    exit 0
}

capture_light_sample() {
    ELAPSED="$1"
    {
        echo "===== sample elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        echo "route=$(getprop y2.firmware.route 2>/dev/null)"
        echo "boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
        echo "usb_config=$(getprop sys.usb.config 2>/dev/null)"
        echo "usb_state=$(getprop sys.usb.state 2>/dev/null)"
        echo "usb_kernel_state=$(cat /sys/class/android_usb/android0/state 2>/dev/null)"
        echo "usb_functions=$(cat /sys/class/android_usb/android0/functions 2>/dev/null)"
        echo "lcd_brightness=$(cat /sys/class/leds/lcd-backlight/brightness 2>/dev/null)"
        echo "--- power focus ---"
        dumpsys power 2>/dev/null | grep -Ei "Wakefulness|Display Power|mScreenOn|mUserActivitySummary|mWakeLockSummary|Wake Locks"
        echo "--- window focus ---"
        dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp"
        echo "--- activity focus ---"
        dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity"
        echo "--- relevant processes ---"
        ps 2>/dev/null | grep -E "org.rockbox|com.innioasis.y2|adbd" | grep -v grep
        echo "--- storage mounts ---"
        mount 2>/dev/null | grep -E "/storage|sdcard|vold"
        echo
    } >> "$OUT/22-state-timeline.txt" 2>&1
}

capture_full_snapshot() {
    LABEL="$1"
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dumpsys power
        echo "--- display/window ---"
        dumpsys display
        dumpsys window windows
    } >> "$OUT/30-power-display-window.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dumpsys activity activities
        echo "--- processes ---"
        ps
        echo "--- Rockbox package ---"
        dumpsys package org.rockbox
    } >> "$OUT/31-activity-process-package.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        getprop
        echo "--- android_usb ---"
        for FILE in idVendor idProduct functions enable state; do
            echo "$FILE=$(cat /sys/class/android_usb/android0/$FILE 2>/dev/null)"
        done
        echo "--- mounts ---"
        mount
        echo "--- df ---"
        df
    } >> "$OUT/32-usb-storage.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dmesg
    } >> "$OUT/33-dmesg.txt" 2>&1
}

rockbox_storage_is_mounted() {
    while read MOUNT_DEVICE MOUNT_TARGET MOUNT_REST; do
        if [ "$MOUNT_TARGET" = "/storage/sdcard0" ]; then
            return 0
        fi
    done < /proc/mounts
    return 1
}

READINESS_LOG="$OUT/05-native-readiness.txt"
READINESS_ATTEMPT=0
SERVICES_READY=0
while [ "$READINESS_ATTEMPT" -lt "$MAX_READINESS_ATTEMPTS" ]; do
    PACKAGE_SERVICE=0
    ACTIVITY_SERVICE=0
    ROUTE_RECEIVER=0
    ROCKBOX_STORAGE=0

    if service check package 2>&1 | grep -F "found" >/dev/null 2>&1; then
        PACKAGE_SERVICE=1
    fi
    if service check activity 2>&1 | grep -F "found" >/dev/null 2>&1; then
        ACTIVITY_SERVICE=1
    fi
    if [ "$PACKAGE_SERVICE" -eq 1 ] && \
       dumpsys package org.rockbox 2>/dev/null | \
       grep -F "org.rockbox/.Y2FirmwareRouteReceiver" >/dev/null 2>&1; then
        ROUTE_RECEIVER=1
    fi
    if rockbox_storage_is_mounted; then
        ROCKBOX_STORAGE=1
    fi

    {
        echo "attempt=$READINESS_ATTEMPT date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) package_service=$PACKAGE_SERVICE activity_service=$ACTIVITY_SERVICE route_receiver=$ROUTE_RECEIVER rockbox_storage=$ROCKBOX_STORAGE boot_completed=$(getprop sys.boot_completed 2>/dev/null) bootanim_exit=$(getprop service.bootanim.exit 2>/dev/null)"
    } >> "$READINESS_LOG"
    chmod 0644 "$READINESS_LOG"

    if [ "$PACKAGE_SERVICE" -eq 1 ] && \
       [ "$ACTIVITY_SERVICE" -eq 1 ] && \
       [ "$ROUTE_RECEIVER" -eq 1 ]; then
        SERVICES_READY=1
        break
    fi

    case "$READINESS_ATTEMPT" in
        0|5|10|15|20|30|45|60|75)
            copy_all_storage
            ;;
    esac
    READINESS_ATTEMPT=$(expr "$READINESS_ATTEMPT" + 1)
    sleep 1
done

if [ "$SERVICES_READY" -ne 1 ]; then
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "readiness=native-service-timeout"
        echo "readiness_attempts=$READINESS_ATTEMPT"
        echo "action=exit-without-broadcast-or-stock-cleanup"
        echo "date=$(date 2>/dev/null)"
        echo "uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$OUT/06-route-dispatch.txt"
    copy_all_storage
    finish_early "native-readiness-timeout"
fi

STORAGE_SPIN=0
ROCKBOX_STORAGE=0
while [ "$STORAGE_SPIN" -lt "$STORAGE_SPIN_LIMIT" ]; do
    if rockbox_storage_is_mounted; then
        ROCKBOX_STORAGE=1
        break
    fi
    STORAGE_SPIN=$((STORAGE_SPIN + 1))
done
{
    echo "storage_spin_attempts=$STORAGE_SPIN storage_ready=$ROCKBOX_STORAGE date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
} >> "$READINESS_LOG"
chmod 0644 "$READINESS_LOG"

if [ "$ROCKBOX_STORAGE" -ne 1 ]; then
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "readiness=rockbox-storage-timeout"
        echo "storage_spin_attempts=$STORAGE_SPIN"
        echo "action=exit-without-broadcast-or-stock-cleanup"
        echo "date=$(date 2>/dev/null)"
        echo "uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$OUT/06-route-dispatch.txt"
    copy_all_storage
    finish_early "native-storage-timeout"
fi

DISPATCH_LOG="$OUT/06-route-dispatch.txt"
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "readiness=proven"
    echo "readiness_attempts=$READINESS_ATTEMPT"
    echo "storage_spin_attempts=$STORAGE_SPIN"
    echo "date=$(date 2>/dev/null)"
    echo "uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "command=am broadcast -a $ACTION --es route $ROUTE"
} > "$DISPATCH_LOG"
chmod 0644 "$DISPATCH_LOG"
copy_all_storage

BROADCAST_ATTEMPT=0
BROADCAST_OK=0
while [ "$BROADCAST_ATTEMPT" -lt "$MAX_BROADCAST_ATTEMPTS" ]; do
    TEMP_RESULT="$OUT/.broadcast-result.txt"
    am broadcast -a "$ACTION" --es route "$ROUTE" > "$TEMP_RESULT" 2>&1
    RESULT=$?
    {
        echo "broadcast_attempt=$BROADCAST_ATTEMPT result=$RESULT date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
        cat "$TEMP_RESULT"
    } >> "$DISPATCH_LOG"
    if [ "$RESULT" -eq 0 ] && \
       grep -F "Broadcast completed" "$TEMP_RESULT" >/dev/null 2>&1; then
        BROADCAST_OK=1
        rm -f "$TEMP_RESULT"
        break
    fi
    rm -f "$TEMP_RESULT"
    copy_all_storage
    BROADCAST_ATTEMPT=$(expr "$BROADCAST_ATTEMPT" + 1)
    sleep 1
done

if [ "$BROADCAST_OK" -ne 1 ]; then
    {
        echo "dispatch=failed"
        echo "action=exit-without-stock-cleanup"
    } >> "$DISPATCH_LOG"
    copy_all_storage
    finish_early "route-broadcast-failed"
fi

{
    echo "dispatch=success"
    echo "successful_broadcast_attempt=$BROADCAST_ATTEMPT"
} >> "$DISPATCH_LOG"
copy_all_storage

ELAPSED=0
while [ "$ELAPSED" -le "$MAX_SECONDS" ]; do
    capture_light_sample "$ELAPSED"
    case "$ELAPSED" in
        0|5|10|15|30|60|120|180|300|600|900|1200)
            capture_full_snapshot "elapsed-$ELAPSED"
            copy_all_storage
            ;;
    esac
    sleep "$SAMPLE_SECONDS"
    ELAPSED=$(expr "$ELAPSED" + "$SAMPLE_SECONDS")
done

stop_live_capture
copy_support_logs
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "completion=full-window"
    echo "completed_date=$(date 2>/dev/null)"
    echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$OUT/99-capture-complete.txt"
copy_all_storage
sync
exit 0
