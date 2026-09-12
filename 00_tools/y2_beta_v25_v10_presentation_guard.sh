#!/system/bin/sh

# Beta V2.5 V10: release the native animation only for an authenticated title,
# a proven foreground destination, or an explicit route change.  A timer plus
# route dispatch alone is not presentation evidence and caused V8 artifacts.
BUILD="y2-beta-v2.5-v10-authenticated-presentation"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
EFFECTIVE_ROUTE_PROPERTY="y2.firmware.effective_route"
DISPATCH_PROPERTY="y2.p14.route_dispatched"
TITLE_PROPERTY="y2.bootanim.titlegate"
TOOLBOX="/system/bin/toolbox"
BROKER_HELPER="/system/etc/y2_boot_route_broker.sh"
SYSTEM_SHELL="/system/bin/sh"
BROKER_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"
TITLE_PREF_PATHS="/data/data/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml /data/user/0/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml"
ROCKBOX_PACKAGE="org.rockbox"
ROCKBOX_ROUTE_RECEIVER="org.rockbox/org.rockbox.Y2FirmwareRouteReceiver"
ROCKBOX_STORAGE_RECEIVER="org.rockbox/org.rockbox.Y2StorageReceiver"
ROCKBOX_MEDIA_RECEIVER='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'

pause_one_second() { "$TOOLBOX" sleep 1; }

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
            TMP="$TARGET/.y2_v25_v10_presentation_latest.txt.$$"
            if cp "$LOG" "$TMP" 2>/dev/null; then
                chmod 0644 "$TMP" 2>/dev/null
                mv "$TMP" "$TARGET/y2_v25_v10_presentation_latest.txt" 2>/dev/null || \
                    rm -f "$TMP" 2>/dev/null
            else
                rm -f "$TMP" 2>/dev/null
            fi
            BOOT_TMP="$TARGET/.y2_v25_v10_presentation_${BOOT_ID}.txt.$$"
            if cp "$LOG" "$BOOT_TMP" 2>/dev/null; then
                chmod 0644 "$BOOT_TMP" 2>/dev/null
                mv "$BOOT_TMP" "$TARGET/y2_v25_v10_presentation_${BOOT_ID}.txt" 2>/dev/null || \
                    rm -f "$BOOT_TMP" 2>/dev/null
            else
                rm -f "$BOOT_TMP" 2>/dev/null
            fi
        fi
    done
}

read_title_ready() {
    TITLE_READY_PATH=""
    for PREF_PATH in $TITLE_PREF_PATHS; do
        [ -r "$PREF_PATH" ] || continue
        PREF_RECORD=$(cat "$PREF_PATH" 2>/dev/null)
        case "$PREF_RECORD" in *'<string name="protocol_version">3</string>'*) ;; *) continue ;; esac
        case "$PREF_RECORD" in *'<string name="boot_id">'"$BOOT_ID"'</string>'*) ;; *) continue ;; esac
        case "$PREF_RECORD" in *'<string name="route">rockbox</string>'*) ;; *) continue ;; esac
        case "$PREF_RECORD" in *'<string name="title_ready">1</string>'*) ;; *) continue ;; esac
        TITLE_READY_PATH="$PREF_PATH"
        return 0
    done
    return 1
}

run_system_broker() {
    [ -r "$BROKER_HELPER" ] || return
    if [ "$BROKER_READY" -ne 1 ]; then
        BOOTCLASSPATH="$BROKER_BOOTCLASSPATH" "$SYSTEM_SHELL" "$BROKER_HELPER" ready \
            "$ROUTE" "$BOOT_ID" "$LOG" >/dev/null 2>&1 || return
        BROKER_READY=1
        echo "system_broker=launcher-ready uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    fi
    BOOTCLASSPATH="$BROKER_BOOTCLASSPATH" "$SYSTEM_SHELL" "$BROKER_HELPER" poll \
        "$ROUTE" "$BOOT_ID" "$LOG" >/dev/null 2>&1
}

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
[ -n "$BOOT_ID" ] || BOOT_ID="noid"
PHYSICAL_ROUTE=$(getprop "$ROUTE_PROPERTY" 2>/dev/null)
mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"
LOG="$DATA_ROOT/v25-v10-presentation-$BOOT_ID.txt"
setprop "$TITLE_PROPERTY" 0
echo "build=$BUILD boot_id=$BOOT_ID physical_route=$PHYSICAL_ROUTE started_uptime=$(cat /proc/uptime 2>/dev/null)" > "$LOG"
chmod 0644 "$LOG"

ROUTE=""
CYCLE=0
BROKER_READY=0
while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do
    CANDIDATE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
    DISPATCHED=$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)
    RELEASE=""

    if [ "$DISPATCHED" = "$BOOT_ID" ]; then
        if [ "$ROUTE" = "rockbox" ] && read_title_ready; then
            RELEASE="rockbox-complete-final-title-direct-record"
        elif [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; then
            FOCUS=$(dumpsys activity activities 2>/dev/null | \
                grep -E "mResumedActivity|mFocusedActivity")
            case "$ROUTE:$FOCUS" in
                stock:*"com.innioasis.y2/"*) RELEASE="stock-foreground" ;;
                settings:*"org.rockbox/.Y2BootSettingsActivity"*) RELEASE="settings-foreground" ;;
            esac
        elif [ "$ROUTE" = "rockbox" ] && [ "$CYCLE" -ge 45 ] \
                && [ $((CYCLE % 5)) -eq 0 ]; then
            # Late fallback requires a real resumed Rockbox framebuffer.  It
            # can never release merely because an Activity start was accepted.
            FOCUS=$(dumpsys activity activities 2>/dev/null | \
                grep -E "mResumedActivity|mFocusedActivity")
            case "$FOCUS" in
                *"org.rockbox/.RockboxActivity"*) RELEASE="rockbox-proven-foreground-fallback" ;;
            esac
        fi
    fi

    if [ "$RELEASE" = "rockbox-complete-final-title-direct-record" ]; then
        echo "event=title-authenticated cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null) title_record=$TITLE_READY_PATH" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
        # Give SurfaceFlinger one bounded beat to commit the native title
        # framebuffer before the animation is removed.
        pause_one_second
        if [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ] \
                || ! read_title_ready; then
            RELEASE=""
        fi
    fi

    if [ -n "$RELEASE" ]; then
        setprop "$TITLE_PROPERTY" 1
        if { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; } \
                && [ -w /sys/class/timed_output/vibrator/enable ]; then
            echo 65 > /sys/class/timed_output/vibrator/enable
        fi
        echo "event=presentation-release route=$ROUTE reason=$RELEASE cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null) title_record=$TITLE_READY_PATH" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
        if [ "$RELEASE" = "stock-foreground" ]; then
            pm disable "$ROCKBOX_ROUTE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_STORAGE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_MEDIA_RECEIVER" >> "$LOG" 2>&1
            am force-stop "$ROCKBOX_PACKAGE" >> "$LOG" 2>&1
            echo "event=stock-rockbox-isolation-complete uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
            chmod 0644 "$LOG"
            export_log
            exit 0
        fi
        break
    fi

    [ $((CYCLE % 4)) -eq 0 ] && export_log
    CYCLE=$((CYCLE + 1))
    pause_one_second
done

if [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ]; then
    setprop "$TITLE_PROPERTY" 1
    echo "event=physical-route-changed-fail-open cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi

# Preserve the accepted post-title system broker used by Boot Settings and USB.
while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do
    if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then
        run_system_broker
    fi
    pause_one_second
done
exit 0
