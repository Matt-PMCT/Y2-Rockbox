#!/system/bin/sh

BUILD="y2-v54-prehome-route"
DATA_ROOT="/data/local/tmp/Y2_V54_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"

mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"

log_event() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"
    chmod 0644 "$LOG"
}

ROUTE=$(getprop "$ROUTE_PROPERTY")
LOG="$DATA_ROOT/guard-$ROUTE.txt"
case "$ROUTE" in
    rockbox)
        TARGET_FOCUS="org.rockbox/.RockboxActivity"
        TARGET_COMPONENT="org.rockbox/.RockboxActivity"
        ;;
    settings)
        TARGET_FOCUS="org.rockbox/.Y2BootSettingsActivity"
        TARGET_COMPONENT="org.rockbox/.Y2BootSettingsActivity"
        ;;
    *)
        log_event "guard=refused route=$ROUTE"
        exit 0
        ;;
esac

target_is_foreground() {
    dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | grep "$TARGET_FOCUS" >/dev/null 2>&1
}

kill_stock_processes() {
    ps | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                log_event "route=$ROUTE target_foreground=yes process=$NAME pid=$PID action=kill-background-stock-process"
                kill -9 "$PID" >> "$LOG" 2>&1
                RESULT=$?
                log_event "route=$ROUTE process=$NAME pid=$PID action=kill-result result=$RESULT"
                ;;
        esac
    done
}

log_event "guard=start trigger=post-fs-data route=$ROUTE mode=wait-for-target-before-stock-cleanup target=$TARGET_FOCUS"
WAIT_SECONDS=0
while [ "$WAIT_SECONDS" -lt 90 ]; do
    if target_is_foreground; then
        break
    fi
    WAIT_SECONDS=$(expr "$WAIT_SECONDS" + 1)
    sleep 1
done

if ! target_is_foreground; then
    log_event "guard=exit-without-kill reason=target-never-foreground waited_seconds=$WAIT_SECONDS target=$TARGET_FOCUS"
    exit 0
fi

log_event "guard=target-confirmed waited_seconds=$WAIT_SECONDS target=$TARGET_FOCUS"
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    if target_is_foreground; then
        kill_stock_processes
    else
        log_event "guard=target-lost-foreground action=request-target component=$TARGET_COMPONENT"
        am start -n "$TARGET_COMPONENT" >> "$LOG" 2>&1
        log_event "guard=request-target-result result=$? component=$TARGET_COMPONENT"
    fi
    sleep 1
done

log_event "guard=exit route=$(getprop "$ROUTE_PROPERTY") expected=$ROUTE"
exit 0
