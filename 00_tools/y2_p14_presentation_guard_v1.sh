#!/system/bin/sh

BUILD="y2-beta2-p14-boot-presentation-v1-title-gate"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
EFFECTIVE_ROUTE_PROPERTY="y2.firmware.effective_route"
TITLE_PROPERTY="y2.bootanim.titlegate"
TITLE_FILE="/data/data/org.rockbox/files/y2_boot_title_ready.txt"
ROUTER_HOME="org.rockbox/.Y2FirmwareHomeActivity"
STOCK_PACKAGE="com.innioasis.y2"
ROCKBOX_PACKAGE="org.rockbox"
ROCKBOX_ROUTE_RECEIVER="org.rockbox/org.rockbox.Y2FirmwareRouteReceiver"
ROCKBOX_STORAGE_RECEIVER="org.rockbox/org.rockbox.Y2StorageReceiver"
ROCKBOX_MEDIA_RECEIVER="org.rockbox/org.rockbox.Helper.MediaButtonReceiver\$MediaReceiver"
TOOLBOX="/system/bin/toolbox"

read_kv() {
    FILE="$1"
    KEY="$2"
    [ -r "$FILE" ] || return 1
    while IFS= read LINE || [ -n "$LINE" ]; do
        case "$LINE" in "$KEY="*) echo "${LINE#*=}"; return 0 ;; esac
    done < "$FILE"
    return 1
}

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
[ -n "$BOOT_ID" ] || BOOT_ID="noid"
PHYSICAL_ROUTE=$(getprop "$ROUTE_PROPERTY" 2>/dev/null)
mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"
LOG="$DATA_ROOT/p14-presentation-$BOOT_ID.txt"
setprop "$TITLE_PROPERTY" 0
echo "build=$BUILD boot_id=$BOOT_ID physical_route=$PHYSICAL_ROUTE started_uptime=$(cat /proc/uptime 2>/dev/null)" > "$LOG"
chmod 0644 "$LOG"

ROUTE=""
CYCLE=0
REASSERTED=0
READY_HAPTIC=0
while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do
    CANDIDATE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
    RELEASE=""

    if [ "$ROUTE" = "rockbox" ] && [ -r "$TITLE_FILE" ]; then
        FILE_BOOT_ID=$(read_kv "$TITLE_FILE" boot_id)
        FILE_ROUTE=$(read_kv "$TITLE_FILE" route)
        FILE_READY=$(read_kv "$TITLE_FILE" title_ready)
        if [ "$FILE_BOOT_ID" = "$BOOT_ID" ] && \
           [ "$FILE_ROUTE" = "rockbox" ] && [ "$FILE_READY" = "1" ]; then
            RELEASE="rockbox-complete-title-frame"
        fi
    fi

    REMAINDER=$((CYCLE % 5))
    if [ -z "$RELEASE" ] && [ "$REMAINDER" -eq 0 ] && \
       { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; }; then
        FOCUS=$(dumpsys activity activities 2>/dev/null | \
            grep -E "mResumedActivity|mFocusedActivity")
        case "$ROUTE:$FOCUS" in
            stock:*"com.innioasis.y2/"*) RELEASE="stock-foreground" ;;
            settings:*"org.rockbox/.Y2BootSettingsActivity"*) RELEASE="settings-foreground" ;;
        esac
    fi

    read UPTIME_RAW UPTIME_IDLE < /proc/uptime
    UPTIME_SECONDS=${UPTIME_RAW%%.*}
    case "$UPTIME_SECONDS" in ''|*[!0-9]*) UPTIME_SECONDS=0 ;; esac

    if [ "$REASSERTED" -eq 0 ] && [ "$UPTIME_SECONDS" -ge 22 ] && \
       { [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; }; then
        REASSERTED=1
        am start -n "$ROUTER_HOME" --es physical_route "$PHYSICAL_ROUTE" \
            --es route "$ROUTE" --es boot_id "$BOOT_ID" >> "$LOG" 2>&1
        echo "event=bounded-router-reassert route=$ROUTE uptime=$UPTIME_SECONDS" >> "$LOG"
    fi

    if [ -z "$RELEASE" ] && [ "$UPTIME_SECONDS" -ge 35 ]; then
        RELEASE="presentation-timeout-fail-open-$ROUTE"
    fi

    if [ -n "$RELEASE" ]; then
        if [ "$RELEASE" = "stock-foreground" ]; then
            # Preserve the accepted Stock-route isolation contract. Do this
            # only after Stock owns the foreground so it cannot delay or
            # contaminate the no-button Rockbox startup path.
            pm disable "$ROCKBOX_ROUTE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_STORAGE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_MEDIA_RECEIVER" >> "$LOG" 2>&1
            am force-stop "$ROCKBOX_PACKAGE" >> "$LOG" 2>&1
            echo "event=stock-rockbox-isolation-complete uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        fi
        setprop "$TITLE_PROPERTY" 1
        if { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; } && \
           [ "$READY_HAPTIC" -eq 0 ] && \
           [ -w /sys/class/timed_output/vibrator/enable ]; then
            echo 65 > /sys/class/timed_output/vibrator/enable
            READY_HAPTIC=1
        fi
        echo "event=presentation-release route=$ROUTE reason=$RELEASE cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        exit 0
    fi

    CYCLE=$((CYCLE + 1))
    "$TOOLBOX" usleep 50000
done

setprop "$TITLE_PROPERTY" 1
echo "event=physical-route-changed-fail-open cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
exit 0
