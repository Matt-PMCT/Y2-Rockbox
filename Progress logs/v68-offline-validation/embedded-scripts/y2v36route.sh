#!/system/bin/sh

BUILD="y2-v68-clean-scan-display-return"
ROUTE="$1"
ACTION="org.rockbox.y2.FIRMWARE_ROUTE"
DATA_ROOT="/data/local/tmp/Y2_V68_DEBUG"
INHERITED_V58_ROOT="/data/local/tmp/Y2_V58_DEBUG"
INHERITED_V57_ROOT="/data/local/tmp/Y2_V57_DEBUG"
INHERITED_V56_ROOT="/data/local/tmp/Y2_V56_DEBUG"
INHERITED_V55_ROOT="/data/local/tmp/Y2_V55_DEBUG"
INHERITED_V54_ROOT="/data/local/tmp/Y2_V54_DEBUG"
CAPTURE_SECONDS=300
MAX_READINESS_ATTEMPTS=90
MAX_EARLY_DISPATCH_ATTEMPTS=2
MAX_BOOT_COMPLETED_WAIT=90
CANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"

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
esac

STAMP=$(date +%Y%m%d-%H%M%S 2>/dev/null)
if [ -z "$STAMP" ]; then
    STAMP="boot"
fi
BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
if [ -z "$BOOT_ID" ]; then
    BOOT_ID="noid"
fi
SESSION="$STAMP-$ROUTE-route-$BOOT_ID-$$"
OUT="$DATA_ROOT/$SESSION"

mkdir -p "$OUT"
chmod 0755 "$DATA_ROOT" "$OUT"
setprop y2.firmware.route "$ROUTE"

INHERITED_BOOTCLASSPATH="$BOOTCLASSPATH"
INHERITED_BOOTCLASSPATH_EX="$BOOTCLASSPATH_EX"
INHERITED_ANDROID_ROOT="$ANDROID_ROOT"
ENVIRONMENT_REPAIRED=0
if [ "$BOOTCLASSPATH" != "$CANONICAL_BOOTCLASSPATH" ]; then
    BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"
    export BOOTCLASSPATH
    ENVIRONMENT_REPAIRED=1
fi
if [ -z "$BOOTCLASSPATH_EX" ]; then
    BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"
    export BOOTCLASSPATH_EX
    ENVIRONMENT_REPAIRED=1
fi
if [ -z "$ANDROID_ROOT" ]; then
    ANDROID_ROOT="/system"
    export ANDROID_ROOT
    ENVIRONMENT_REPAIRED=1
fi
if [ -z "$ANDROID_DATA" ]; then
    ANDROID_DATA="/data"
    export ANDROID_DATA
    ENVIRONMENT_REPAIRED=1
fi
if [ -z "$ANDROID_STORAGE" ]; then
    ANDROID_STORAGE="/storage"
    export ANDROID_STORAGE
    ENVIRONMENT_REPAIRED=1
fi

{
    echo "Y2 V68 BOOTCLASSPATH-repaired bounded route diagnostics"
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "internal_output=$OUT"
    echo "capture_window_seconds=$CAPTURE_SECONDS"
    echo "selection_owner=LK keypad matrix plus selected recovery ramdisk"
    echo "start_trigger=post-fs-data"
    echo "readiness=native Binder receiver registration; storage is observed but not a dispatch blocker"
    echo "fallback=one bounded boot-complete dispatch after two bounded early failures"
    echo "counter_implementation=shell built-in arithmetic only"
    echo "date=$(date 2>/dev/null)"
    echo "uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "id=$(id 2>/dev/null)"
    echo "selinux=$(getenforce 2>/dev/null)"
    echo "ro.bootmode=$(getprop ro.bootmode 2>/dev/null)"
    echo "ro.factorytest=$(getprop ro.factorytest 2>/dev/null)"
    echo "sys.boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
    echo "service.bootanim.exit=$(getprop service.bootanim.exit 2>/dev/null)"
} > "$OUT/00-summary.txt" 2>&1

cat /proc/cmdline > "$OUT/01-proc-cmdline.txt" 2>&1
getprop > "$OUT/02-getprop-initial.txt" 2>&1
cat /proc/bootprof > "$OUT/03-bootprof.txt" 2>&1
cat /proc/lk_env > "$OUT/04-lk-env.txt" 2>&1
{
    echo "inherited_BOOTCLASSPATH=$INHERITED_BOOTCLASSPATH"
    echo "inherited_BOOTCLASSPATH_EX=$INHERITED_BOOTCLASSPATH_EX"
    echo "inherited_ANDROID_ROOT=$INHERITED_ANDROID_ROOT"
    echo "environment_repaired=$ENVIRONMENT_REPAIRED"
    echo "effective_BOOTCLASSPATH=$BOOTCLASSPATH"
    echo "effective_BOOTCLASSPATH_EX=$BOOTCLASSPATH_EX"
    echo "effective_ANDROID_ROOT=$ANDROID_ROOT"
    echo "effective_ANDROID_DATA=$ANDROID_DATA"
    echo "effective_ANDROID_STORAGE=$ANDROID_STORAGE"
    echo "effective_PATH=$PATH"
    echo "effective_LD_LIBRARY_PATH=$LD_LIBRARY_PATH"
    echo "--- printenv ---"
    printenv 2>&1
} > "$OUT/05-route-environment.txt"
cat /proc/$$/environ > "$OUT/05-route-environment.bin" 2>/dev/null

{
    echo "canonical_bootclasspath=$CANONICAL_BOOTCLASSPATH"
    OLD_IFS="$IFS"
    IFS=:
    for JAR in $CANONICAL_BOOTCLASSPATH; do
        if [ -r "$JAR" ]; then
            echo "jar=$JAR readable=yes"
        else
            echo "jar=$JAR readable=no"
        fi
    done
    IFS="$OLD_IFS"
    echo "--- command inventory ---"
    ls -l /system/bin/am /system/bin/app_process /system/bin/dalvikvm \
        /system/bin/dumpsys /system/bin/service /system/bin/sh 2>&1
    echo "--- am wrapper ---"
    cat /system/bin/am 2>&1
} > "$OUT/06-bootclasspath-command-audit.txt"
{
    echo "Recovery command availability audit"
    for TOOL in head cut expr grep cat dumpsys am logcat getevent ps sleep; do
        if command -v "$TOOL" >/dev/null 2>&1; then
            echo "tool=$TOOL available=yes path=$(command -v "$TOOL" 2>/dev/null)"
        else
            echo "tool=$TOOL available=no"
        fi
    done
} > "$OUT/06-recovery-tool-availability.txt" 2>&1

touch "$OUT/07-native-readiness.txt"
touch "$OUT/08-route-dispatch.txt"
touch "$OUT/09-route-outcome-timeline.txt"
touch "$OUT/10-state-timeline.txt"
touch "$OUT/19-copy-events.txt"
chmod 0644 "$OUT"/*.txt "$OUT"/*.bin 2>/dev/null

echo "$SESSION" > "$DATA_ROOT/latest-session.txt"
echo "$OUT" > "$DATA_ROOT/latest-session-path.txt"
chmod 0644 "$DATA_ROOT/latest-session.txt" "$DATA_ROOT/latest-session-path.txt"

logcat -v threadtime -f "$OUT/20-logcat-live.txt" >/dev/null 2>&1 &
LOGCAT_PID=$!
getevent -lt > "$OUT/21-input-events-live.txt" 2>&1 &
INPUT_PID=$!
logcat -b events -v threadtime -f "$OUT/23-activity-events-live.txt" >/dev/null 2>&1 &
EVENTS_PID=$!

is_mounted() {
    WANTED="$1"
    while read MOUNT_DEVICE MOUNT_TARGET MOUNT_REST; do
        if [ "$MOUNT_TARGET" = "$WANTED" ]; then
            return 0
        fi
    done < /proc/mounts
    return 1
}

capture_support_logs() {
    for FILE in \
        "$DATA_ROOT"/guard-*.txt \
        "$DATA_ROOT"/route-dispatched-*.txt \
        "$DATA_ROOT"/inline-takeover-*.txt \
        "$DATA_ROOT"/boot-completion-bridge-*.txt \
        "$DATA_ROOT"/early-latest.txt \
        "$INHERITED_V58_ROOT"/guard-*.txt \
        "$INHERITED_V58_ROOT"/route-dispatched-*.txt \
        "$INHERITED_V58_ROOT"/inline-takeover-*.txt \
        "$INHERITED_V58_ROOT"/boot-completion-bridge-*.txt \
        "$INHERITED_V58_ROOT"/usb-*.txt \
        "$INHERITED_V57_ROOT"/guard-*.txt \
        "$INHERITED_V57_ROOT"/route-dispatched-*.txt \
        "$INHERITED_V57_ROOT"/inline-takeover-*.txt \
        "$INHERITED_V57_ROOT"/usb-*.txt \
        "$INHERITED_V56_ROOT"/guard-*.txt \
        "$INHERITED_V56_ROOT"/usb-*.txt \
        "$INHERITED_V55_ROOT"/guard-*.txt \
        "$INHERITED_V55_ROOT"/usb-*.txt \
        "$INHERITED_V54_ROOT"/guard-*.txt \
        "$INHERITED_V54_ROOT"/usb-*.txt; do
        if [ -f "$FILE" ]; then
            NAME="${FILE##*/}"
            cp "$FILE" "$OUT/support-$NAME" 2>/dev/null
        fi
    done
}

capture_app_markers() {
    for TARGET in /storage/sdcard0 /storage/sdcard1; do
        if is_mounted "$TARGET"; then
            for FILE in \
                "$TARGET"/y2_rockbox_*_marker.txt \
                "$TARGET"/y2_rockbox_*_snapshot.txt; do
                if [ -f "$FILE" ]; then
                    NAME="${FILE##*/}"
                    cp "$FILE" "$OUT/app-$NAME" 2>/dev/null
                fi
            done
        fi
    done
}

copy_to_storage() {
    TARGET="$1"
    MODE="$2"
    if ! is_mounted "$TARGET"; then
        echo "date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET mode=$MODE result=not-mounted" >> "$OUT/19-copy-events.txt"
        return
    fi

    SHARED="$TARGET/Y2_V68_DEBUG/$SESSION"
    MARKER="$TARGET/y2_v68_"$ROUTE"_latest.txt"
    mkdir -p "$SHARED"
    capture_support_logs
    capture_app_markers
    for FILE in "$OUT"/*.txt "$OUT"/*.bin; do
        if [ ! -f "$FILE" ]; then
            continue
        fi
        NAME="${FILE##*/}"
        case "$MODE:$NAME" in
            small:20-logcat-live.txt|small:21-input-events-live.txt|small:23-activity-events-live.txt|small:33-dmesg.txt)
                continue
                ;;
        esac
        cp "$FILE" "$SHARED/" 2>/dev/null
    done
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "session=$SESSION"
        echo "source=$OUT"
        echo "shared_copy=$SHARED"
        echo "mode=$MODE"
        echo "copied_date=$(date 2>/dev/null)"
        echo "copied_uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$MARKER"
    chmod 0644 "$SHARED"/* "$MARKER" 2>/dev/null
    echo "date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET mode=$MODE result=copied path=$SHARED" >> "$OUT/19-copy-events.txt"
}

copy_all_storage() {
    MODE="$1"
    copy_to_storage /storage/sdcard0 "$MODE"
    copy_to_storage /storage/sdcard1 "$MODE"
    chmod 0644 "$OUT"/*.txt "$OUT"/*.bin 2>/dev/null
    sync
}

stop_live_capture() {
    kill "$INPUT_PID" >/dev/null 2>&1
    kill "$LOGCAT_PID" >/dev/null 2>&1
    kill "$EVENTS_PID" >/dev/null 2>&1
    wait "$INPUT_PID" >/dev/null 2>&1
    wait "$LOGCAT_PID" >/dev/null 2>&1
    wait "$EVENTS_PID" >/dev/null 2>&1
}

foreground_snapshot() {
    dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity"
    dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp"
}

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

record_stock_processes_inline() {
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
}

capture_filtered_logcat() {
    logcat -d -v threadtime 2>/dev/null | grep -Ei \
        "FirmwareRoute|FIRMWARE_ROUTE|org.rockbox|RockboxActivity|RockboxService|AndroidRuntime|JNI_CreateJavaVM|BOOT_COMPLETED|bootanim|com.innioasis.y2|ActivityManager|WindowManager|MediaScanner|StorageNotification|lowmemory|am_crash|FATAL EXCEPTION|ANR" \
        > "$OUT/22-filtered-route-logcat.txt"
}

finish_capture() {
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

capture_state_sample() {
    ELAPSED="$1"
    {
        echo "===== elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        echo "route=$(getprop y2.firmware.route 2>/dev/null)"
        echo "boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
        echo "bootanim_exit=$(getprop service.bootanim.exit 2>/dev/null)"
        echo "usb_config=$(getprop sys.usb.config 2>/dev/null)"
        echo "usb_state=$(getprop sys.usb.state 2>/dev/null)"
        echo "lcd_brightness=$(cat /sys/class/leds/lcd-backlight/brightness 2>/dev/null)"
        echo "--- focus ---"
        dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp"
        dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity|mBooting=|mBooted=|mState=BOOTING"
        echo "--- power gate ---"
        dumpsys power 2>/dev/null | grep -E "mWakefulness=|mBootCompleted=|mSystemReady=|mDisplayReady=|mScreenOn=|mWakeLockSummary="
        echo "--- relevant processes ---"
        ps 2>/dev/null | grep -E "org.rockbox|com.innioasis.y2|system_server|bootanim|y2v" | grep -v grep
        echo "--- storage ---"
        while read DEV TARGET REST; do
            case "$TARGET" in
                /storage/*|/mnt/*) echo "$DEV $TARGET $REST" ;;
            esac
        done < /proc/mounts
        echo "--- memory ---"
        cat /proc/meminfo 2>/dev/null
        echo
    } >> "$OUT/10-state-timeline.txt" 2>&1
}

capture_full_snapshot() {
    LABEL="$1"
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dumpsys power
        echo "--- display ---"
        dumpsys display
        echo "--- windows ---"
        dumpsys window windows
    } >> "$OUT/30-power-display-window.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dumpsys activity activities
        echo "--- activity processes ---"
        dumpsys activity processes
        echo "--- ps ---"
        ps
        echo "--- package ---"
        dumpsys package org.rockbox
    } >> "$OUT/31-activity-process-package.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        getprop
        echo "--- mounts ---"
        cat /proc/mounts
        echo "--- df ---"
        df
        echo "--- vold ---"
        dumpsys mount
    } >> "$OUT/32-properties-storage.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        dmesg
    } >> "$OUT/33-dmesg.txt" 2>&1
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        cat /proc/meminfo
        echo "--- vmstat ---"
        cat /proc/vmstat
        echo "--- loadavg ---"
        cat /proc/loadavg
        echo "--- relevant status/environ files ---"
        ps
    } >> "$OUT/34-memory-process.txt" 2>&1
}

READINESS_ATTEMPT=0
SERVICES_READY=0
while [ "$READINESS_ATTEMPT" -lt "$MAX_READINESS_ATTEMPTS" ]; do
    PACKAGE_SERVICE=0
    ACTIVITY_SERVICE=0
    ROUTE_RECEIVER=0
    PRIMARY_STORAGE=0
    SECONDARY_STORAGE=0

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
    if is_mounted /storage/sdcard0; then
        PRIMARY_STORAGE=1
    fi
    if is_mounted /storage/sdcard1; then
        SECONDARY_STORAGE=1
    fi

    echo "attempt=$READINESS_ATTEMPT date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) package_service=$PACKAGE_SERVICE activity_service=$ACTIVITY_SERVICE route_receiver=$ROUTE_RECEIVER primary_storage=$PRIMARY_STORAGE secondary_storage=$SECONDARY_STORAGE boot_completed=$(getprop sys.boot_completed 2>/dev/null) bootanim_exit=$(getprop service.bootanim.exit 2>/dev/null)" >> "$OUT/07-native-readiness.txt"

    if [ "$PACKAGE_SERVICE" -eq 1 ] && \
       [ "$ACTIVITY_SERVICE" -eq 1 ] && \
       [ "$ROUTE_RECEIVER" -eq 1 ]; then
        SERVICES_READY=1
        break
    fi

    case "$READINESS_ATTEMPT" in
        0|5|10|15|30|60)
            copy_all_storage small
            ;;
    esac
    READINESS_ATTEMPT=$((READINESS_ATTEMPT + 1))
    sleep 1
done

if [ "$SERVICES_READY" -ne 1 ]; then
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "dispatch=not-attempted"
        echo "reason=native-receiver-readiness-timeout"
        echo "readiness_attempts=$READINESS_ATTEMPT"
        echo "action=exit-without-stock-cleanup"
    } > "$OUT/08-route-dispatch.txt"
    finish_capture fail-safe native-receiver-readiness-timeout
fi

{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "readiness=proven"
    echo "readiness_attempts=$READINESS_ATTEMPT"
    echo "environment_repaired=$ENVIRONMENT_REPAIRED"
    echo "effective_BOOTCLASSPATH=$BOOTCLASSPATH"
    echo "storage_is_not_dispatch_blocker=RockboxActivity has a bounded 20-second storage gate"
    echo "command=am broadcast -a $ACTION --es route $ROUTE"
    echo "ready_date=$(date 2>/dev/null)"
    echo "ready_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$OUT/08-route-dispatch.txt"
copy_all_storage small

DISPATCH_OK=0
DISPATCH_PHASE="early"
DISPATCH_ATTEMPT=0
TOTAL_DISPATCH_ATTEMPT=0
while [ "$DISPATCH_ATTEMPT" -lt "$MAX_EARLY_DISPATCH_ATTEMPTS" ]; do
    TEMP_RESULT="$OUT/.broadcast-result-$TOTAL_DISPATCH_ATTEMPT.txt"
    am broadcast -a "$ACTION" --es route "$ROUTE" > "$TEMP_RESULT" 2>&1
    WRAPPER_RESULT=$?
    HAS_BROADCASTING=0
    HAS_COMPLETED=0
    if grep -F "Broadcasting:" "$TEMP_RESULT" >/dev/null 2>&1; then
        HAS_BROADCASTING=1
    fi
    if grep -F "Broadcast completed:" "$TEMP_RESULT" >/dev/null 2>&1; then
        HAS_COMPLETED=1
    fi
    {
        echo "dispatch_phase=$DISPATCH_PHASE attempt=$DISPATCH_ATTEMPT total_attempt=$TOTAL_DISPATCH_ATTEMPT wrapper_result=$WRAPPER_RESULT has_broadcasting=$HAS_BROADCASTING has_completed=$HAS_COMPLETED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
        cat "$TEMP_RESULT"
    } >> "$OUT/08-route-dispatch.txt"
    if [ "$HAS_BROADCASTING" -eq 1 ] && [ "$HAS_COMPLETED" -eq 1 ]; then
        DISPATCH_OK=1
        rm -f "$TEMP_RESULT"
        break
    fi
    rm -f "$TEMP_RESULT"
    copy_all_storage small
    DISPATCH_ATTEMPT=$((DISPATCH_ATTEMPT + 1))
    TOTAL_DISPATCH_ATTEMPT=$((TOTAL_DISPATCH_ATTEMPT + 1))
    sleep 1
done

if [ "$DISPATCH_OK" -ne 1 ]; then
    DISPATCH_PHASE="boot-complete-fallback"
    BOOT_WAIT=0
    while [ "$BOOT_WAIT" -lt "$MAX_BOOT_COMPLETED_WAIT" ]; do
        if [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ]; then
            break
        fi
        echo "fallback_wait=$BOOT_WAIT date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) boot_completed=$(getprop sys.boot_completed 2>/dev/null)" >> "$OUT/08-route-dispatch.txt"
        BOOT_WAIT=$((BOOT_WAIT + 1))
        sleep 1
    done

    TOTAL_DISPATCH_ATTEMPT=$((TOTAL_DISPATCH_ATTEMPT + 1))
    TEMP_RESULT="$OUT/.broadcast-result-$TOTAL_DISPATCH_ATTEMPT.txt"
    am broadcast -a "$ACTION" --es route "$ROUTE" > "$TEMP_RESULT" 2>&1
    WRAPPER_RESULT=$?
    HAS_BROADCASTING=0
    HAS_COMPLETED=0
    if grep -F "Broadcasting:" "$TEMP_RESULT" >/dev/null 2>&1; then
        HAS_BROADCASTING=1
    fi
    if grep -F "Broadcast completed:" "$TEMP_RESULT" >/dev/null 2>&1; then
        HAS_COMPLETED=1
    fi
    {
        echo "dispatch_phase=$DISPATCH_PHASE total_attempt=$TOTAL_DISPATCH_ATTEMPT boot_wait=$BOOT_WAIT wrapper_result=$WRAPPER_RESULT has_broadcasting=$HAS_BROADCASTING has_completed=$HAS_COMPLETED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
        cat "$TEMP_RESULT"
    } >> "$OUT/08-route-dispatch.txt"
    if [ "$HAS_BROADCASTING" -eq 1 ] && [ "$HAS_COMPLETED" -eq 1 ]; then
        DISPATCH_OK=1
    fi
    rm -f "$TEMP_RESULT"
fi

if [ "$DISPATCH_OK" -ne 1 ]; then
    {
        echo "dispatch=failed"
        echo "total_dispatch_attempt=$TOTAL_DISPATCH_ATTEMPT"
        echo "action=exit-without-stock-cleanup"
    } >> "$OUT/08-route-dispatch.txt"
    finish_capture fail-safe route-broadcast-failed
fi

{
    echo "dispatch=success"
    echo "successful_phase=$DISPATCH_PHASE"
    echo "successful_total_attempt=$TOTAL_DISPATCH_ATTEMPT"
    echo "success_date=$(date 2>/dev/null)"
    echo "success_uptime=$(cat /proc/uptime 2>/dev/null)"
} >> "$OUT/08-route-dispatch.txt"
DISPATCH_SIGNAL="$DATA_ROOT/route-dispatched-$BOOT_ID-$ROUTE.txt"
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "dispatch_phase=$DISPATCH_PHASE"
    echo "broadcast_output_validated=yes"
    echo "created_date=$(date 2>/dev/null)"
    echo "created_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$DISPATCH_SIGNAL"
chmod 0644 "$DISPATCH_SIGNAL"
echo "dispatch_signal=$DISPATCH_SIGNAL" >> "$OUT/08-route-dispatch.txt"
INLINE_LOG="$DATA_ROOT/inline-takeover-$BOOT_ID-$ROUTE.txt"
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "dispatch_signal=$DISPATCH_SIGNAL"
    echo "target_package=$TARGET_PACKAGE"
    echo "target_class=$TARGET_CLASS"
    echo "target_component=$TARGET_COMPONENT"
    echo "stock_package=$STOCK_PACKAGE"
    echo "policy=validated-current-boot-dispatch-plus-same-snapshot-target-proof"
    echo "started_date=$(date 2>/dev/null)"
    echo "started_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$INLINE_LOG"
chmod 0644 "$INLINE_LOG"
echo "inline_takeover_log=$INLINE_LOG" >> "$OUT/08-route-dispatch.txt"

TARGET_FOREGROUND=0
FIRST_TARGET_FOREGROUND_ELAPSED=-1
ELAPSED=0
while [ "$ELAPSED" -le "$CAPTURE_SECONDS" ]; do
    CURRENT_FOCUS=$(foreground_snapshot)
    {
        echo "elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
        echo "$CURRENT_FOCUS"
    } >> "$OUT/09-route-outcome-timeline.txt"
    if snapshot_has_target "$CURRENT_FOCUS"; then
        if [ "$TARGET_FOREGROUND" -eq 0 ]; then
            TARGET_FOREGROUND=1
            FIRST_TARGET_FOREGROUND_ELAPSED="$ELAPSED"
            {
                echo "event=target-first-foreground elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
                echo "target_package=$TARGET_PACKAGE target_class=$TARGET_CLASS target_component=$TARGET_COMPONENT"
            } >> "$OUT/09-route-outcome-timeline.txt"
            {
                echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) inline=target-foreground-proved elapsed=$ELAPSED action=preserve-stock-processes-for-home-idle-before-heavy-capture"
                echo "--- foreground proof ---"
                echo "$CURRENT_FOCUS"
            } >> "$INLINE_LOG"
            record_stock_processes_inline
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
            capture_full_snapshot target-first-foreground-after-stock-preservation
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

{
    echo "outcome=completed-window"
    echo "target_foreground=$TARGET_FOREGROUND"
    echo "first_target_foreground_elapsed=$FIRST_TARGET_FOREGROUND_ELAPSED"
} >> "$OUT/09-route-outcome-timeline.txt"
finish_capture full-window monitored-300-seconds
