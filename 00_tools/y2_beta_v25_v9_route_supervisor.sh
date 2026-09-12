#!/system/bin/sh

# Beta V2.5 V9: preserve the accepted Beta V2 route without mutating the
# running Rockbox package.  Android 4.4 kills an application when `pm enable`
# changes one of its components, even when that application is the active HOME.
BUILD="y2-beta-v2.5-v9-no-rockbox-mutation-supervisor"
PHYSICAL_ROUTE="$1"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
ROUTE_MAP_FILE="/data/system/y2_boot_routes.conf"
EFFECTIVE_ROUTE_PROPERTY="y2.firmware.effective_route"
DISPATCH_PROPERTY="y2.p14.route_dispatched"
TITLE_PROPERTY="y2.bootanim.titlegate"
ROUTER_HOME="org.rockbox/.Y2FirmwareHomeActivity"
STOCK_PACKAGE="com.innioasis.y2"
STOCK_BOOT="com.innioasis.y2/com.innioasis.y1.receiver.BootCompletedReceiver"
STOCK_SD="com.innioasis.y2/com.innioasis.y1.receiver.SDReceiver"
STOCK_PLAY="com.innioasis.y2/com.innioasis.y1.ui.receiver.PlayControllerReceiver"
STOCK_HOME="com.innioasis.y2/com.innioasis.y1.activity.SplashActivity"
STOCK_MAIN="com.innioasis.y2/com.innioasis.y1.activity.MainActivity"
TOOLBOX="/system/bin/toolbox"
CANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"

read_kv() {
    FILE="$1"
    KEY="$2"
    [ -r "$FILE" ] || return 1
    while IFS= read LINE || [ -n "$LINE" ]; do
        case "$LINE" in "$KEY="*) echo "${LINE#*=}"; return 0 ;; esac
    done < "$FILE"
    return 1
}

is_mounted() {
    WANTED="$1"
    while read DEVICE TARGET REST; do
        [ "$TARGET" = "$WANTED" ] && return 0
    done < /proc/mounts
    return 1
}

export_log() {
    for TARGET in /storage/sdcard0 /storage/sdcard1; do
        if is_mounted "$TARGET" && [ -d "$TARGET" ]; then
            TMP="$TARGET/.y2_v25_v9_route_latest.txt.$$"
            if cp "$LOG" "$TMP" 2>/dev/null; then
                chmod 0644 "$TMP" 2>/dev/null
                mv "$TMP" "$TARGET/y2_v25_v9_route_latest.txt" 2>/dev/null || \
                    rm -f "$TMP" 2>/dev/null
            else
                rm -f "$TMP" 2>/dev/null
            fi
        fi
    done
}

pause_one_second() {
    "$TOOLBOX" sleep 1
}

bounded_command() {
    OUTPUT="$1"
    shift
    "$@" > "$OUTPUT" 2>&1 &
    COMMAND_PID=$!
    COMMAND_TICKS=0
    while kill -0 "$COMMAND_PID" 2>/dev/null && [ "$COMMAND_TICKS" -lt 3 ]; do
        pause_one_second
        COMMAND_TICKS=$((COMMAND_TICKS + 1))
    done
    if kill -0 "$COMMAND_PID" 2>/dev/null; then
        kill "$COMMAND_PID" 2>/dev/null
        wait "$COMMAND_PID" 2>/dev/null
        return 124
    fi
    wait "$COMMAND_PID" 2>/dev/null
    return $?
}

case "$PHYSICAL_ROUTE" in
    stock)
        case "$(cat /proc/boot_mode 2>/dev/null)" in
            *"UNKNOWN BOOT"*) PHYSICAL_ROUTE="settings" ;;
        esac
        ;;
esac

case "$PHYSICAL_ROUTE" in
    stock) MAP_KEY="no_button"; ROUTE="rockbox" ;;
    settings) MAP_KEY="volume_up"; ROUTE="stock" ;;
    rockbox) MAP_KEY="volume_down"; ROUTE="settings" ;;
    *) MAP_KEY="unsupported"; ROUTE="rockbox" ;;
esac
if [ "$(read_kv "$ROUTE_MAP_FILE" version)" = "1" ]; then
    CANDIDATE=$(read_kv "$ROUTE_MAP_FILE" "$MAP_KEY")
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
fi

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
[ -n "$BOOT_ID" ] || BOOT_ID="noid"
mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"
LOG="$DATA_ROOT/v25-v9-route-$BOOT_ID.txt"
ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"
ROUTE_TMP="$ROUTE_FILE.tmp.$$"
{
    echo "build=$BUILD"
    echo "physical_route=$PHYSICAL_ROUTE"
    echo "route=$ROUTE"
    echo "boot_id=$BOOT_ID"
    echo "route_map_key=$MAP_KEY"
    echo "started_uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "policy=no-org.rockbox-component-mutation"
} > "$LOG"
{
    echo "physical_route=$PHYSICAL_ROUTE"
    echo "route=$ROUTE"
    echo "boot_id=$BOOT_ID"
} > "$ROUTE_TMP" && chmod 0644 "$ROUTE_TMP" && mv "$ROUTE_TMP" "$ROUTE_FILE"
setprop "$EFFECTIVE_ROUTE_PROPERTY" "$ROUTE"
setprop "$DISPATCH_PROPERTY" ""

BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"
BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"
ANDROID_ROOT="/system"
ANDROID_DATA="/data"
ANDROID_STORAGE="/storage"
export BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE

case "$ROUTE" in
    stock) REQUIRED_PACKAGE="$STOCK_PACKAGE" ;;
    *) REQUIRED_PACKAGE="org.rockbox" ;;
esac

# Start as soon as Package Manager accepts a real query.  Do not wait for
# sys.boot_completed: the accepted Beta V2 reaches its visible root before it.
PACKAGE_READY=0
PACKAGE_ATTEMPT=0
while [ "$PACKAGE_ATTEMPT" -lt 45 ]; do
    RESULT="$DATA_ROOT/.v25-v9-package-$BOOT_ID-$$.txt"
    bounded_command "$RESULT" pm path "$REQUIRED_PACKAGE"
    EXIT_CODE=$?
    if [ "$EXIT_CODE" -eq 0 ] && grep -F "package:" "$RESULT" >/dev/null 2>&1; then
        PACKAGE_READY=1
        echo "package_ready_attempt=$PACKAGE_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        rm -f "$RESULT"
        break
    fi
    rm -f "$RESULT"
    PACKAGE_ATTEMPT=$((PACKAGE_ATTEMPT + 1))
    pause_one_second
done
if [ "$PACKAGE_READY" -ne 1 ]; then
    echo "result=package-timeout uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi

# Only Stock needs state repair because a previous Rockbox route can disable
# Stock components.  Never invoke pm enable/disable for org.rockbox here.
if [ "$ROUTE" = "stock" ]; then
    {
        echo "stock_component_policy=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm enable "$STOCK_BOOT"
        pm enable "$STOCK_SD"
        pm enable "$STOCK_PLAY"
        pm enable "$STOCK_HOME"
        pm enable "$STOCK_MAIN"
        echo "stock_component_policy=end uptime=$(cat /proc/uptime 2>/dev/null)"
    } >> "$LOG" 2>&1
    pause_one_second
fi

dispatch_route() {
    LABEL="$1"
    RESULT="$DATA_ROOT/.v25-v9-dispatch-$BOOT_ID-$$.txt"
    bounded_command "$RESULT" am start -n "$ROUTER_HOME" \
        --es physical_route "$PHYSICAL_ROUTE" --es route "$ROUTE" \
        --es boot_id "$BOOT_ID"
    EXIT_CODE=$?
    ACCEPTED=0
    if [ "$EXIT_CODE" -eq 0 ] \
            && grep -F "org.rockbox/.Y2FirmwareHomeActivity" "$RESULT" >/dev/null 2>&1 \
            && ! grep -F "Error:" "$RESULT" >/dev/null 2>&1; then
        ACCEPTED=1
        setprop "$DISPATCH_PROPERTY" "$BOOT_ID"
    fi
    {
        echo "dispatch=$LABEL exit=$EXIT_CODE accepted=$ACCEPTED uptime=$(cat /proc/uptime 2>/dev/null)"
        cat "$RESULT"
    } >> "$LOG"
    rm -f "$RESULT"
    [ "$ACCEPTED" -eq 1 ]
}

DISPATCH_ATTEMPT=0
while [ "$DISPATCH_ATTEMPT" -lt 15 ]; do
    dispatch_route initial && break
    DISPATCH_ATTEMPT=$((DISPATCH_ATTEMPT + 1))
    pause_one_second
done
if [ "$DISPATCH_ATTEMPT" -ge 15 ]; then
    echo "result=initial-dispatch-timeout uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi
echo "result=initial-dispatch-accepted attempt=$DISPATCH_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log

# Stay alive through first-boot Package Manager reconciliation.  If the title
# is already authenticated, no second Activity launch occurs.  Otherwise make
# exactly one harmless nonblocking reassert after final boot completion.
SUPERVISOR_TICKS=0
REASSERTED=0
while [ "$SUPERVISOR_TICKS" -lt 90 ]; do
    [ "$(getprop "$TITLE_PROPERTY" 2>/dev/null)" = "1" ] && break
    if [ "$REASSERTED" -eq 0 ] \
            && [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ]; then
        dispatch_route final-framework-reassert
        REASSERTED=1
        echo "supervisor_reasserted=1 uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
    fi
    SUPERVISOR_TICKS=$((SUPERVISOR_TICKS + 1))
    pause_one_second
done

# After a proven destination owns presentation, isolate only the other app.
if [ "$(getprop "$TITLE_PROPERTY" 2>/dev/null)" = "1" ] \
        && { [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; }; then
    pause_one_second
    pause_one_second
    {
        echo "deferred_stock_isolation=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm disable "$STOCK_BOOT"
        am force-stop "$STOCK_PACKAGE"
        pm disable "$STOCK_SD"
        pm disable "$STOCK_PLAY"
        pm disable "$STOCK_HOME"
        pm disable "$STOCK_MAIN"
        echo "deferred_stock_isolation=end uptime=$(cat /proc/uptime 2>/dev/null)"
    } >> "$LOG" 2>&1
fi
echo "supervisor_complete ticks=$SUPERVISOR_TICKS reasserted=$REASSERTED uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log
exit 0
