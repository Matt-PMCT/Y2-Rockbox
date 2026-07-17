#!/system/bin/sh

BUILD="y2-v59-boot-completion-bridge"
DATA_ROOT="/data/local/tmp/Y2_V59_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"
STOCK_COMPONENT="com.innioasis.y2/com.innioasis.y1.activity.SplashActivity"
NATURAL_BRIDGE_WAIT=8
FALLBACK_BRIDGE_WAIT=20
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

ROUTE=$(getprop "$ROUTE_PROPERTY")
LOG="$DATA_ROOT/guard-$ROUTE.txt"
BRIDGE_LOG="$DATA_ROOT/boot-completion-bridge-$BOOT_ID-$ROUTE.txt"

log_event() {
    LINE="build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*"
    echo "$LINE" >> "$LOG"
    echo "$LINE" >> "$BRIDGE_LOG"
    chmod 0644 "$LOG" "$BRIDGE_LOG"
}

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
        log_event "guard=refused route=$ROUTE action=none"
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

stock_process_snapshot() {
    ps 2>/dev/null | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                echo "$USER $PID $PPID $VSIZE $RSS $WCHAN $PC $STATE $NAME $REST"
                ;;
        esac
    done
}

power_snapshot() {
    dumpsys power 2>/dev/null | grep -E \
        "mWakefulness=|mBootCompleted=|mSystemReady=|mDisplayReady=|mScreenOn=|mWakeLockSummary="
}

activity_boot_snapshot() {
    dumpsys activity activities 2>/dev/null | grep -E \
        "mResumedActivity|mFocusedActivity|SplashActivity|MainActivity|mBooting=|mBooted=|mState=BOOTING"
}

power_is_awake_screen_on() {
    AWAKE_POWER_STATE=$(power_snapshot)
    echo "$AWAKE_POWER_STATE" | grep -F "mWakefulness=Awake" >/dev/null 2>&1 &&
        echo "$AWAKE_POWER_STATE" | grep -F "mScreenOn=true" >/dev/null 2>&1
}

capture_bridge_state() {
    LABEL="$1"
    {
        echo "===== $LABEL date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) ====="
        echo "route=$(getprop "$ROUTE_PROPERTY" 2>/dev/null)"
        echo "sys.boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
        echo "dev.bootcomplete=$(getprop dev.bootcomplete 2>/dev/null)"
        echo "service.bootanim.exit=$(getprop service.bootanim.exit 2>/dev/null)"
        echo "--- foreground ---"
        foreground_snapshot
        echo "--- Android boot activity state ---"
        activity_boot_snapshot
        echo "--- power gate state ---"
        power_snapshot
        echo "--- exact stock processes (preserved) ---"
        stock_process_snapshot
    } >> "$BRIDGE_LOG"
    chmod 0644 "$BRIDGE_LOG"
}

request_target() {
    REASON="$1"
    TEMP="$DATA_ROOT/.guard-am-$ROUTE.txt"
    am start -n "$TARGET_COMPONENT" > "$TEMP" 2>&1
    RESULT=$?
    HAS_STARTING=0
    if grep -E "Starting:|Warning: Activity not started" "$TEMP" >/dev/null 2>&1; then
        HAS_STARTING=1
    fi
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=request-target reason=$REASON result=$RESULT has_start_output=$HAS_STARTING component=$TARGET_COMPONENT"
        cat "$TEMP"
        echo "--- foreground after target request ---"
        foreground_snapshot
    } >> "$LOG"
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) bridge=request-target reason=$REASON result=$RESULT has_start_output=$HAS_STARTING component=$TARGET_COMPONENT"
        cat "$TEMP"
    } >> "$BRIDGE_LOG"
    rm -f "$TEMP"
    chmod 0644 "$LOG" "$BRIDGE_LOG"
}

request_stock_home_once() {
    TEMP="$DATA_ROOT/.guard-stock-home-$ROUTE.txt"
    am start -a android.intent.action.MAIN -c android.intent.category.HOME \
        -n "$STOCK_COMPONENT" > "$TEMP" 2>&1
    RESULT=$?
    HAS_STARTING=0
    if grep -E "Starting:|Warning: Activity not started" "$TEMP" >/dev/null 2>&1; then
        HAS_STARTING=1
    fi
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) bridge=fallback-stock-home-request result=$RESULT has_start_output=$HAS_STARTING component=$STOCK_COMPONENT action=single-bounded-home-idle-fallback"
        cat "$TEMP"
    } >> "$LOG"
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) bridge=fallback-stock-home-request result=$RESULT has_start_output=$HAS_STARTING component=$STOCK_COMPONENT action=single-bounded-home-idle-fallback"
        cat "$TEMP"
    } >> "$BRIDGE_LOG"
    rm -f "$TEMP"
    chmod 0644 "$LOG" "$BRIDGE_LOG"
}

{
    echo "Y2 V59 bounded Android boot-completion bridge"
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "boot_id=$BOOT_ID"
    echo "target_package=$TARGET_PACKAGE"
    echo "target_class=$TARGET_CLASS"
    echo "target_component=$TARGET_COMPONENT"
    echo "stock_package=$STOCK_PACKAGE"
    echo "stock_component=$STOCK_COMPONENT"
    echo "policy=preserve-stock-processes-never-kill-allow-one-home-idle-bridge"
    echo "natural_bridge_wait=$NATURAL_BRIDGE_WAIT"
    echo "fallback_bridge_wait=$FALLBACK_BRIDGE_WAIT"
    echo "sleep_policy=never-reassert-target-unless-power-is-awake-and-screen-on"
    echo "started_date=$(date 2>/dev/null)"
    echo "started_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$BRIDGE_LOG"
chmod 0644 "$BRIDGE_LOG"

log_event "guard=start trigger=post-fs-data mode=current-boot-signal-target-proof-preserve-stock-bounded-home-idle-bridge route=$ROUTE target_package=$TARGET_PACKAGE target_class=$TARGET_CLASS target_component=$TARGET_COMPONENT boot_id=$BOOT_ID dispatch_signal=$DISPATCH_SIGNAL inherited_BOOTCLASSPATH=$INHERITED_BOOTCLASSPATH effective_BOOTCLASSPATH=$BOOTCLASSPATH"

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
    log_event "guard=exit reason=current-boot-dispatch-signal-absent waited_seconds=$SIGNAL_WAIT action=none"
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
    log_event "guard=exit reason=target-never-proved-foreground proof_probes=$PROOF_PROBE action=none"
    exit 0
fi

{
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=target-foreground-proved proof_probe=$PROOF_PROBE action=preserve-all-stock-processes-for-home-idle"
    echo "--- foreground proof ---"
    echo "$PROOF_STATE"
    echo "--- exact stock processes preserved ---"
    stock_process_snapshot
} >> "$LOG"
capture_bridge_state "target-proved-stock-preserved"

NATURAL_WAIT=0
NATURAL_RECLAIM_OBSERVED=0
while [ "$NATURAL_WAIT" -lt "$NATURAL_BRIDGE_WAIT" ]; do
    if [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ]; then
        break
    fi
    CURRENT_STATE=$(foreground_snapshot)
    if snapshot_has_target "$CURRENT_STATE"; then
        log_event "bridge=natural-wait waited_seconds=$NATURAL_WAIT target_foreground=yes boot_completed=no action=preserve-stock-and-wait"
    else
        NATURAL_RECLAIM_OBSERVED=1
        {
            echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) bridge=natural-home-reclaim-observed waited_seconds=$NATURAL_WAIT target_foreground=no boot_completed=no action=allow-home-idle"
            echo "$CURRENT_STATE"
        } >> "$LOG"
        capture_bridge_state "natural-home-reclaim-$NATURAL_WAIT"
    fi
    NATURAL_WAIT=$((NATURAL_WAIT + 1))
    sleep 1
done

FALLBACK_USED=0
FALLBACK_WAIT=0
if [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]; then
    FALLBACK_USED=1
    log_event "bridge=natural-timeout waited_seconds=$NATURAL_WAIT natural_reclaim_observed=$NATURAL_RECLAIM_OBSERVED action=request-exact-stock-home-once"
    request_stock_home_once
    while [ "$FALLBACK_WAIT" -lt "$FALLBACK_BRIDGE_WAIT" ]; do
        if [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ]; then
            break
        fi
        capture_bridge_state "fallback-home-idle-wait-$FALLBACK_WAIT"
        FALLBACK_WAIT=$((FALLBACK_WAIT + 1))
        sleep 1
    done
fi

if [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ]; then
    log_event "bridge=boot-completed result=success natural_wait=$NATURAL_WAIT natural_reclaim_observed=$NATURAL_RECLAIM_OBSERVED fallback_used=$FALLBACK_USED fallback_wait=$FALLBACK_WAIT action=return-target"
    capture_bridge_state "boot-completed-before-target-return"
    CURRENT_STATE=$(foreground_snapshot)
    if ! snapshot_has_target "$CURRENT_STATE"; then
        request_target "boot-completed-return"
    else
        log_event "bridge=target-already-foreground-after-boot-completed action=no-extra-start"
    fi
else
    log_event "bridge=boot-completed result=timeout natural_wait=$NATURAL_WAIT natural_reclaim_observed=$NATURAL_RECLAIM_OBSERVED fallback_used=$FALLBACK_USED fallback_wait=$FALLBACK_WAIT action=fail-safe-return-target"
    request_target "boot-completion-timeout-fail-safe"
fi

RETURN_PROVEN=0
RETURN_PROBE=0
while [ "$RETURN_PROBE" -lt 30 ]; do
    RETURN_STATE=$(foreground_snapshot)
    if snapshot_has_target "$RETURN_STATE"; then
        RETURN_PROVEN=1
        break
    fi
    case "$RETURN_PROBE" in
        9|19)
            sleep 1
            ;;
    esac
    RETURN_PROBE=$((RETURN_PROBE + 1))
done
log_event "bridge=target-return-proof result=$RETURN_PROVEN probes=$RETURN_PROBE boot_completed=$(getprop sys.boot_completed 2>/dev/null)"
capture_bridge_state "bridge-finished"

GUARD_CYCLE=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
    if snapshot_has_target "$CURRENT_STATE"; then
        REMAINDER=$((GUARD_CYCLE % 10))
        if [ "$REMAINDER" -eq 0 ]; then
            log_event "guard=target-still-foreground cycle=$GUARD_CYCLE boot_completed=$CURRENT_BOOT_COMPLETED action=observe-only"
        fi
    else
        if [ "$CURRENT_BOOT_COMPLETED" = "1" ]; then
            if power_is_awake_screen_on; then
                {
                    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=target-lost-foreground cycle=$GUARD_CYCLE boot_completed=yes power=awake-screen-on action=request-target component=$TARGET_COMPONENT"
                    echo "$CURRENT_STATE"
                } >> "$LOG"
                request_target "steady-guard-awake-focus-loss"
            else
                {
                    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=target-not-foreground cycle=$GUARD_CYCLE boot_completed=yes power=not-awake-or-screen-off action=hold-for-sleep"
                    echo "$CURRENT_STATE"
                    echo "$AWAKE_POWER_STATE"
                } >> "$LOG"
            fi
        else
            log_event "guard=target-not-foreground cycle=$GUARD_CYCLE boot_completed=no action=hold-no-package-action"
        fi
    fi
    GUARD_CYCLE=$((GUARD_CYCLE + 1))
    sleep 1
done

log_event "guard=exit route=$(getprop "$ROUTE_PROPERTY") expected=$ROUTE cycles=$GUARD_CYCLE"
exit 0
