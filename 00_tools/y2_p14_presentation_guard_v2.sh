#!/system/bin/sh

BUILD="y2-beta2-p14-boot-presentation-v2-provider-title-gate"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
EFFECTIVE_ROUTE_PROPERTY="y2.firmware.effective_route"
TITLE_PROPERTY="y2.bootanim.titlegate"
TITLE_URI="content://org.rockbox.y2.bootroutes/title_ready"
CONTENT="/system/bin/content"
TOOLBOX="/system/bin/toolbox"
ROCKBOX_PACKAGE="org.rockbox"
ROCKBOX_ROUTE_RECEIVER="org.rockbox/org.rockbox.Y2FirmwareRouteReceiver"
ROCKBOX_STORAGE_RECEIVER="org.rockbox/org.rockbox.Y2StorageReceiver"
ROCKBOX_MEDIA_RECEIVER="org.rockbox/org.rockbox.Helper.MediaButtonReceiver\$MediaReceiver"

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
            cp "$LOG" "$TARGET/y2_p14_v2_presentation_latest.txt" 2>/dev/null
            chmod 0644 "$TARGET/y2_p14_v2_presentation_latest.txt" 2>/dev/null
        fi
    done
}

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
[ -n "$BOOT_ID" ] || BOOT_ID="noid"
PHYSICAL_ROUTE=$(getprop "$ROUTE_PROPERTY" 2>/dev/null)
mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"
LOG="$DATA_ROOT/p14-v2-presentation-$BOOT_ID.txt"
setprop "$TITLE_PROPERTY" 0
echo "build=$BUILD boot_id=$BOOT_ID physical_route=$PHYSICAL_ROUTE started_uptime=$(cat /proc/uptime 2>/dev/null)" > "$LOG"
chmod 0644 "$LOG"

ROUTE=""
CYCLE=0
while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do
    CANDIDATE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
    RELEASE=""

    if [ "$ROUTE" = "rockbox" ] && [ -x "$CONTENT" ]; then
        QUERY=$($CONTENT query --uri "$TITLE_URI" 2>&1)
        case "$QUERY" in
            *"protocol_version=3"*"boot_id=$BOOT_ID"*"route=rockbox"*"title_ready=1"*)
                RELEASE="rockbox-complete-title-frame-provider"
                ;;
        esac
    fi

    REMAINDER=$((CYCLE % 2))
    if [ -z "$RELEASE" ] && [ "$REMAINDER" -eq 0 ] && \
       { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; }; then
        FOCUS=$(dumpsys activity activities 2>/dev/null | \
            grep -E "mResumedActivity|mFocusedActivity")
        case "$ROUTE:$FOCUS" in
            stock:*"com.innioasis.y2/"*) RELEASE="stock-foreground" ;;
            settings:*"org.rockbox/.Y2BootSettingsActivity"*) RELEASE="settings-foreground" ;;
        esac
    fi

    if [ -n "$RELEASE" ]; then
        if [ "$RELEASE" = "stock-foreground" ]; then
            # Preserve the accepted Stock isolation contract only after Stock
            # owns the foreground; doing this earlier breaks its first-run and
            # media-scan path.
            pm disable "$ROCKBOX_ROUTE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_STORAGE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_MEDIA_RECEIVER" >> "$LOG" 2>&1
            am force-stop "$ROCKBOX_PACKAGE" >> "$LOG" 2>&1
            echo "event=stock-rockbox-isolation-complete uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        fi
        setprop "$TITLE_PROPERTY" 1
        if { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; } && \
           [ -w /sys/class/timed_output/vibrator/enable ]; then
            echo 65 > /sys/class/timed_output/vibrator/enable
        fi
        echo "event=presentation-release route=$ROUTE reason=$RELEASE cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
        exit 0
    fi

    # Never expose a blank Android surface merely because a clock expired.
    # This guard owns presentation only; the verified route script owns launch.
    # Persist a lightweight SD breadcrumb every four seconds so a failed boot
    # remains diagnosable without ADB or access to app-private storage.
    REMAINDER=$((CYCLE % 8))
    [ "$REMAINDER" -eq 0 ] && export_log
    CYCLE=$((CYCLE + 1))
    "$TOOLBOX" usleep 500000
done

setprop "$TITLE_PROPERTY" 1
echo "event=physical-route-changed-fail-open cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log
exit 0
