#!/system/bin/sh

BUILD="y2-beta2-p14-boot-presentation-v5-state-preserving-async-route"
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
ROCKBOX_ROUTE="org.rockbox/org.rockbox.Y2FirmwareRouteReceiver"
ROCKBOX_STORAGE="org.rockbox/org.rockbox.Y2StorageReceiver"
ROCKBOX_MEDIA='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'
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
            cp "$LOG" "$TARGET/y2_p14_v5_route_latest.txt" 2>/dev/null
            chmod 0644 "$TARGET/y2_p14_v5_route_latest.txt" 2>/dev/null
        fi
    done
}

pause_one_second() {
    "$TOOLBOX" sleep 1
}

# Android 4.4 Java command clients can exist before their services are usable.
# Bound each probe so a wedged client cannot own the boot path indefinitely.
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
LOG="$DATA_ROOT/p14-v5-route-$BOOT_ID.txt"
ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"
ROUTE_TMP="$ROUTE_FILE.tmp.$$"
{
    echo "build=$BUILD"
    echo "physical_route=$PHYSICAL_ROUTE"
    echo "route=$ROUTE"
    echo "boot_id=$BOOT_ID"
    echo "route_map_key=$MAP_KEY"
    echo "started_uptime=$(cat /proc/uptime 2>/dev/null)"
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

PACKAGE_READY=0
PACKAGE_ATTEMPT=0
while [ "$PACKAGE_ATTEMPT" -lt 30 ]; do
    PACKAGE_RESULT="$DATA_ROOT/.p14-v5-package-$BOOT_ID-$$.txt"
    bounded_command "$PACKAGE_RESULT" pm path "$REQUIRED_PACKAGE"
    PACKAGE_EXIT=$?
    if [ "$PACKAGE_EXIT" -eq 0 ] && grep -F "package:" "$PACKAGE_RESULT" \
            >/dev/null 2>&1; then
        PACKAGE_READY=1
        {
            echo "package_ready_attempt=$PACKAGE_ATTEMPT exit=$PACKAGE_EXIT uptime=$(cat /proc/uptime 2>/dev/null)"
            cat "$PACKAGE_RESULT"
        } >> "$LOG"
        rm -f "$PACKAGE_RESULT"
        break
    fi
    {
        echo "package_not_ready_attempt=$PACKAGE_ATTEMPT exit=$PACKAGE_EXIT uptime=$(cat /proc/uptime 2>/dev/null)"
        cat "$PACKAGE_RESULT"
    } >> "$LOG"
    rm -f "$PACKAGE_RESULT"
    PACKAGE_ATTEMPT=$((PACKAGE_ATTEMPT + 1))
    pause_one_second
done

if [ "$PACKAGE_READY" -ne 1 ]; then
    echo "result=package-timeout attempts=$PACKAGE_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi

# Component state is applied exactly once after Package Manager accepts a real
# package command and strictly before the application is launched.
POLICY_OK=1
if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then
    {
        echo "pre_dispatch_rockbox_policy=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm enable "$ROCKBOX_ROUTE" || POLICY_OK=0
        pm enable "$ROCKBOX_STORAGE" || POLICY_OK=0
        pm enable "$ROCKBOX_MEDIA" || POLICY_OK=0
        echo "pre_dispatch_rockbox_policy=end ok=$POLICY_OK uptime=$(cat /proc/uptime 2>/dev/null)"
    } >> "$LOG" 2>&1
else
    {
        echo "pre_dispatch_stock_policy=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm enable "$STOCK_BOOT" || POLICY_OK=0
        pm enable "$STOCK_SD" || POLICY_OK=0
        pm enable "$STOCK_PLAY" || POLICY_OK=0
        pm enable "$STOCK_HOME" || POLICY_OK=0
        pm enable "$STOCK_MAIN" || POLICY_OK=0
        echo "pre_dispatch_stock_policy=end ok=$POLICY_OK uptime=$(cat /proc/uptime 2>/dev/null)"
    } >> "$LOG" 2>&1
fi
if [ "$POLICY_OK" -ne 1 ]; then
    echo "result=component-policy-failed uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi
pause_one_second

# Do not use am -W: KitKat waits for a drawn window and V4 blocked here for
# 33.834 seconds. A successful nonblocking start accepts the authenticated
# HOME intent; title/root readiness remains a separate presentation proof.
DISPATCH_OK=0
DISPATCH_ATTEMPT=0
while [ "$DISPATCH_ATTEMPT" -lt 15 ]; do
    DISPATCH_RESULT="$DATA_ROOT/.p14-v5-dispatch-$BOOT_ID-$$.txt"
    bounded_command "$DISPATCH_RESULT" am start -n "$ROUTER_HOME" \
        --es physical_route "$PHYSICAL_ROUTE" --es route "$ROUTE" \
        --es boot_id "$BOOT_ID"
    DISPATCH_EXIT=$?
    if [ "$DISPATCH_EXIT" -eq 0 ] \
            && grep -F "org.rockbox/.Y2FirmwareHomeActivity" \
                "$DISPATCH_RESULT" >/dev/null 2>&1 \
            && ! grep -F "Error:" "$DISPATCH_RESULT" >/dev/null 2>&1; then
        DISPATCH_OK=1
    fi
    {
        echo "dispatch_attempt=$DISPATCH_ATTEMPT exit=$DISPATCH_EXIT accepted=$DISPATCH_OK uptime=$(cat /proc/uptime 2>/dev/null)"
        cat "$DISPATCH_RESULT"
    } >> "$LOG"
    rm -f "$DISPATCH_RESULT"
    [ "$DISPATCH_OK" -eq 1 ] && break
    DISPATCH_ATTEMPT=$((DISPATCH_ATTEMPT + 1))
    pause_one_second
done

if [ "$DISPATCH_OK" -ne 1 ]; then
    echo "result=dispatch-timeout attempts=$DISPATCH_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi

setprop "$DISPATCH_PROPERTY" "$BOOT_ID"
echo "result=dispatch-accepted-nonblocking attempt=$DISPATCH_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"

# Isolation and evidence are deliberately outside the launch-critical path.
# Wait until the destination owns presentation, then touch only the other app.
deferred_finish() {
    DEFERRED_TICKS=0
    while [ "$(getprop "$TITLE_PROPERTY" 2>/dev/null)" != "1" ] \
            && [ "$DEFERRED_TICKS" -lt 60 ]; do
        pause_one_second
        DEFERRED_TICKS=$((DEFERRED_TICKS + 1))
    done
    pause_one_second
    pause_one_second
    if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then
        echo "deferred_stock_isolation=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm disable "$STOCK_BOOT"
        am force-stop "$STOCK_PACKAGE"
        pm disable "$STOCK_SD"
        pm disable "$STOCK_PLAY"
        pm disable "$STOCK_HOME"
        pm disable "$STOCK_MAIN"
        echo "deferred_stock_isolation=end uptime=$(cat /proc/uptime 2>/dev/null)"
    fi
    chmod 0644 "$LOG"
    export_log
}
deferred_finish >> "$LOG" 2>&1 &

exit 0
