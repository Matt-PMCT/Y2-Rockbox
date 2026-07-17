#!/system/bin/sh

BUILD="y2-v52-observable-routes"
ROUTE="$1"
ACTION="org.rockbox.y2.FIRMWARE_ROUTE"
DATA_ROOT="/data/local/tmp/Y2_V52_DEBUG"
MAX_SECONDS=1200
SAMPLE_SECONDS=15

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
    echo "Y2 V52 persistent route diagnostics"
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "internal_output=$OUT"
    echo "capture_window_seconds=$MAX_SECONDS"
    echo "sample_interval_seconds=$SAMPLE_SECONDS"
    echo "selection_owner=LK keypad matrix plus selected boot ramdisk"
    echo "stock_home_owner=official Innioasis launcher; Rockbox HOME registration absent"
    echo "no_key=stock via normal boot.img init.rc"
    echo "volume_down=rockbox via RECOVERY_BOOT and recovery.img init.rc"
    echo "volume_up=settings via FACTORY_BOOT and boot.img factory_init.rc"
    echo "both_volume_keys=fastboot safety route"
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
pm path org.rockbox > "$OUT/05-rockbox-package.txt" 2>&1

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
}

copy_to_shared_storage() {
    TARGET="$1"
    if mount | grep " $TARGET " >/dev/null 2>&1; then
        SHARED="$TARGET/Y2_V52_DEBUG/$SESSION"
        MARKER="$TARGET/y2_v52_"$ROUTE"_latest.txt"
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
        echo "power_state=$(cat /sys/power/state 2>/dev/null)"
        echo "lcd_brightness=$(cat /sys/class/leds/lcd-backlight/brightness 2>/dev/null)"
        echo "--- power focus ---"
        dumpsys power 2>/dev/null | grep -Ei "Wakefulness|Display Power|mScreenOn|mUserActivitySummary|mWakeLockSummary|Wake Locks"
        echo "--- window focus ---"
        dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp"
        echo "--- activity focus ---"
        dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity" | head -n 8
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
    } >> "$OUT/30-power-snapshots.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dumpsys display
        echo "--- window ---"
        dumpsys window windows
    } >> "$OUT/31-display-window-snapshots.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dumpsys activity activities
        echo "--- processes ---"
        ps
        echo "--- Rockbox package ---"
        dumpsys package org.rockbox
    } >> "$OUT/32-activity-process-snapshots.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        getprop
        echo "--- android_usb ---"
        for FILE in idVendor idProduct functions enable state; do
            echo "$FILE=$(cat /sys/class/android_usb/android0/$FILE 2>/dev/null)"
        done
        echo "--- dumpsys usb ---"
        dumpsys usb
        echo "--- mounts ---"
        mount
        echo "--- df ---"
        df
    } >> "$OUT/33-usb-storage-snapshots.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        echo "--- proc wakelocks ---"
        cat /proc/wakelocks
        echo "--- wakeup sources ---"
        cat /d/wakeup_sources
        echo "--- alarms ---"
        dumpsys alarm
    } >> "$OUT/34-wakelock-alarm-snapshots.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dmesg
    } >> "$OUT/35-dmesg-snapshots.txt" 2>&1
}

ATTEMPT=0
while [ "$ATTEMPT" -lt 30 ]; do
    if pm path org.rockbox 2>/dev/null | grep '^package:' >/dev/null 2>&1; then
        break
    fi
    ATTEMPT=$(expr "$ATTEMPT" + 1)
    sleep 1
done

{
    echo "date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "package_wait_attempts=$ATTEMPT"
    echo "command=am broadcast -a $ACTION --es route $ROUTE"
    am broadcast -a "$ACTION" --es route "$ROUTE"
    echo "result=$?"
} > "$OUT/06-route-dispatch.txt" 2>&1

ELAPSED=0
while [ "$ELAPSED" -le "$MAX_SECONDS" ]; do
    capture_light_sample "$ELAPSED"
    case "$ELAPSED" in
        0|15|30|60|120|180|300|600|900|1200)
            capture_full_snapshot "elapsed-$ELAPSED"
            ;;
    esac
    case "$ELAPSED" in
        15|60|120|180|300|600|900|1200)
            copy_all_storage
            ;;
    esac
    sleep "$SAMPLE_SECONDS"
    ELAPSED=$(expr "$ELAPSED" + "$SAMPLE_SECONDS")
done

kill "$INPUT_PID" >/dev/null 2>&1
kill "$LOGCAT_PID" >/dev/null 2>&1
wait "$INPUT_PID" >/dev/null 2>&1
wait "$LOGCAT_PID" >/dev/null 2>&1
copy_support_logs
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "completed_date=$(date 2>/dev/null)"
    echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$OUT/99-capture-complete.txt"
copy_all_storage
sync
exit 0
