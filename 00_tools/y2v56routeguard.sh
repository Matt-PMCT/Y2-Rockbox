#!/system/bin/sh

BUILD="y2-v56-bootclasspath-bounded-route"
DATA_ROOT="/data/local/tmp/Y2_V56_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"
CANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"

mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"

INHERITED_BOOTCLASSPATH="$BOOTCLASSPATH"
BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"
BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"
export BOOTCLASSPATH BOOTCLASSPATH_EX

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

focus_snapshot() {
    dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp" | head -n 2
}

target_is_foreground() {
    focus_snapshot | grep "$TARGET_FOCUS" >/dev/null 2>&1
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

log_event "guard=start trigger=post-fs-data route=$ROUTE mode=wait-for-target-before-stock-cleanup target=$TARGET_FOCUS inherited_BOOTCLASSPATH=$INHERITED_BOOTCLASSPATH effective_BOOTCLASSPATH=$BOOTCLASSPATH counter=builtin-arithmetic"
WAIT_SECONDS=0
while [ "$WAIT_SECONDS" -lt 90 ]; do
    FOCUS=$(focus_snapshot)
    log_event "guard=wait waited_seconds=$WAIT_SECONDS focus=$FOCUS"
    if echo "$FOCUS" | grep "$TARGET_FOCUS" >/dev/null 2>&1; then
        break
    fi
    WAIT_SECONDS=$((WAIT_SECONDS + 1))
    sleep 1
done

if ! target_is_foreground; then
    log_event "guard=exit-without-kill reason=target-never-foreground waited_seconds=$WAIT_SECONDS target=$TARGET_FOCUS focus=$(focus_snapshot)"
    exit 0
fi

log_event "guard=target-confirmed waited_seconds=$WAIT_SECONDS target=$TARGET_FOCUS"
GUARD_CYCLE=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    if target_is_foreground; then
        kill_stock_processes
    else
        log_event "guard=target-lost-foreground cycle=$GUARD_CYCLE action=request-target component=$TARGET_COMPONENT focus=$(focus_snapshot)"
        TEMP="$DATA_ROOT/.guard-am-$ROUTE.txt"
        am start -n "$TARGET_COMPONENT" > "$TEMP" 2>&1
        RESULT=$?
        HAS_STARTING=0
        if grep -E "Starting:|Warning: Activity not started" "$TEMP" >/dev/null 2>&1; then
            HAS_STARTING=1
        fi
        {
            echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=request-target-result result=$RESULT has_start_output=$HAS_STARTING component=$TARGET_COMPONENT"
            cat "$TEMP"
        } >> "$LOG"
        rm -f "$TEMP"
    fi
    GUARD_CYCLE=$((GUARD_CYCLE + 1))
    sleep 1
done

log_event "guard=exit route=$(getprop "$ROUTE_PROPERTY") expected=$ROUTE cycles=$GUARD_CYCLE"
exit 0
