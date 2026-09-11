#!/system/bin/sh

# Beta V2.5 clean-state diagnostic logger. The authoritative working files live
# under /data/local/tmp. A bounded mirror is written only into the dedicated
# RBOX_TEST_LOGS directory on internal shared storage; user media is untouched.
BUILD="y2-beta-v2.5-v8-diagnostic-internal-logger"
DATA_ROOT="/data/local/tmp/Y2_V25_DIAG"
LEGACY_ROOT="/data/local/tmp/Y2_V81_DEBUG"
INTERNAL_ROOT="/storage/sdcard0/RBOX_TEST_LOGS"
TOOLBOX="/system/bin/toolbox"

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
[ -n "$BOOT_ID" ] || BOOT_ID="noid-$(date +%s 2>/dev/null)"
BOOT_ROOT="$DATA_ROOT/$BOOT_ID"
STATE_LOG="$BOOT_ROOT/state.txt"
LOGCAT_LOG="$BOOT_ROOT/logcat-threadtime.txt"
DMESG_LOG="$BOOT_ROOT/dmesg.txt"
ACTIVITY_LOG="$BOOT_ROOT/activity.txt"
PS_LOG="$BOOT_ROOT/processes.txt"
LOGCAT_PID=""

bounded_activity_snapshot() {
    dumpsys activity activities >> "$ACTIVITY_LOG" 2>&1 &
    DUMPSYS_PID=$!
    DUMPSYS_TICKS=0
    while kill -0 "$DUMPSYS_PID" 2>/dev/null && [ "$DUMPSYS_TICKS" -lt 3 ]; do
        "$TOOLBOX" sleep 1
        DUMPSYS_TICKS=$((DUMPSYS_TICKS + 1))
    done
    if kill -0 "$DUMPSYS_PID" 2>/dev/null; then
        kill "$DUMPSYS_PID" 2>/dev/null
        wait "$DUMPSYS_PID" 2>/dev/null
        echo "dumpsys_timeout=1 uptime=$(cat /proc/uptime 2>/dev/null)" >> "$ACTIVITY_LOG"
    else
        wait "$DUMPSYS_PID" 2>/dev/null
    fi
}

mkdir -p "$BOOT_ROOT"
chmod 0755 "$DATA_ROOT" "$BOOT_ROOT" 2>/dev/null

snapshot() {
    {
        echo "snapshot_uptime=$(cat /proc/uptime 2>/dev/null)"
        echo "sys.boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
        echo "vold.decrypt=$(getprop vold.decrypt 2>/dev/null)"
        echo "init.svc.zygote=$(getprop init.svc.zygote 2>/dev/null)"
        echo "init.svc.surfaceflinger=$(getprop init.svc.surfaceflinger 2>/dev/null)"
        echo "init.svc.bootanim=$(getprop init.svc.bootanim 2>/dev/null)"
        echo "service.bootanim.exit=$(getprop service.bootanim.exit 2>/dev/null)"
        echo "y2.firmware.route=$(getprop y2.firmware.route 2>/dev/null)"
        echo "y2.firmware.effective_route=$(getprop y2.firmware.effective_route 2>/dev/null)"
        echo "y2.p14.route_dispatched=$(getprop y2.p14.route_dispatched 2>/dev/null)"
        echo "y2.bootanim.titlegate=$(getprop y2.bootanim.titlegate 2>/dev/null)"
        echo "---"
    } >> "$STATE_LOG"
    chmod 0644 "$STATE_LOG" 2>/dev/null
}

mirror_internal() {
    [ -d /storage/sdcard0 ] || return 0
    mkdir -p "$INTERNAL_ROOT/$BOOT_ID" 2>/dev/null || return 0
    for SOURCE in "$STATE_LOG" "$LOGCAT_LOG" "$DMESG_LOG" \
            "$ACTIVITY_LOG" "$PS_LOG"; do
        [ -f "$SOURCE" ] || continue
        NAME=${SOURCE##*/}
        TMP="$INTERNAL_ROOT/$BOOT_ID/.$NAME.tmp.$$"
        if cp "$SOURCE" "$TMP" 2>/dev/null; then
            chmod 0644 "$TMP" 2>/dev/null
            mv "$TMP" "$INTERNAL_ROOT/$BOOT_ID/$NAME" 2>/dev/null || \
                rm -f "$TMP" 2>/dev/null
        fi
    done
    if [ -d "$LEGACY_ROOT" ]; then
        for SOURCE in "$LEGACY_ROOT"/*.txt; do
            [ -f "$SOURCE" ] || continue
            NAME=${SOURCE##*/}
            cp "$SOURCE" "$INTERNAL_ROOT/$BOOT_ID/legacy-$NAME" 2>/dev/null
            chmod 0644 "$INTERNAL_ROOT/$BOOT_ID/legacy-$NAME" 2>/dev/null
        done
    fi
    {
        echo "build=$BUILD"
        echo "boot_id=$BOOT_ID"
        echo "mirrored_uptime=$(cat /proc/uptime 2>/dev/null)"
    } > "$INTERNAL_ROOT/latest.txt.tmp.$$"
    chmod 0644 "$INTERNAL_ROOT/latest.txt.tmp.$$" 2>/dev/null
    mv "$INTERNAL_ROOT/latest.txt.tmp.$$" "$INTERNAL_ROOT/latest.txt" 2>/dev/null
}

{
    echo "build=$BUILD"
    echo "boot_id=$BOOT_ID"
    echo "started_uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "internal_destination=$INTERNAL_ROOT/$BOOT_ID"
    echo "policy=bounded-diagnostics-only-no-user-media-touch"
    echo "---"
} > "$STATE_LOG"
chmod 0644 "$STATE_LOG"

logcat -v threadtime -f "$LOGCAT_LOG" 2>/dev/null &
LOGCAT_PID=$!

TICK=0
while [ "$TICK" -lt 120 ]; do
    snapshot
    if [ $((TICK % 5)) -eq 0 ]; then
        bounded_activity_snapshot
        echo "--- uptime=$(cat /proc/uptime 2>/dev/null) ---" >> "$ACTIVITY_LOG"
        ps >> "$PS_LOG" 2>&1
        echo "--- uptime=$(cat /proc/uptime 2>/dev/null) ---" >> "$PS_LOG"
        mirror_internal
    fi
    "$TOOLBOX" sleep 1
    TICK=$((TICK + 1))
done

dmesg > "$DMESG_LOG" 2>&1
if [ -n "$LOGCAT_PID" ] && kill -0 "$LOGCAT_PID" 2>/dev/null; then
    kill "$LOGCAT_PID" 2>/dev/null
    wait "$LOGCAT_PID" 2>/dev/null
fi
mirror_internal
exit 0
