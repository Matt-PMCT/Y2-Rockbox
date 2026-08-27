#!/system/bin/sh

BUILD="y2-beta2-p14-boot-presentation-v1-fast-route"
PHYSICAL_ROUTE="$1"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
ROUTE_MAP_FILE="/data/system/y2_boot_routes.conf"
EFFECTIVE_ROUTE_PROPERTY="y2.firmware.effective_route"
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
LOG="$DATA_ROOT/p14-route-$BOOT_ID.txt"
ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"
ROUTE_TMP="$ROUTE_FILE.tmp.$$"
{
    echo "build=$BUILD"
    echo "physical_route=$PHYSICAL_ROUTE"
    echo "route=$ROUTE"
    echo "boot_id=$BOOT_ID"
    echo "route_map_key=$MAP_KEY"
    echo "started_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$ROUTE_TMP" && chmod 0644 "$ROUTE_TMP" && mv "$ROUTE_TMP" "$ROUTE_FILE"
setprop "$EFFECTIVE_ROUTE_PROPERTY" "$ROUTE"

BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"
BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"
ANDROID_ROOT="/system"
ANDROID_DATA="/data"
ANDROID_STORAGE="/storage"
export BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE

ATTEMPT=0
while [ "$ATTEMPT" -lt 300 ]; do
    PACKAGE_READY=0
    ACTIVITY_READY=0
    service check package 2>&1 | grep -F "found" >/dev/null 2>&1 && PACKAGE_READY=1
    service check activity 2>&1 | grep -F "found" >/dev/null 2>&1 && ACTIVITY_READY=1
    if [ "$PACKAGE_READY" -eq 1 ] && [ "$ACTIVITY_READY" -eq 1 ]; then
        break
    fi
    ATTEMPT=$((ATTEMPT + 1))
    "$TOOLBOX" usleep 100000
done

if [ "$ATTEMPT" -ge 300 ]; then
    echo "result=services-timeout fail_open=yes" >> "$LOG"
    exit 0
fi

{
    echo "services_ready_attempt=$ATTEMPT"
    echo "services_ready_uptime=$(cat /proc/uptime 2>/dev/null)"
    pm enable "$ROUTER_HOME"
    pm enable "$ROCKBOX_ROUTE"
    pm enable "$ROCKBOX_STORAGE"
    pm enable "$ROCKBOX_MEDIA"
    if [ "$ROUTE" = "stock" ]; then
        pm enable "$STOCK_BOOT"
        pm enable "$STOCK_SD"
        pm enable "$STOCK_PLAY"
        pm enable "$STOCK_HOME"
        pm enable "$STOCK_MAIN"
    else
        pm disable "$STOCK_BOOT"
        pm disable "$STOCK_SD"
        pm disable "$STOCK_PLAY"
        pm disable "$STOCK_HOME"
        pm disable "$STOCK_MAIN"
        am force-stop "$STOCK_PACKAGE"
    fi
    echo "dispatch=begin"
    am start -n "$ROUTER_HOME" --es physical_route "$PHYSICAL_ROUTE" \
        --es route "$ROUTE" --es boot_id "$BOOT_ID"
    echo "dispatch_exit=$?"
    echo "dispatch_uptime=$(cat /proc/uptime 2>/dev/null)"
} >> "$LOG" 2>&1
chmod 0644 "$LOG"
exit 0
