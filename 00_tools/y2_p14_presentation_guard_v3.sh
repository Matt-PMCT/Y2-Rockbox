#!/system/bin/sh

BUILD="y2-beta2-p14-boot-presentation-v3-late-title-gate"
DATA_ROOT="/data/local/tmp/Y2_V81_DEBUG"
ROUTE_PROPERTY="y2.firmware.route"
EFFECTIVE_ROUTE_PROPERTY="y2.firmware.effective_route"
DISPATCH_PROPERTY="y2.p14.route_dispatched"
TITLE_PROPERTY="y2.bootanim.titlegate"
TITLE_URI="content://org.rockbox.y2.bootroutes/title_ready"
CONTENT="/system/bin/content"
TOOLBOX="/system/bin/toolbox"
ROCKBOX_PACKAGE="org.rockbox"
ROCKBOX_ROUTE_RECEIVER="org.rockbox/org.rockbox.Y2FirmwareRouteReceiver"
ROCKBOX_STORAGE_RECEIVER="org.rockbox/org.rockbox.Y2StorageReceiver"
ROCKBOX_MEDIA_RECEIVER='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'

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
            cp "$LOG" "$TARGET/y2_p14_v3_presentation_latest.txt" 2>/dev/null
            chmod 0644 "$TARGET/y2_p14_v3_presentation_latest.txt" 2>/dev/null
        fi
    done
}

pause_one_second() {
    "$TOOLBOX" sleep 1
}

BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
[ -n "$BOOT_ID" ] || BOOT_ID="noid"
PHYSICAL_ROUTE=$(getprop "$ROUTE_PROPERTY" 2>/dev/null)
mkdir -p "$DATA_ROOT"
chmod 0755 "$DATA_ROOT"
LOG="$DATA_ROOT/p14-v3-presentation-$BOOT_ID.txt"
setprop "$TITLE_PROPERTY" 0
echo "build=$BUILD boot_id=$BOOT_ID physical_route=$PHYSICAL_ROUTE started_uptime=$(cat /proc/uptime 2>/dev/null)" > "$LOG"
chmod 0644 "$LOG"

ROUTE=""
CYCLE=0
while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do
    CANDIDATE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
    DISPATCHED=$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)
    RELEASE=""

    if [ -n "$ROUTE" ] && [ "$DISPATCHED" = "$BOOT_ID" ]; then
        if [ "$ROUTE" = "rockbox" ] && [ -x "$CONTENT" ]; then
            QUERY_FILE="$DATA_ROOT/.p14-v3-title-query-$BOOT_ID-$$.txt"
            "$CONTENT" query --uri "$TITLE_URI" > "$QUERY_FILE" 2>&1 &
            QUERY_PID=$!
            # One supported KitKat sleep is both the polling cadence and a
            # hard bound on a wedged provider command.
            pause_one_second
            if kill -0 "$QUERY_PID" 2>/dev/null; then
                kill "$QUERY_PID" 2>/dev/null
                wait "$QUERY_PID" 2>/dev/null
                echo "event=title-query-timeout cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
                QUERY=""
            else
                wait "$QUERY_PID" 2>/dev/null
                QUERY=$(cat "$QUERY_FILE" 2>/dev/null)
            fi
            rm -f "$QUERY_FILE"
            case "$QUERY" in
                *"protocol_version=3"*"boot_id=$BOOT_ID"*"route=rockbox"*"title_ready=1"*)
                    RELEASE="rockbox-complete-final-title"
                    ;;
                *"protocol_version=3"*"boot_id=$BOOT_ID"*"route=rockbox"*"root_ready=1"*)
                    # The root framebuffer itself is a safe functional
                    # fallback if only the title signal transport is lost.
                    RELEASE="rockbox-root-ready-fail-open"
                    ;;
            esac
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

    # If Binder title/root signalling is lost but Rockbox itself is visibly
    # resumed, release after the gate's 30-second failure threshold rather
    # than hiding a functional player forever.  This path is diagnostic and
    # cannot count as a P14 visual pass.
    if [ -z "$RELEASE" ] && [ "$ROUTE" = "rockbox" ] && \
       [ "$DISPATCHED" = "$BOOT_ID" ] && [ "$CYCLE" -ge 30 ]; then
        REMAINDER=$((CYCLE % 5))
        if [ "$REMAINDER" -eq 0 ]; then
            FOCUS=$(dumpsys activity activities 2>/dev/null | \
                grep -E "mResumedActivity|mFocusedActivity")
            case "$FOCUS" in
                *"org.rockbox/.RockboxActivity"*)
                    RELEASE="rockbox-foreground-transport-fail-open"
                    ;;
            esac
        fi
    fi

    if [ -n "$RELEASE" ]; then
        # Release the native surface first.  Post-foreground isolation must not
        # delay the visible handoff or destination haptic.
        setprop "$TITLE_PROPERTY" 1
        if { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; } && \
           [ -w /sys/class/timed_output/vibrator/enable ]; then
            echo 65 > /sys/class/timed_output/vibrator/enable
        fi
        echo "event=presentation-release route=$ROUTE reason=$RELEASE cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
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
        fi
        exit 0
    fi

    REMAINDER=$((CYCLE % 4))
    [ "$REMAINDER" -eq 0 ] && export_log
    CYCLE=$((CYCLE + 1))
done

setprop "$TITLE_PROPERTY" 1
echo "event=physical-route-changed-fail-open cycle=$CYCLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log
exit 0
