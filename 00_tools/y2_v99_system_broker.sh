#!/system/bin/sh

BUILD="y2-beta2-time-date-v1-verified-clock-broker"
PROTOCOL_VERSION="3"
CONTENT="/system/bin/content"
CLOCK_SETTER="/system/bin/y2_clock_set"
REQUEST_URI="content://org.rockbox.y2.bootroutes/request"
RESPONSE_URI="content://org.rockbox.y2.bootroutes/response"
CLOCK_REQUEST_URI="content://org.rockbox.y2.bootroutes/clock_request"
CLOCK_RESPONSE_URI="content://org.rockbox.y2.bootroutes/clock_response"
USB_CLEANUP_REQUEST_URI="content://org.rockbox.y2.bootroutes/usb_cleanup_request"
USB_CLEANUP_RESPONSE_URI="content://org.rockbox.y2.bootroutes/usb_cleanup_response"
ROUTE_MAP_FILE="/data/system/y2_boot_routes.conf"
READINESS_PROPERTY="y2.boot_save.ready"

ACTION="$1"
ROUTE="$2"
EXPECTED_BOOT_ID="$3"
LOG="$4"

log_event() {
    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"
    chmod 0644 "$LOG"
}

read_kv() {
    READ_FILE="$1"
    READ_KEY="$2"
    READ_VALUE=""
    while IFS= read -r READ_LINE || [ -n "$READ_LINE" ]; do
        case "$READ_LINE" in
            "$READ_KEY="*) READ_VALUE=${READ_LINE#*=}; break ;;
        esac
    done < "$READ_FILE"
    echo "$READ_VALUE"
}

query_value() {
    QUERY_KEY="$1"
    QUERY_REMAINDER=${QUERY_OUTPUT#*"$QUERY_KEY="}
    if [ "$QUERY_REMAINDER" = "$QUERY_OUTPUT" ]; then
        QUERY_VALUE=""
        return
    fi
    QUERY_VALUE=${QUERY_REMAINDER%%,*}
}

query_mailbox() {
    QUERY_URI="$1"
    QUERY_KIND="$2"
    QUERY_OUTPUT=$("$CONTENT" query --uri "$QUERY_URI" 2>&1)
    QUERY_EXIT=$?
    if [ "$QUERY_EXIT" -ne 0 ]; then
        QUERY_ERROR="$QUERY_KIND-query-exit-$QUERY_EXIT output=$QUERY_OUTPUT"
        return 1
    fi
    case "$QUERY_OUTPUT" in
        ""|*"No result found."*) QUERY_HAS_REQUEST=0; return 0 ;;
        *"Row:"*"protocol_version="*"boot_id="*"request_id="*)
            QUERY_HAS_REQUEST=1
            return 0
            ;;
        *)
            QUERY_ERROR="$QUERY_KIND-unexpected-content-output output=$QUERY_OUTPUT"
            return 1
            ;;
    esac
}

write_response() {
    TARGET_URI="$1"
    RESPONSE_ID="$2"
    RESPONSE_STATUS="$3"
    RESPONSE_OUTPUT=$("$CONTENT" insert --uri "$TARGET_URI" \
        --bind "protocol_version:s:$PROTOCOL_VERSION" \
        --bind "boot_id:s:$EXPECTED_BOOT_ID" \
        --bind "request_id:s:$RESPONSE_ID" \
        --bind "status:s:$RESPONSE_STATUS" 2>&1)
    RESPONSE_EXIT=$?
    [ "$RESPONSE_EXIT" -eq 0 ] || return 1
    case "$RESPONSE_OUTPUT" in
        *"Error while accessing provider:"*|*"Exception"*) return 1 ;;
    esac
    return 0
}

process_clock_request() {
    if ! query_mailbox "$CLOCK_REQUEST_URI" clock; then
        log_event "clock_broker=query-failed reason=$QUERY_ERROR"
        return 1
    fi
    [ "$QUERY_HAS_REQUEST" -eq 1 ] || return 0

    query_value protocol_version; CLOCK_PROTOCOL="$QUERY_VALUE"
    query_value boot_id; CLOCK_BOOT_ID="$QUERY_VALUE"
    query_value request_id; CLOCK_REQUEST_ID="$QUERY_VALUE"
    query_value clock_value; CLOCK_VALUE="$QUERY_VALUE"
    CLOCK_VALID=1
    [ "$CLOCK_PROTOCOL" = "$PROTOCOL_VERSION" ] || CLOCK_VALID=0
    [ "$CLOCK_BOOT_ID" = "$EXPECTED_BOOT_ID" ] || CLOCK_VALID=0
    case "$CLOCK_REQUEST_ID" in ""|*[!0-9]*) CLOCK_VALID=0 ;; esac
    case "$CLOCK_VALUE" in
        [0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9].[0-9][0-9][0-9][0-9][0-9][0-9]) ;;
        *) CLOCK_VALID=0 ;;
    esac
    if [ "$CLOCK_VALID" -ne 1 ]; then
        write_response "$CLOCK_RESPONSE_URI" "$CLOCK_REQUEST_ID" error-invalid-request
        log_event "clock_broker=rejected request_id=$CLOCK_REQUEST_ID value=$CLOCK_VALUE"
        return 1
    fi

    log_event "clock_broker=received request_id=$CLOCK_REQUEST_ID value=$CLOCK_VALUE writer=$CLOCK_SETTER"
    if [ ! -x "$CLOCK_SETTER" ]; then
        write_response "$CLOCK_RESPONSE_URI" "$CLOCK_REQUEST_ID" error-set-failed
        log_event "clock_broker=failed request_id=$CLOCK_REQUEST_ID value=$CLOCK_VALUE reason=verified-writer-missing"
        return 1
    fi

    CLOCK_OUTPUT=$("$CLOCK_SETTER" "$CLOCK_VALUE" 2>&1)
    CLOCK_EXIT=$?
    if [ "$CLOCK_EXIT" -eq 0 ]; then
        sync
        if write_response "$CLOCK_RESPONSE_URI" "$CLOCK_REQUEST_ID" ok; then
            log_event "clock_broker=acknowledged request_id=$CLOCK_REQUEST_ID value=$CLOCK_VALUE actual=$(date +%Y%m%d.%H%M%S 2>/dev/null) writer_output=$CLOCK_OUTPUT"
            return 0
        fi
    fi
    write_response "$CLOCK_RESPONSE_URI" "$CLOCK_REQUEST_ID" error-set-failed
    log_event "clock_broker=failed request_id=$CLOCK_REQUEST_ID value=$CLOCK_VALUE exit=$CLOCK_EXIT writer_output=$CLOCK_OUTPUT"
    return 1
}

process_route_request() {
    if ! query_mailbox "$REQUEST_URI" route; then
        log_event "save_broker=query-failed reason=$QUERY_ERROR"
        return 1
    fi
    [ "$QUERY_HAS_REQUEST" -eq 1 ] || return 0

    query_value protocol_version; REQUEST_PROTOCOL="$QUERY_VALUE"
    query_value boot_id; REQUEST_BOOT_ID="$QUERY_VALUE"
    query_value request_id; REQUEST_ID="$QUERY_VALUE"
    query_value normal_boot; REQUEST_NORMAL="$QUERY_VALUE"
    query_value reboot; REQUEST_REBOOT="$QUERY_VALUE"
    REQUEST_VALID=1
    [ "$REQUEST_PROTOCOL" = "$PROTOCOL_VERSION" ] || REQUEST_VALID=0
    [ "$REQUEST_BOOT_ID" = "$EXPECTED_BOOT_ID" ] || REQUEST_VALID=0
    [ "$REQUEST_REBOOT" = "1" ] || REQUEST_VALID=0
    case "$REQUEST_ID" in ""|*[!0-9]*) REQUEST_VALID=0 ;; esac
    case "$REQUEST_NORMAL" in
        rockbox) REQUEST_UP="stock" ;;
        stock) REQUEST_UP="rockbox" ;;
        *) REQUEST_VALID=0; REQUEST_UP="" ;;
    esac
    if [ "$REQUEST_VALID" -ne 1 ]; then
        write_response "$RESPONSE_URI" "$REQUEST_ID" error-invalid-request
        log_event "save_broker=rejected request_id=$REQUEST_ID reason=invalid-request"
        return 1
    fi

    ROUTE_MAP_TMP="$ROUTE_MAP_FILE.tmp.$$"
    umask 077
    if {
           echo "version=1"
           echo "no_button=$REQUEST_NORMAL"
           echo "volume_up=$REQUEST_UP"
           echo "volume_down=settings"
       } > "$ROUTE_MAP_TMP" && chmod 0600 "$ROUTE_MAP_TMP" &&
       mv "$ROUTE_MAP_TMP" "$ROUTE_MAP_FILE"; then
        VERIFY_VERSION=$(read_kv "$ROUTE_MAP_FILE" version)
        VERIFY_NO=$(read_kv "$ROUTE_MAP_FILE" no_button)
        VERIFY_UP=$(read_kv "$ROUTE_MAP_FILE" volume_up)
        VERIFY_DOWN=$(read_kv "$ROUTE_MAP_FILE" volume_down)
        if [ "$VERIFY_VERSION" = "1" ] &&
           [ "$VERIFY_NO" = "$REQUEST_NORMAL" ] &&
           [ "$VERIFY_UP" = "$REQUEST_UP" ] &&
           [ "$VERIFY_DOWN" = "settings" ]; then
            sync
            if write_response "$RESPONSE_URI" "$REQUEST_ID" ok; then
                log_event "save_broker=acknowledged request_id=$REQUEST_ID no_button=$VERIFY_NO volume_up=$VERIFY_UP"
                sync
                sleep 2
                reboot
                return 0
            fi
        fi
    fi
    rm -f "$ROUTE_MAP_TMP"
    write_response "$RESPONSE_URI" "$REQUEST_ID" error-write-failed
    log_event "save_broker=failed request_id=$REQUEST_ID"
    return 1
}

process_usb_cleanup_request() {
    if ! query_mailbox "$USB_CLEANUP_REQUEST_URI" usb-cleanup; then
        log_event "usb_cleanup_broker=query-failed reason=$QUERY_ERROR"
        return 1
    fi
    [ "$QUERY_HAS_REQUEST" -eq 1 ] || return 0

    query_value protocol_version; USB_PROTOCOL="$QUERY_VALUE"
    query_value boot_id; USB_BOOT_ID="$QUERY_VALUE"
    query_value request_id; USB_REQUEST_ID="$QUERY_VALUE"
    USB_VALID=1
    [ "$USB_PROTOCOL" = "$PROTOCOL_VERSION" ] || USB_VALID=0
    [ "$USB_BOOT_ID" = "$EXPECTED_BOOT_ID" ] || USB_VALID=0
    case "$USB_REQUEST_ID" in ""|*[!0-9]*) USB_VALID=0 ;; esac
    if [ "$USB_VALID" -ne 1 ]; then
        write_response "$USB_CLEANUP_RESPONSE_URI" \
            "$USB_REQUEST_ID" error-invalid-request
        log_event "usb_cleanup_broker=rejected request_id=$USB_REQUEST_ID"
        return 1
    fi

    log_event "usb_cleanup_broker=received request_id=$USB_REQUEST_ID action=stop-hidden-stock"
    CLEANUP_OUTPUT=$(am force-stop com.innioasis.y2 2>&1)
    CLEANUP_EXIT=$?
    if [ "$CLEANUP_EXIT" -eq 0 ] && write_response \
            "$USB_CLEANUP_RESPONSE_URI" "$USB_REQUEST_ID" ok; then
        log_event "usb_cleanup_broker=acknowledged request_id=$USB_REQUEST_ID output=$CLEANUP_OUTPUT"
        return 0
    fi
    write_response "$USB_CLEANUP_RESPONSE_URI" \
        "$USB_REQUEST_ID" error-force-stop-failed
    log_event "usb_cleanup_broker=failed request_id=$USB_REQUEST_ID exit=$CLEANUP_EXIT output=$CLEANUP_OUTPUT"
    return 1
}

CURRENT_BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
if [ -z "$EXPECTED_BOOT_ID" ] || [ "$EXPECTED_BOOT_ID" = "noid" ] ||
   [ "$CURRENT_BOOT_ID" != "$EXPECTED_BOOT_ID" ]; then
    log_event "system_broker=rejected reason=boot-id-mismatch expected=$EXPECTED_BOOT_ID current=$CURRENT_BOOT_ID"
    exit 3
fi

case "$ACTION" in
    ready)
        query_mailbox "$REQUEST_URI" route || exit 4
        query_mailbox "$CLOCK_REQUEST_URI" clock || exit 4
        query_mailbox "$USB_CLEANUP_REQUEST_URI" usb-cleanup || exit 4
        setprop "$READINESS_PROPERTY" "$EXPECTED_BOOT_ID"
        [ "$(getprop "$READINESS_PROPERTY" 2>/dev/null)" = "$EXPECTED_BOOT_ID" ] || exit 5
        log_event "system_broker=ready protocol=$PROTOCOL_VERSION boot_id=$EXPECTED_BOOT_ID route=$ROUTE"
        exit 0
        ;;
    poll)
        process_usb_cleanup_request
        process_clock_request
        process_route_request
        exit 0
        ;;
    *)
        log_event "system_broker=rejected reason=invalid-helper-action action=$ACTION"
        exit 2
        ;;
esac
