#!/usr/bin/env python3
"""Build Stock Bluetooth V6 with an explicit Volume-Up Stock UI handoff."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v5.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-stock-v6-builder.py"
)

text = SOURCE.read_text(encoding="utf-8")
for old, new in (
    ("y2-beta2-bluetooth-stock-v5-sw-reboot-stock-route",
     "y2-beta2-bluetooth-stock-v6-explicit-stock-handoff"),
    ("Stock Bluetooth V5", "Stock Bluetooth V6"),
    ("STOCK BLUETOOTH V5", "STOCK BLUETOOTH V6"),
    ("bluetooth-stock-v5", "bluetooth-stock-v6"),
    ("bluetooth_stock_v5", "bluetooth_stock_v6"),
    ("BLUETOOTH-STOCK-V5", "BLUETOOTH-STOCK-V6"),
    ("iteration\": \"v5", "iteration\": \"v6"),
    ("ZIP_TIMESTAMP = (2026, 8, 21, 14, 0, 0)",
     "ZIP_TIMESTAMP = (2026, 8, 21, 18, 0, 0)"),
    ("CPIO_MTIME = 1787313600", "CPIO_MTIME = 1787328000"),
):
    text = text.replace(old, new)

builder_function_anchor = '    return text.encode("ascii")\n\n\ndef patch_lk'
builder_function_replacement = r"""    handoff_anchor = (
        'echo "inline_takeover_log=$INLINE_LOG" >> "$OUT/08-route-dispatch.txt"\n\n'
        'TARGET_FOREGROUND=0\n'
    )
    handoff = r'''echo "inline_takeover_log=$INLINE_LOG" >> "$OUT/08-route-dispatch.txt"

# On the SW_REBOOT Volume-Up path Android starts the exclusive Rockbox HOME
# router. Its authenticated Stock route deliberately records the route and
# blocks Rockbox without launching an activity. The ordinary no-button Stock
# path already has the vendor HOME in front, but this reconstructed path does
# not, so hand off explicitly after the router has accepted the route.
if [ "$ROUTE" = "stock" ] &&
   [ "$PHYSICAL_ROUTE_SOURCE" = "lk-sw-reboot-marker-volume-up" ]; then
    STOCK_HANDOFF_ATTEMPT=0
    STOCK_HANDOFF_OK=0
    while [ "$STOCK_HANDOFF_ATTEMPT" -lt 10 ]; do
        STOCK_HANDOFF_RESULT="$OUT/.stock-handoff-$STOCK_HANDOFF_ATTEMPT.txt"
        am start -W -f 0x04000000 -n "$TARGET_COMPONENT" > "$STOCK_HANDOFF_RESULT" 2>&1
        STOCK_HANDOFF_WRAPPER_RESULT=$?
        STOCK_HANDOFF_ERROR=0
        if grep -E "Error:|Exception|Permission Denial|does not exist" \
                "$STOCK_HANDOFF_RESULT" >/dev/null 2>&1; then
            STOCK_HANDOFF_ERROR=1
        fi
        STOCK_HANDOFF_FOCUS=$(foreground_snapshot)
        {
            echo "stock_handoff_attempt=$STOCK_HANDOFF_ATTEMPT wrapper_result=$STOCK_HANDOFF_WRAPPER_RESULT error=$STOCK_HANDOFF_ERROR date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
            cat "$STOCK_HANDOFF_RESULT"
            echo "--- foreground after explicit Stock start ---"
            echo "$STOCK_HANDOFF_FOCUS"
        } >> "$OUT/08-route-dispatch.txt"
        rm -f "$STOCK_HANDOFF_RESULT"
        if [ "$STOCK_HANDOFF_WRAPPER_RESULT" -eq 0 ] &&
           [ "$STOCK_HANDOFF_ERROR" -eq 0 ] &&
           snapshot_has_target "$STOCK_HANDOFF_FOCUS"; then
            STOCK_HANDOFF_OK=1
            echo "stock_handoff=success attempt=$STOCK_HANDOFF_ATTEMPT component=$TARGET_COMPONENT" >> "$OUT/08-route-dispatch.txt"
            break
        fi
        STOCK_HANDOFF_ATTEMPT=$((STOCK_HANDOFF_ATTEMPT + 1))
        sleep 1
    done
    if [ "$STOCK_HANDOFF_OK" -ne 1 ]; then
        echo "stock_handoff=failed attempts=$STOCK_HANDOFF_ATTEMPT action=retain-diagnostics" >> "$OUT/08-route-dispatch.txt"
        finish_capture fail-safe explicit-stock-handoff-failed
    fi
fi

TARGET_FOREGROUND=0
'''
    text = replace_once(
        text, handoff_anchor, handoff, "explicit Volume-Up Stock UI handoff",
    )
    return text.encode("ascii")


def patch_lk"""
if text.count(builder_function_anchor) != 1:
    raise SystemExit("Stock Bluetooth V6 patch-function anchor drifted")
text = text.replace(
    builder_function_anchor, builder_function_replacement, 1,
)

change_anchor = (
    '            "recognize kernel UNKNOWN BOOT text as the SW_REBOOT Volume-Up marker",\n'
)
change_replacement = change_anchor + (
    '            "explicitly start signed Stock MainActivity after the router accepts "\n'
    '            "the reconstructed Volume-Up Stock route",\n'
)
if text.count(change_anchor) != 1:
    raise SystemExit("Stock Bluetooth V6 manifest change anchor drifted")
text = text.replace(change_anchor, change_replacement, 1)

status_anchor = '"focused physical-test candidate; not a Beta release"'
if text.count(status_anchor) != 1:
    raise SystemExit("Stock Bluetooth V6 status anchor drifted")

required = (
    "beta2-07-bluetooth-stock-v6-test.zip",
    "y2-beta2-bluetooth-stock-v6-explicit-stock-handoff",
    'am start -W -f 0x04000000 -n "$TARGET_COMPONENT"',
    'stock_handoff=success',
    'explicit-stock-handoff-failed',
    'PHYSICAL_ROUTE_SOURCE" = "lk-sw-reboot-marker-volume-up',
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Stock Bluetooth V6 builder anchors drifted: {missing}")

GENERATED.write_text(text, encoding="utf-8")
namespace = runpy.run_path(str(GENERATED), run_name="y2_bluetooth_stock_v6_generated")
for name, value in namespace.items():
    if not name.startswith("__"):
        globals()[name] = value

if __name__ == "__main__":
    namespace["main"]()
