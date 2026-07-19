#!/system/bin/sh

BUILD="y2-v68-clean-scan-display-return"
DATA_ROOT="/data/local/tmp/Y2_V68_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"
STOCK_COMPONENT="com.innioasis.y2/com.innioasis.y1.activity.SplashActivity"
STOCK_DATABASE_CLASS="com.innioasis.y1.service.DatabaseRefreshService"
STOCK_DATABASE_COMPONENT="com.innioasis.y2/com.innioasis.y1.service.DatabaseRefreshService"
STOCK_DATABASE_CANCEL_ACTION="com.innioasis.y1.CANCEL_SCAN"
QUIESCENCE_BOOT_FAST_SECONDS=16
QUIESCENCE_REARM_FAST_SECONDS=8
QUIESCENCE_CANCEL_COOLDOWN_SECONDS=2
STOCK_OVERLAY_BACK_COOLDOWN_SECONDS=2
USB_STATE_FILE="/sys/class/android_usb/android0/state"
USB_ACTIVITY_PACKAGE="com.android.systemui"
USB_ACTIVITY_CLASS="UsbStorageActivity"
POST_USB_FAST_SECONDS=8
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

snapshot_has_usb_storage_activity() {
    echo "$1" | grep -F "$USB_ACTIVITY_PACKAGE" | grep -F "$USB_ACTIVITY_CLASS" >/dev/null 2>&1
}

snapshot_has_stock_overlay() {
    echo "$1" | grep -E "mCurrentFocus|mFocusedApp" |
        grep -F "$STOCK_PACKAGE" >/dev/null 2>&1
}

stock_database_service_active() {
    dumpsys activity services "$STOCK_PACKAGE" 2>/dev/null |
        grep -F "$STOCK_DATABASE_CLASS" >/dev/null 2>&1
}

quiesce_stock_database() {
    QUIESCENCE_REASON="$1"
    if [ "$ROUTE" != "rockbox" ] ||
        [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]; then
        return
    fi
    if ! stock_database_service_active; then
        return
    fi

    read CANCEL_NOW CANCEL_IDLE < /proc/uptime
    CANCEL_NOW=${CANCEL_NOW%%.*}
    case "$CANCEL_NOW" in
        ''|*[!0-9]*)
            return
            ;;
    esac
    if [ "$LAST_DATABASE_CANCEL_UPTIME" -ge 0 ] &&
        [ "$CANCEL_NOW" -lt $((LAST_DATABASE_CANCEL_UPTIME + QUIESCENCE_CANCEL_COOLDOWN_SECONDS)) ]; then
        return
    fi

    CANCEL_TEMP="$DATA_ROOT/.guard-database-cancel-$ROUTE.txt"
    am startservice -a "$STOCK_DATABASE_CANCEL_ACTION"         -n "$STOCK_DATABASE_COMPONENT" > "$CANCEL_TEMP" 2>&1
    CANCEL_RESULT=$?
    LAST_DATABASE_CANCEL_UPTIME=$CANCEL_NOW
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) quiescence=stock-database reason=$QUIESCENCE_REASON cancel_result=$CANCEL_RESULT component=$STOCK_DATABASE_COMPONENT action=cancel-job-only-preserve-service-cleanup"
        cat "$CANCEL_TEMP"
        echo "--- exact stock processes preserved ---"
        stock_process_snapshot
    } >> "$LOG"
    rm -f "$CANCEL_TEMP"
    chmod 0644 "$LOG"
}

usb_cable_active() {
    USB_GUARD_STATE=$(cat "$USB_STATE_FILE" 2>/dev/null)
    case "$USB_GUARD_STATE" in
        CONNECTED|CONFIGURED)
            return 0
            ;;
        *)
            return 1
            ;;
    esac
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

dismiss_stock_overlay_once() {
    DISMISS_REASON="$1"
    if [ "$ROUTE" != "rockbox" ] ||
        [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]; then
        return
    fi

    read DISMISS_NOW DISMISS_IDLE < /proc/uptime
    DISMISS_NOW=${DISMISS_NOW%%.*}
    case "$DISMISS_NOW" in
        ''|*[!0-9]*)
            return
            ;;
    esac
    if [ "$LAST_STOCK_OVERLAY_BACK_UPTIME" -ge 0 ] &&
        [ "$DISMISS_NOW" -lt $((LAST_STOCK_OVERLAY_BACK_UPTIME + STOCK_OVERLAY_BACK_COOLDOWN_SECONDS)) ]; then
        return
    fi

    DISMISS_TEMP="$DATA_ROOT/.guard-stock-overlay-back-$ROUTE.txt"
    input keyevent 4 > "$DISMISS_TEMP" 2>&1
    DISMISS_RESULT=$?
    LAST_STOCK_OVERLAY_BACK_UPTIME=$DISMISS_NOW
    {
        echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) quiescence=stock-overlay-dismiss reason=$DISMISS_REASON input_result=$DISMISS_RESULT action=back-on-exact-focused-stock-window"
        cat "$DISMISS_TEMP"
    } >> "$LOG"
    rm -f "$DISMISS_TEMP"
    chmod 0644 "$LOG"
}

stock_scan_event_guard() {
    EVENT_LOG="$DATA_ROOT/scan-event-guard-$BOOT_ID-$ROUTE.txt"
    {
        echo "build=$BUILD event_guard=start route=$ROUTE source=ActivityThread ACTION_REFRESH_DATABASE"
        echo "policy=cancel-exact-stock-database-job-only-no-component-disable-no-process-stop"
    } > "$EVENT_LOG"
    chmod 0644 "$EVENT_LOG"

    logcat -b main -v time ActivityThread:D '*:S' 2>/dev/null |
    while IFS= read EVENT_LINE; do
        case "$EVENT_LINE" in
            *SVC-SERVICE_ARGS*ACTION_REFRESH_DATABASE*DatabaseRefreshService*)
                if [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" != "rockbox" ]; then
                    echo "build=$BUILD event_guard=exit reason=route-changed line=$EVENT_LINE" >> "$EVENT_LOG"
                    chmod 0644 "$EVENT_LOG"
                    break
                fi
                EVENT_TEMP="$DATA_ROOT/.scan-event-cancel-$BOOT_ID.txt"
                am startservice -a "$STOCK_DATABASE_CANCEL_ACTION" \
                    -n "$STOCK_DATABASE_COMPONENT" > "$EVENT_TEMP" 2>&1
                EVENT_RESULT=$?
                {
                    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) event_guard=refresh-detected cancel_result=$EVENT_RESULT action=immediate-cancel-job-only"
                    echo "$EVENT_LINE"
                    cat "$EVENT_TEMP"
                } >> "$EVENT_LOG"
                rm -f "$EVENT_TEMP"
                chmod 0644 "$EVENT_LOG"
                ;;
        esac
    done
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
    echo "Y2 V68 bounded Android boot-completion bridge"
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
    echo "usb_policy=preserve-systemui-usb-storage-activity-while-cable-active"
    echo "usb_return_policy=session-latched-disconnect-rearm-plus-bounded-rapid-focus-guard"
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
if [ "$ROUTE" = "rockbox" ]; then
    stock_scan_event_guard &
    STOCK_SCAN_EVENT_GUARD_PID=$!
    log_event "event_guard=started pid=$STOCK_SCAN_EVENT_GUARD_PID trigger=dispatch-signal-confirmed"
fi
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

arm_quiescence_fast_window() {
    QUIESCENCE_TRIGGER="$1"
    QUIESCENCE_SECONDS="$2"
    read QUIESCENCE_NOW QUIESCENCE_IDLE < /proc/uptime
    QUIESCENCE_NOW=${QUIESCENCE_NOW%%.*}
    case "$QUIESCENCE_NOW" in
        ''|*[!0-9]*)
            QUIESCENCE_FAST_UNTIL=0
            ;;
        *)
            QUIESCENCE_CANDIDATE=$((QUIESCENCE_NOW + QUIESCENCE_SECONDS))
            if [ "$QUIESCENCE_CANDIDATE" -gt "$QUIESCENCE_FAST_UNTIL" ]; then
                QUIESCENCE_FAST_UNTIL=$QUIESCENCE_CANDIDATE
            fi
            ;;
    esac
    log_event "quiescence=fast-window action=armed trigger=$QUIESCENCE_TRIGGER seconds=$QUIESCENCE_SECONDS until=$QUIESCENCE_FAST_UNTIL cycle=$GUARD_CYCLE"
}

arm_post_usb_fast_window() {
    ARM_TRIGGER="$1"
    read NOW_UPTIME NOW_IDLE < /proc/uptime
    NOW_UPTIME=${NOW_UPTIME%%.*}
    case "$NOW_UPTIME" in
        ''|*[!0-9]*)
            POST_USB_FAST_UNTIL=0
            ;;
        *)
            POST_USB_FAST_UNTIL=$((NOW_UPTIME + POST_USB_FAST_SECONDS))
            ;;
    esac
    log_event "guard=post-usb-fast-window action=armed trigger=$ARM_TRIGGER seconds=$POST_USB_FAST_SECONDS until=$POST_USB_FAST_UNTIL cycle=$GUARD_CYCLE usb_state=$USB_GUARD_STATE session_latched=$USB_SESSION_LATCHED"
}

GUARD_CYCLE=0
USB_ACTIVITY_OBSERVED=0
USB_SESSION_LATCHED=0
POST_USB_FAST_UNTIL=0
QUIESCENCE_FAST_UNTIL=0
LAST_DATABASE_CANCEL_UPTIME=-1
LAST_STOCK_OVERLAY_BACK_UPTIME=-1
if [ "$ROUTE" = "rockbox" ]; then
    arm_quiescence_fast_window "post-boot-completion" "$QUIESCENCE_BOOT_FAST_SECONDS"
fi
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
    if [ "$ROUTE" = "rockbox" ] && [ "$CURRENT_BOOT_COMPLETED" = "1" ] &&
        snapshot_has_stock_overlay "$CURRENT_STATE"; then
        {
            echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) quiescence=stock-overlay-observed cycle=$GUARD_CYCLE action=cancel-database-and-reassert-target"
            echo "$CURRENT_STATE"
        } >> "$LOG"
        arm_quiescence_fast_window "stock-overlay-observed" "$QUIESCENCE_REARM_FAST_SECONDS"
        quiesce_stock_database "stock-overlay-observed"
        if power_is_awake_screen_on; then
            dismiss_stock_overlay_once "stock-overlay-observed"
            request_target "route-quiescence-stock-overlay"
        fi
    elif [ "$ROUTE" = "rockbox" ] && [ "$CURRENT_BOOT_COMPLETED" = "1" ] &&
        [ "$QUIESCENCE_FAST_UNTIL" -gt 0 ]; then
        # The streaming ActivityThread guard cancels each exact refresh event.
        # Keep this window only for rapid foreground recovery; avoid repeated
        # dumpsys/service calls on the MT6582.
        :
    fi
    USB_CABLE_NOW=0
    if [ "$ROUTE" = "rockbox" ] && usb_cable_active; then
        USB_CABLE_NOW=1
        if [ "$USB_SESSION_LATCHED" -eq 0 ]; then
            USB_SESSION_LATCHED=1
            log_event "guard=usb-session action=latched trigger=cable-active cycle=$GUARD_CYCLE usb_state=$USB_GUARD_STATE"
        fi
    fi
    if [ "$ROUTE" = "rockbox" ] && [ "$USB_SESSION_LATCHED" -eq 1 ] &&
        [ "$USB_CABLE_NOW" -eq 0 ]; then
        arm_post_usb_fast_window "cable-disconnected"
        USB_SESSION_LATCHED=0
        USB_ACTIVITY_OBSERVED=0
    elif [ "$ROUTE" = "rockbox" ] && [ "$USB_ACTIVITY_OBSERVED" -eq 1 ] &&
        ! snapshot_has_usb_storage_activity "$CURRENT_STATE"; then
        arm_post_usb_fast_window "activity-closed-cable-still-active"
        USB_ACTIVITY_OBSERVED=0
    fi
    if snapshot_has_target "$CURRENT_STATE"; then
        REMAINDER=$((GUARD_CYCLE % 10))
        if [ "$REMAINDER" -eq 0 ]; then
            log_event "guard=target-still-foreground cycle=$GUARD_CYCLE boot_completed=$CURRENT_BOOT_COMPLETED action=observe-only"
        fi
    elif [ "$ROUTE" = "rockbox" ] && snapshot_has_usb_storage_activity "$CURRENT_STATE" && usb_cable_active; then
        USB_ACTIVITY_OBSERVED=1
        USB_SESSION_LATCHED=1
        REMAINDER=$((GUARD_CYCLE % 5))
        if [ "$REMAINDER" -eq 0 ]; then
            {
                echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=usb-storage-foreground cycle=$GUARD_CYCLE usb_state=$USB_GUARD_STATE action=preserve-usb-activity"
                echo "$CURRENT_STATE"
            } >> "$LOG"
        fi
    else
        if [ "$CURRENT_BOOT_COMPLETED" = "1" ]; then
            if power_is_awake_screen_on; then
                {
                    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=target-lost-foreground cycle=$GUARD_CYCLE boot_completed=yes power=awake-screen-on action=request-target component=$TARGET_COMPONENT"
                    echo "$CURRENT_STATE"
                } >> "$LOG"
                if [ "$POST_USB_FAST_UNTIL" -gt 0 ]; then
                    request_target "post-usb-fast-focus-loss"
                else
                    request_target "steady-guard-awake-focus-loss"
                fi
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
    if [ "$QUIESCENCE_FAST_UNTIL" -gt 0 ]; then
        read QUIESCENCE_NOW QUIESCENCE_IDLE < /proc/uptime
        QUIESCENCE_NOW=${QUIESCENCE_NOW%%.*}
        case "$QUIESCENCE_NOW" in
            ''|*[!0-9]*)
                log_event "quiescence=fast-window action=clock-invalid-return-idle-cadence cycle=$GUARD_CYCLE"
                QUIESCENCE_FAST_UNTIL=0
                ;;
            *)
                if [ "$QUIESCENCE_NOW" -ge "$QUIESCENCE_FAST_UNTIL" ]; then
                    log_event "quiescence=fast-window action=complete cycle=$GUARD_CYCLE"
                    QUIESCENCE_FAST_UNTIL=0
                else
                    sleep 1
                    continue
                fi
                ;;
        esac
    fi
    if [ "$POST_USB_FAST_UNTIL" -gt 0 ]; then
        read NOW_UPTIME NOW_IDLE < /proc/uptime
        NOW_UPTIME=${NOW_UPTIME%%.*}
        case "$NOW_UPTIME" in
            ''|*[!0-9]*)
                log_event "guard=post-usb-fast-window action=clock-invalid-return-idle-cadence cycle=$GUARD_CYCLE"
                POST_USB_FAST_UNTIL=0
                sleep 1
                ;;
            *)
                if [ "$NOW_UPTIME" -ge "$POST_USB_FAST_UNTIL" ]; then
                    log_event "guard=post-usb-fast-window action=complete cycle=$GUARD_CYCLE"
                    POST_USB_FAST_UNTIL=0
                    sleep 1
                fi
                ;;
        esac
    else
        sleep 1
    fi
done

log_event "guard=exit route=$(getprop "$ROUTE_PROPERTY") expected=$ROUTE cycles=$GUARD_CYCLE"
exit 0
