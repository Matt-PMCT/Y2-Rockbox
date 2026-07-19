#!/system/bin/sh

BUILD="y2-v68-clean-scan-display-return"
ROUTE="$1"
DATA_ROOT="/data/local/tmp/Y2_V68_DEBUG"
MAX_SECONDS=1200

STAMP=$(date +%Y%m%d-%H%M%S 2>/dev/null)
if [ -z "$STAMP" ]; then
    STAMP="boot"
fi
BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
if [ -z "$BOOT_ID" ]; then
    BOOT_ID="noid"
fi
SESSION="$STAMP-$ROUTE-early-$BOOT_ID-$$"
OUT="$DATA_ROOT/$SESSION"

mkdir -p "$OUT"
chmod 0755 "$DATA_ROOT" "$OUT"

{
    echo "Y2 V68 bounded early diagnostics"
    echo "build=$BUILD"
    echo "route_argument=$ROUTE"
    echo "route_property=$(getprop y2.firmware.route 2>/dev/null)"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "start_trigger=post-fs-data"
    echo "internal_output=$OUT"
    echo "capture_window_seconds=$MAX_SECONDS"
    echo "counter_implementation=shell built-in arithmetic only"
    echo "date=$(date 2>/dev/null)"
    echo "uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "id=$(id 2>/dev/null)"
    echo "cmdline=$(cat /proc/cmdline 2>/dev/null)"
    echo "BOOTCLASSPATH=$BOOTCLASSPATH"
    echo "BOOTCLASSPATH_EX=$BOOTCLASSPATH_EX"
    echo "ANDROID_ROOT=$ANDROID_ROOT"
    echo "PATH=$PATH"
} > "$OUT/00-early-summary.txt" 2>&1

getprop > "$OUT/01-getprop-early.txt" 2>&1
dmesg > "$OUT/02-dmesg-early.txt" 2>&1
cat /proc/bootprof > "$OUT/03-bootprof-early.txt" 2>&1
{
    echo "--- printenv ---"
    printenv 2>&1
    echo "--- ps ---"
    ps 2>&1
    echo "--- meminfo ---"
    cat /proc/meminfo 2>&1
} > "$OUT/04-environment-process-memory.txt"
cat /proc/$$/environ > "$OUT/04-environment.bin" 2>/dev/null
{
    echo "Recovery command availability audit"
    for TOOL in head cut expr grep cat dumpsys am logcat getevent ps sleep; do
        if command -v "$TOOL" >/dev/null 2>&1; then
            echo "tool=$TOOL available=yes path=$(command -v "$TOOL" 2>/dev/null)"
        else
            echo "tool=$TOOL available=no"
        fi
    done
} > "$OUT/04-recovery-tool-availability.txt" 2>&1
touch "$OUT/05-early-timeline.txt" "$OUT/06-early-copy-events.txt"
echo "$SESSION" > "$DATA_ROOT/latest-early-session.txt"
echo "$OUT" > "$DATA_ROOT/latest-early-session-path.txt"
chmod 0644 "$DATA_ROOT"/*.txt "$OUT"/*.txt "$OUT"/*.bin 2>/dev/null

logcat -v threadtime -f "$OUT/20-logcat-early-live.txt" >/dev/null 2>&1 &
LOGCAT_PID=$!
getevent -lt > "$OUT/21-input-events-early-live.txt" 2>&1 &
INPUT_PID=$!
logcat -b events -v threadtime -f "$OUT/22-activity-events-early-live.txt" >/dev/null 2>&1 &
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

copy_to_storage() {
    TARGET="$1"
    MODE="$2"
    STATE_FILE="$OUT/.mounted-${TARGET##*/}"
    if ! is_mounted "$TARGET"; then
        if [ -f "$STATE_FILE" ]; then
            rm -f "$STATE_FILE"
            echo "date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET mode=$MODE result=unmounted" >> "$OUT/06-early-copy-events.txt"
        fi
        return
    fi

    if [ -f "$STATE_FILE" ] && [ "$MODE" = "mount-once" ]; then
        return
    fi
    SHARED="$TARGET/Y2_V68_DEBUG/$SESSION"
    MARKER="$TARGET/y2_v68_"$ROUTE"_early_latest.txt"
    mkdir -p "$SHARED"
    for FILE in "$OUT"/*.txt "$OUT"/*.bin; do
        if [ ! -f "$FILE" ]; then
            continue
        fi
        NAME="${FILE##*/}"
        case "$MODE:$NAME" in
            small:20-logcat-early-live.txt|small:21-input-events-early-live.txt|small:22-activity-events-early-live.txt)
                continue
                ;;
        esac
        cp "$FILE" "$SHARED/" 2>/dev/null
    done
    for SUPPORT in "$DATA_ROOT"/guard-*.txt "$DATA_ROOT"/route-dispatched-*.txt "$DATA_ROOT"/inline-takeover-*.txt "$DATA_ROOT"/boot-completion-bridge-*.txt; do
        if [ -f "$SUPPORT" ]; then
            cp "$SUPPORT" "$SHARED/" 2>/dev/null
        fi
    done
    {
        echo "build=$BUILD"
        echo "route=$ROUTE"
        echo "session=$SESSION"
        echo "source=$OUT"
        echo "shared_copy=$SHARED"
        echo "target=$TARGET"
        echo "mode=$MODE"
        echo "copied_date=$(date 2>/dev/null)"
        echo "copied_uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$MARKER"
    chmod 0644 "$SHARED"/* "$MARKER" 2>/dev/null
    touch "$STATE_FILE"
    echo "date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET mode=$MODE result=copied path=$SHARED" >> "$OUT/06-early-copy-events.txt"
    sync
}

ELAPSED=0
while [ "$ELAPSED" -le "$MAX_SECONDS" ]; do
    REMAINDER=$((ELAPSED % 5))
    if [ "$REMAINDER" -eq 0 ]; then
        {
            echo "===== elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
            echo "route_property=$(getprop y2.firmware.route 2>/dev/null)"
            echo "boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
            echo "bootanim_exit=$(getprop service.bootanim.exit 2>/dev/null)"
            echo "screen_state=$(cat /sys/power/state 2>/dev/null)"
            echo "--- power gate ---"
            dumpsys power 2>/dev/null | grep -E "mWakefulness=|mBootCompleted=|mSystemReady=|mDisplayReady=|mScreenOn=|mWakeLockSummary="
            echo "--- Android boot activity state ---"
            dumpsys activity activities 2>/dev/null | grep -E "mBooting=|mBooted=|mState=BOOTING|SplashActivity|MainActivity"
            echo "--- mounts ---"
            cat /proc/mounts 2>/dev/null | grep -E "/storage|sdcard|vold|mmcblk"
            echo "--- relevant processes ---"
            ps 2>/dev/null | grep -E "org.rockbox|com.innioasis.y2|system_server|bootanim|y2v" | grep -v grep
            echo "--- focus ---"
            dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity"
            dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp"
            echo "--- memory ---"
            cat /proc/meminfo 2>/dev/null
            echo
        } >> "$OUT/05-early-timeline.txt" 2>&1
    fi

    MODE="mount-once"
    case "$ELAPSED" in
        0|1|2|3|5|10|15|30|60|120|180|300|600|900|1200)
            MODE="small"
            ;;
    esac
    case "$ELAPSED" in
        15|60|180|300|600|900|1200)
            MODE="full"
            ;;
    esac
    copy_to_storage /storage/sdcard0 "$MODE"
    copy_to_storage /storage/sdcard1 "$MODE"
    ELAPSED=$((ELAPSED + 1))
    sleep 1
done

kill "$INPUT_PID" >/dev/null 2>&1
kill "$LOGCAT_PID" >/dev/null 2>&1
kill "$EVENTS_PID" >/dev/null 2>&1
wait "$INPUT_PID" >/dev/null 2>&1
wait "$LOGCAT_PID" >/dev/null 2>&1
wait "$EVENTS_PID" >/dev/null 2>&1
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "completion=bounded-1200-seconds"
    echo "completed_date=$(date 2>/dev/null)"
    echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$OUT/99-early-capture-complete.txt"
copy_to_storage /storage/sdcard0 full
copy_to_storage /storage/sdcard1 full
sync
exit 0
