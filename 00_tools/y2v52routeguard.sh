#!/system/bin/sh

BUILD="y2-v52-observable-routes"
DATA_ROOT="/data/local/tmp/Y2_V52_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"

mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"

log_event() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"
    chmod 0644 "$LOG"
}

kill_stock_processes() {
    ps | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                log_event "route=$ROUTE process=$NAME pid=$PID action=kill-process"
                kill -9 "$PID" >> "$LOG" 2>&1
                RESULT=$?
                log_event "route=$ROUTE process=$NAME pid=$PID action=kill-result result=$RESULT"
                ;;
        esac
    done
}

ROUTE=$(getprop "$ROUTE_PROPERTY")
LOG="$DATA_ROOT/guard-$ROUTE.txt"
case "$ROUTE" in
    rockbox|settings)
        ;;
    *)
        log_event "guard=refused route=$ROUTE"
        exit 0
        ;;
esac

log_event "guard=start route=$ROUTE package=$STOCK_PACKAGE mode=process-only-no-package-state"
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    kill_stock_processes
    sleep 1
done

log_event "guard=exit route=$(getprop "$ROUTE_PROPERTY") expected=$ROUTE"
exit 0
