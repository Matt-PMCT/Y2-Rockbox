#!/system/bin/sh

BUILD="y2-v52-observable-routes"
DATA_ROOT="/data/local/tmp/Y2_V52_DEBUG"
LOG="$DATA_ROOT/usb-rockbox.txt"
STATE_FILE="/sys/class/android_usb/android0/state"
ROUTE_PROPERTY="y2.firmware.route"
USB_ACTIVITY="com.android.systemui/.usb.UsbStorageActivity"

mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"

log_event() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"
    chmod 0644 "$LOG"
}

LAST_STATE="unknown"
PROMPTED=0
log_event "guard=start route=$(getprop $ROUTE_PROPERTY)"

while [ "$(getprop $ROUTE_PROPERTY)" = "rockbox" ]; do
    STATE=$(cat "$STATE_FILE" 2>/dev/null)
    if [ -z "$STATE" ]; then
        STATE="unknown"
    fi
    if [ "$STATE" != "$LAST_STATE" ]; then
        log_event "usb_state_change previous=$LAST_STATE current=$STATE config=$(getprop sys.usb.config) framework_state=$(getprop sys.usb.state)"
    fi

    if [ "$STATE" = "CONFIGURED" ] || [ "$STATE" = "CONNECTED" ]; then
        if [ "$PROMPTED" -eq 0 ]; then
            log_event "usb=$STATE action=start-usb-storage-activity"
            am start -n "$USB_ACTIVITY" >> "$LOG" 2>&1
            log_event "usb=$STATE action=start-result result=$?"
            PROMPTED=1
        fi
    else
        if [ "$LAST_STATE" = "CONFIGURED" ] || [ "$LAST_STATE" = "CONNECTED" ]; then
            log_event "usb=$STATE action=connection-ended"
        fi
        PROMPTED=0
    fi

    LAST_STATE="$STATE"
    sleep 1
done

log_event "guard=exit route=$(getprop $ROUTE_PROPERTY)"
exit 0
