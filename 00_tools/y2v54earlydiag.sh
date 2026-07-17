#!/system/bin/sh

BUILD="y2-v54-prehome-route"
ROUTE="$1"
DATA_ROOT="/data/local/tmp/Y2_V54_DEBUG"
MAX_SECONDS=1200

STAMP=$(date +%Y%m%d-%H%M%S 2>/dev/null)
if [ -z "$STAMP" ]; then
    STAMP="boot"
fi
BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null | cut -c1-8)
if [ -z "$BOOT_ID" ]; then
    BOOT_ID="noid"
fi
SESSION="$STAMP-$ROUTE-early-$BOOT_ID-$$"
OUT="$DATA_ROOT/$SESSION"

mkdir -p "$OUT"
chmod 0755 "$DATA_ROOT" "$OUT"

{
    echo "Y2 V54 pre-HOME route diagnostics"
    echo "build=$BUILD"
    echo "route_argument=$ROUTE"
    echo "route_property=$(getprop y2.firmware.route 2>/dev/null)"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "start_trigger=post-fs-data"
    echo "alternate_route_dispatch=post-fs-data package-ready broadcast"
    echo "internal_output=$OUT"
    echo "removable_sd_target=/storage/sdcard1"
    echo "date=$(date 2>/dev/null)"
    echo "uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "id=$(id 2>/dev/null)"
    echo "cmdline=$(cat /proc/cmdline 2>/dev/null)"
} > "$OUT/00-early-summary.txt" 2>&1

getprop > "$OUT/01-getprop-early.txt" 2>&1
dmesg > "$OUT/02-dmesg-early.txt" 2>&1
cat /proc/bootprof > "$OUT/03-bootprof-early.txt" 2>&1
echo "$SESSION" > "$DATA_ROOT/latest-early-session.txt"
chmod 0644 "$DATA_ROOT/latest-early-session.txt"

logcat -v threadtime -f "$OUT/20-logcat-early-live.txt" >/dev/null 2>&1 &
LOGCAT_PID=$!
getevent -lt > "$OUT/21-input-events-early-live.txt" 2>&1 &
INPUT_PID=$!

copy_to_storage() {
    TARGET="$1"
    LABEL="$2"
    FORCE="$3"
    STATE_FILE="$OUT/.mounted-$LABEL"
    if mount | grep " $TARGET " >/dev/null 2>&1; then
        if [ ! -f "$STATE_FILE" ] || [ "$FORCE" -eq 1 ]; then
            SHARED="$TARGET/Y2_V54_DEBUG/$SESSION"
            MARKER="$TARGET/y2_v54_"$ROUTE"_early_latest.txt"
            mkdir -p "$SHARED"
            cp "$OUT"/*.txt "$SHARED/" 2>/dev/null
            for SUPPORT in "$DATA_ROOT"/guard-*.txt "$DATA_ROOT"/usb-*.txt; do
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
                echo "copied_date=$(date 2>/dev/null)"
                echo "copied_uptime=$(cat /proc/uptime 2>/dev/null)"
            } > "$MARKER"
            chmod 0644 "$SHARED"/*.txt "$MARKER" 2>/dev/null
            touch "$STATE_FILE"
            echo "uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET result=copied path=$SHARED" >> "$OUT/04-early-copy-events.txt"
            sync
        fi
    else
        if [ -f "$STATE_FILE" ]; then
            rm -f "$STATE_FILE"
            echo "uptime=$(cat /proc/uptime 2>/dev/null) target=$TARGET result=unmounted" >> "$OUT/04-early-copy-events.txt"
        fi
    fi
}

ELAPSED=0
while [ "$ELAPSED" -le "$MAX_SECONDS" ]; do
    if [ $(expr "$ELAPSED" % 5) -eq 0 ]; then
        {
            echo "===== elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
            echo "route_property=$(getprop y2.firmware.route 2>/dev/null)"
            echo "boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
            echo "bootanim_exit=$(getprop service.bootanim.exit 2>/dev/null)"
            echo "screen_state=$(cat /sys/power/state 2>/dev/null)"
            echo "--- mounts ---"
            mount 2>/dev/null | grep -E "/storage|sdcard|vold|mmcblk"
            echo "--- relevant processes ---"
            ps 2>/dev/null | grep -E "org.rockbox|com.innioasis.y2|system_server|bootanim" | grep -v grep
            echo "--- focus ---"
            dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -n 8
            echo
        } >> "$OUT/05-early-timeline.txt" 2>&1
    fi

    FORCE_COPY=0
    case "$ELAPSED" in
        0|1|2|3|5|10|15|30|60|120|180|300|600|900|1200)
            FORCE_COPY=1
            ;;
    esac
    copy_to_storage /storage/sdcard0 sdcard0 "$FORCE_COPY"
    copy_to_storage /storage/sdcard1 sdcard1 "$FORCE_COPY"
    ELAPSED=$(expr "$ELAPSED" + 1)
    sleep 1
done

kill "$INPUT_PID" >/dev/null 2>&1
kill "$LOGCAT_PID" >/dev/null 2>&1
wait "$INPUT_PID" >/dev/null 2>&1
wait "$LOGCAT_PID" >/dev/null 2>&1
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "completed_date=$(date 2>/dev/null)"
    echo "completed_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$OUT/99-early-capture-complete.txt"
copy_to_storage /storage/sdcard0 sdcard0 1
copy_to_storage /storage/sdcard1 sdcard1 1
sync
exit 0
