#!/system/bin/sh

# Beta V2.5 Stage 1 V3: retain the accepted Beta V2 route and broker lifecycle,
# but do not launch Android's `content` client while Stock 3.2.0 is performing
# first-boot framework initialization.  Rockbox publishes the same authenticated
# protocol-v3 title record through SharedPreferences; this root-owned init guard
# validates its current boot ID directly.
BUILD="y2-beta-v2.5-stock-3.2.0-stage1-v3-direct-title-ready"
DATA_ROOT="${Y2_TEST_DATA_ROOT:-/data/local/tmp/Y2_V81_DEBUG}"
ROUTE_PROPERTY="y2.firmware.route"
EFFECTIVE_ROUTE_PROPERTY="y2.firmware.effective_route"
DISPATCH_PROPERTY="y2.p14.route_dispatched"
TITLE_PROPERTY="y2.bootanim.titlegate"
TOOLBOX="${Y2_TEST_TOOLBOX:-/system/bin/toolbox}"
BROKER_HELPER="${Y2_TEST_BROKER_HELPER:-/system/etc/y2_boot_route_broker.sh}"
SYSTEM_SHELL="${Y2_TEST_SYSTEM_SHELL:-/system/bin/sh}"
TITLE_PREF_PATHS="${Y2_TEST_TITLE_PREF_PATHS:-/data/data/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml /data/user/0/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml}"
EXPORT_ROOTS="${Y2_TEST_EXPORT_ROOTS:-/storage/sdcard0 /storage/sdcard1}"
FAIL_OPEN_SECONDS="${Y2_TEST_FAIL_OPEN_SECONDS:-45}"
UPTIME_SOURCE="${Y2_TEST_UPTIME_SOURCE:-/proc/uptime}"
BROKER_READY=0
BROKER_ERROR=""
BROKER_POLL_ERROR=""
EXPORT_PID=""
ROCKBOX_PACKAGE="org.rockbox"
ROCKBOX_ROUTE_RECEIVER="org.rockbox/org.rockbox.Y2FirmwareRouteReceiver"
ROCKBOX_STORAGE_RECEIVER="org.rockbox/org.rockbox.Y2StorageReceiver"
ROCKBOX_MEDIA_RECEIVER='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'

is_mounted() {
    WANTED="$1"
    [ -n "$Y2_TEST_EXPORT_ROOTS" ] && return 0
    while read DEVICE TARGET REST; do
        [ "$TARGET" = "$WANTED" ] && return 0
    done < /proc/mounts
    return 1
}

export_log() {
    for TARGET in $EXPORT_ROOTS; do
        if is_mounted "$TARGET" && [ -d "$TARGET" ]; then
            EXPORT_TMP="$TARGET/.y2_p14_v8_presentation_latest.txt.$$"
            if cp "$LOG" "$EXPORT_TMP" 2>/dev/null; then
                chmod 0644 "$EXPORT_TMP" 2>/dev/null
                if ! mv "$EXPORT_TMP" "$TARGET/y2_p14_v8_presentation_latest.txt" 2>/dev/null; then
                    rm -f "$EXPORT_TMP" 2>/dev/null
                fi
            else
                rm -f "$EXPORT_TMP" 2>/dev/null
            fi
        fi
    done
}

export_log_async() {
    if [ -n "$EXPORT_PID" ] && kill -0 "$EXPORT_PID" 2>/dev/null; then
        return
    fi
    export_log &
    EXPORT_PID=$!
}

pause_one_second() {
    "$TOOLBOX" sleep 1
}

uptime_seconds() {
    UPTIME_VALUE=$(cat "$UPTIME_SOURCE" 2>/dev/null)
    UPTIME_VALUE=${UPTIME_VALUE%% *}
    UPTIME_VALUE=${UPTIME_VALUE%%.*}
    case "$UPTIME_VALUE" in
        ''|*[!0-9]*) UPTIME_VALUE=0 ;;
    esac
}

BOOT_ID="${Y2_TEST_BOOT_ID:-$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)}"
[ -n "$BOOT_ID" ] || BOOT_ID="noid"
PHYSICAL_ROUTE=$(getprop "$ROUTE_PROPERTY" 2>/dev/null)
mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"
LOG="$DATA_ROOT/p14-v8-presentation-$BOOT_ID.txt"
setprop "$TITLE_PROPERTY" 0
uptime_seconds
START_SECONDS=$UPTIME_VALUE
echo "build=$BUILD boot_id=$BOOT_ID physical_route=$PHYSICAL_ROUTE started_uptime=$(cat /proc/uptime 2>/dev/null)" > "$LOG"
chmod 0644 "$LOG"

log_event() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"
    chmod 0644 "$LOG"
}

read_title_ready() {
    TITLE_READY_RECORD=""
    TITLE_READY_PATH=""
    for PREF_PATH in $TITLE_PREF_PATHS; do
        if [ -r "$PREF_PATH" ]; then
            PREF_RECORD=$(cat "$PREF_PATH" 2>/dev/null)
            case "$PREF_RECORD" in
                *'<string name="protocol_version">3</string>'*) ;;
                *) continue ;;
            esac
            case "$PREF_RECORD" in
                *'<string name="boot_id">'"$BOOT_ID"'</string>'*) ;;
                *) continue ;;
            esac
            case "$PREF_RECORD" in
                *'<string name="route">rockbox</string>'*) ;;
                *) continue ;;
            esac
            case "$PREF_RECORD" in
                *'<string name="title_ready">1</string>'*) ;;
                *) continue ;;
            esac
            TITLE_READY_RECORD="$PREF_RECORD"
            TITLE_READY_PATH="$PREF_PATH"
            return 0
        fi
    done
    return 1
}

run_system_broker() {
    if [ ! -r "$BROKER_HELPER" ]; then
        CURRENT_BROKER_ERROR="helper-missing path=$BROKER_HELPER"
        if [ "$CURRENT_BROKER_ERROR" != "$BROKER_ERROR" ]; then
            log_event "system_broker=unavailable $CURRENT_BROKER_ERROR"
            BROKER_ERROR="$CURRENT_BROKER_ERROR"
        fi
        BROKER_READY=0
        return
    fi

    if [ "$BROKER_READY" -ne 1 ]; then
        BROKER_OUTPUT=$("$SYSTEM_SHELL" "$BROKER_HELPER" ready \
            "$ROUTE" "$BOOT_ID" "$LOG" 2>&1)
        BROKER_EXIT=$?
        if [ "$BROKER_EXIT" -eq 0 ]; then
            BROKER_READY=1
            BROKER_ERROR=""
            log_event "system_broker=launcher-ready helper=$BROKER_HELPER boot_id=$BOOT_ID route=$ROUTE"
        else
            CURRENT_BROKER_ERROR="helper-ready-failed exit=$BROKER_EXIT output=$BROKER_OUTPUT"
            if [ "$CURRENT_BROKER_ERROR" != "$BROKER_ERROR" ]; then
                log_event "system_broker=unavailable $CURRENT_BROKER_ERROR"
                BROKER_ERROR="$CURRENT_BROKER_ERROR"
            fi
            return
        fi
    fi

    BROKER_OUTPUT=$("$SYSTEM_SHELL" "$BROKER_HELPER" poll \
        "$ROUTE" "$BOOT_ID" "$LOG" 2>&1)
    BROKER_EXIT=$?
    if [ "$BROKER_EXIT" -eq 0 ]; then
        BROKER_POLL_ERROR=""
        return
    fi
    CURRENT_POLL_ERROR="helper-poll-failed exit=$BROKER_EXIT output=$BROKER_OUTPUT"
    if [ "$CURRENT_POLL_ERROR" != "$BROKER_POLL_ERROR" ]; then
        log_event "system_broker=helper-error $CURRENT_POLL_ERROR"
        BROKER_POLL_ERROR="$CURRENT_POLL_ERROR"
    fi
}

ROUTE=""
PRESENTATION_RELEASED=0
CYCLE=0
while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do
    CANDIDATE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
    DISPATCHED=$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)
    RELEASE=""

    if [ "$PRESENTATION_RELEASED" -eq 1 ]; then
        if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then
            run_system_broker
        fi
        pause_one_second
        CYCLE=$((CYCLE + 1))
        continue
    fi

    if [ -n "$ROUTE" ] && [ "$DISPATCHED" = "$BOOT_ID" ]; then
        if [ "$ROUTE" = "rockbox" ]; then
            if read_title_ready; then
                RELEASE="rockbox-complete-final-title-direct-record"
            else
                pause_one_second
            fi
        elif [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; then
            FOCUS=$(dumpsys activity activities 2>/dev/null | \
                grep -E "mResumedActivity|mFocusedActivity")
            case "$ROUTE:$FOCUS" in
                stock:*"com.innioasis.y2/"*) RELEASE="stock-foreground" ;;
                settings:*"org.rockbox/.Y2BootSettingsActivity"*) RELEASE="settings-foreground" ;;
            esac
            [ -z "$RELEASE" ] && pause_one_second
        else
            pause_one_second
        fi
    else
        pause_one_second
    fi

    # Presentation may never strand a functional player. Use actual elapsed
    # uptime rather than query/cycle count. Current-boot route dispatch is a
    # sufficient hard-bound fallback; do not synchronously call Android here.
    uptime_seconds
    ELAPSED_SECONDS=$((UPTIME_VALUE - START_SECONDS))
    if [ -z "$RELEASE" ] && [ "$ROUTE" = "rockbox" ] \
            && [ "$DISPATCHED" = "$BOOT_ID" ] \
            && [ "$ELAPSED_SECONDS" -ge "$FAIL_OPEN_SECONDS" ]; then
        RELEASE="rockbox-current-boot-dispatch-hard-bound"
    fi

    if [ -n "$RELEASE" ]; then
        setprop "$TITLE_PROPERTY" 1
        if { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; } \
                && [ -w /sys/class/timed_output/vibrator/enable ]; then
            echo 65 > /sys/class/timed_output/vibrator/enable
        fi
        echo "event=presentation-release route=$ROUTE reason=$RELEASE cycle=$CYCLE elapsed=$ELAPSED_SECONDS uptime=$(cat /proc/uptime 2>/dev/null) title_record=$TITLE_READY_PATH" >> "$LOG"
        chmod 0644 "$LOG"
        export_log_async
        if [ "$RELEASE" = "stock-foreground" ]; then
            pm disable "$ROCKBOX_ROUTE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_STORAGE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_MEDIA_RECEIVER" >> "$LOG" 2>&1
            am force-stop "$ROCKBOX_PACKAGE" >> "$LOG" 2>&1
            echo "event=stock-rockbox-isolation-complete uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
            chmod 0644 "$LOG"
            export_log_async
            exit 0
        fi
        PRESENTATION_RELEASED=1
        log_event "guard=presentation-complete persistent_system_broker=armed route=$ROUTE"
        continue
    fi

    REMAINDER=$((CYCLE % 4))
    [ "$REMAINDER" -eq 0 ] && export_log_async
    CYCLE=$((CYCLE + 1))
done

setprop "$TITLE_PROPERTY" 1
echo "event=physical-route-changed-fail-open cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log_async
exit 0
