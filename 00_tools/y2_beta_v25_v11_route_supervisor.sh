#!/system/bin/sh

# Beta V2.5 V11: preserve the accepted Beta V2 route without mutating the
# running Rockbox package or starting Java package-manager clients while the
# framework is reconciling a newly initialized data partition.
BUILD="y2-beta-v2.5-v11-corrected-native-readiness-supervisor"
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
STOCK_ISOLATION_MARKER="/data/system/y2_v25_stock_isolated"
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
            TMP="$TARGET/.y2_v25_v11_route_latest.txt.$$"
            if cp "$LOG" "$TMP" 2>/dev/null; then
                chmod 0644 "$TMP" 2>/dev/null
                mv "$TMP" "$TARGET/y2_v25_v11_route_latest.txt" 2>/dev/null || \
                    rm -f "$TMP" 2>/dev/null
            else
                rm -f "$TMP" 2>/dev/null
            fi
            BOOT_TMP="$TARGET/.y2_v25_v11_route_${BOOT_ID}.txt.$$"
            if cp "$LOG" "$BOOT_TMP" 2>/dev/null; then
                chmod 0644 "$BOOT_TMP" 2>/dev/null
                mv "$BOOT_TMP" "$TARGET/y2_v25_v11_route_${BOOT_ID}.txt" 2>/dev/null || \
                    rm -f "$BOOT_TMP" 2>/dev/null
            else
                rm -f "$BOOT_TMP" 2>/dev/null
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
LOG="$DATA_ROOT/v25-v11-route-$BOOT_ID.txt"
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

# Wait only on native Binder-service discovery. A Java package-path query here
# would start app_process while PackageManager may be doing its one-time scan.
FRAMEWORK_READY=0
FRAMEWORK_ATTEMPT=0
while [ "$FRAMEWORK_ATTEMPT" -lt 90 ]; do
    PACKAGE_SERVICE=$(service check package 2>/dev/null)
    ACTIVITY_SERVICE=$(service check activity 2>/dev/null)
    PACKAGE_FOUND=0
    ACTIVITY_FOUND=0
    case "$PACKAGE_SERVICE" in *"package: found"*) PACKAGE_FOUND=1 ;; esac
    case "$ACTIVITY_SERVICE" in *"activity: found"*) ACTIVITY_FOUND=1 ;; esac
    if [ "$PACKAGE_FOUND" -eq 1 ] && [ "$ACTIVITY_FOUND" -eq 1 ]; then
        FRAMEWORK_READY=1
        echo "framework_ready_attempt=$FRAMEWORK_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        break
    fi
    FRAMEWORK_ATTEMPT=$((FRAMEWORK_ATTEMPT + 1))
    pause_one_second
done
if [ "$FRAMEWORK_READY" -ne 1 ]; then
    echo "result=framework-timeout uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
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
        rm -f "$STOCK_ISOLATION_MARKER"
        echo "stock_component_policy=end uptime=$(cat /proc/uptime 2>/dev/null)"
    } >> "$LOG" 2>&1
    pause_one_second
fi

dispatch_route() {
    LABEL="$1"
    RESULT="$DATA_ROOT/.v25-v11-dispatch-$BOOT_ID-$$.txt"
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
BOOT_COMPLETE_GRACE=0
while [ "$SUPERVISOR_TICKS" -lt 90 ]; do
    [ "$(getprop "$TITLE_PROPERTY" 2>/dev/null)" = "1" ] && break
    if [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ]; then
        BOOT_COMPLETE_GRACE=$((BOOT_COMPLETE_GRACE + 1))
    else
        BOOT_COMPLETE_GRACE=0
    fi
    if [ "$REASSERTED" -eq 0 ] && [ "$BOOT_COMPLETE_GRACE" -ge 5 ]; then
        dispatch_route final-framework-reassert
        REASSERTED=1
        echo "supervisor_reasserted=1 uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
    fi
    SUPERVISOR_TICKS=$((SUPERVISOR_TICKS + 1))
    pause_one_second
done

# After the native title hold has ended and Rockbox root can present, isolate
# only the other app. Persist success so later Rockbox boots do not repeat five
# package mutations on their title-to-root critical path.
if [ "$(getprop "$TITLE_PROPERTY" 2>/dev/null)" = "1" ] \
        && { [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; }; then
    ISOLATION_GRACE=0
    while [ "$ISOLATION_GRACE" -lt 7 ]; do
        pause_one_second
        ISOLATION_GRACE=$((ISOLATION_GRACE + 1))
    done
    if [ -r "$STOCK_ISOLATION_MARKER" ]; then
        echo "deferred_stock_isolation=already-complete uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    else
        {
            echo "deferred_stock_isolation=begin uptime=$(cat /proc/uptime 2>/dev/null)"
            pm disable "$STOCK_BOOT"
            am force-stop "$STOCK_PACKAGE"
            pm disable "$STOCK_SD"
            pm disable "$STOCK_PLAY"
            pm disable "$STOCK_HOME"
            pm disable "$STOCK_MAIN"
            MARKER_TMP="$STOCK_ISOLATION_MARKER.tmp.$$"
            echo "boot_id=$BOOT_ID" > "$MARKER_TMP" && chmod 0600 "$MARKER_TMP" \
                && mv "$MARKER_TMP" "$STOCK_ISOLATION_MARKER"
            echo "deferred_stock_isolation=end uptime=$(cat /proc/uptime 2>/dev/null)"
        } >> "$LOG" 2>&1
    fi
fi
echo "supervisor_complete ticks=$SUPERVISOR_TICKS reasserted=$REASSERTED boot_complete_grace=$BOOT_COMPLETE_GRACE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log
exit 0
