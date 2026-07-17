#!/system/bin/sh

BUILD="y2-v58-inline-focus-takeover"
DATA_ROOT="/data/local/tmp/Y2_V58_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"
CANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"

mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"

INHERITED_BOOTCLASSPATH="$BOOTCLASSPATH"
BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"
BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"
export BOOTCLASSPATH BOOTCLASSPATH_EX

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
if [ -z "$BOOT_ID" ]; then
    BOOT_ID="noid"
fi

log_event() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"
    chmod 0644 "$LOG"
}

ROUTE=$(getprop "$ROUTE_PROPERTY")
LOG="$DATA_ROOT/guard-$ROUTE.txt"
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
        log_event "guard=refused route=$ROUTE"
        exit 0
        ;;
esac

DISPATCH_SIGNAL="$DATA_ROOT/route-dispatched-$BOOT_ID-$ROUTE.txt"
INLINE_LOG="$DATA_ROOT/inline-takeover-$BOOT_ID-$ROUTE.txt"

foreground_snapshot() {
    dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity"
    dumpsys window windows 2>/dev/null | grep -E "mCurrentFocus|mFocusedApp"
}

snapshot_has_target() {
    echo "$1" | grep -F "$TARGET_PACKAGE" | grep -F "$TARGET_CLASS" >/dev/null 2>&1
}

target_is_foreground() {
    TARGET_STATE=$(foreground_snapshot)
    snapshot_has_target "$TARGET_STATE"
}

stock_process_snapshot() {
    ps 2>/dev/null | grep "$STOCK_PACKAGE" | grep -v grep
}

kill_stock_processes() {
    STOCK_FLAG="$DATA_ROOT/.stock-found-$ROUTE"
    rm -f "$STOCK_FLAG"
    ps | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                touch "$STOCK_FLAG"
                log_event "route=$ROUTE target_foreground=proved process=$NAME pid=$PID action=kill-background-stock-process"
                kill -9 "$PID" >> "$LOG" 2>&1
                RESULT=$?
                log_event "route=$ROUTE process=$NAME pid=$PID action=kill-result result=$RESULT"
                ;;
        esac
    done
    if [ ! -f "$STOCK_FLAG" ]; then
        log_event "route=$ROUTE target_foreground=proved action=no-stock-process-present"
    fi
    rm -f "$STOCK_FLAG"
}

log_event "guard=start trigger=post-fs-data route=$ROUTE mode=current-boot-dispatch-signal-then-bounded-focus-proof target_package=$TARGET_PACKAGE target_class=$TARGET_CLASS target_component=$TARGET_COMPONENT boot_id=$BOOT_ID dispatch_signal=$DISPATCH_SIGNAL inherited_BOOTCLASSPATH=$INHERITED_BOOTCLASSPATH effective_BOOTCLASSPATH=$BOOTCLASSPATH counter=builtin-arithmetic unsupported_tools=none"

SIGNAL_WAIT=0
while [ "$SIGNAL_WAIT" -lt 90 ]; do
    if [ -f "$DISPATCH_SIGNAL" ]; then
        break
    fi
    log_event "guard=wait-dispatch-signal waited_seconds=$SIGNAL_WAIT signal_present=no"
    SIGNAL_WAIT=$((SIGNAL_WAIT + 1))
    sleep 1
done

if [ ! -f "$DISPATCH_SIGNAL" ]; then
    log_event "guard=exit-without-kill reason=current-boot-dispatch-signal-absent waited_seconds=$SIGNAL_WAIT"
    exit 0
fi

log_event "guard=dispatch-signal-confirmed waited_seconds=$SIGNAL_WAIT signal_present=yes"
cat "$DISPATCH_SIGNAL" >> "$LOG" 2>/dev/null
if [ -f "$INLINE_LOG" ]; then
    echo "--- inline takeover evidence at guard signal confirmation ---" >> "$LOG"
    cat "$INLINE_LOG" >> "$LOG" 2>/dev/null
fi

TARGET_PROVEN=0
PROOF_PROBE=0
PROOF_STATE=""
while [ "$PROOF_PROBE" -lt 60 ]; do
    PROOF_STATE=$(foreground_snapshot)
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=proof-probe probe=$PROOF_PROBE"
        echo "$PROOF_STATE"
    } >> "$LOG"
    if snapshot_has_target "$PROOF_STATE"; then
        TARGET_PROVEN=1
        break
    fi
    case "$PROOF_PROBE" in
        9|29)
            sleep 1
            ;;
    esac
    PROOF_PROBE=$((PROOF_PROBE + 1))
done

if [ "$TARGET_PROVEN" -ne 1 ]; then
    log_event "guard=exit-without-kill reason=target-never-proved-foreground proof_probes=$PROOF_PROBE target_package=$TARGET_PACKAGE target_class=$TARGET_CLASS"
    exit 0
fi

{
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=target-foreground-proved proof_probe=$PROOF_PROBE action=stock-cleanup-now"
    echo "--- foreground proof ---"
    echo "$PROOF_STATE"
    echo "--- stock processes before cleanup ---"
    stock_process_snapshot
} >> "$LOG"

kill_stock_processes

{
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=post-cleanup-state"
    echo "--- foreground ---"
    foreground_snapshot
    echo "--- stock processes ---"
    stock_process_snapshot
} >> "$LOG"

GUARD_CYCLE=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    if snapshot_has_target "$CURRENT_STATE"; then
        log_event "guard=target-still-foreground cycle=$GUARD_CYCLE"
        kill_stock_processes
    else
        {
            echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=target-lost-foreground cycle=$GUARD_CYCLE action=request-target component=$TARGET_COMPONENT"
            echo "$CURRENT_STATE"
        } >> "$LOG"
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
