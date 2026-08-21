#!/usr/bin/env python3
"""Focused offline validation for Stock-UI Bluetooth V6."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_bluetooth_stock_v5.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-bluetooth-stock-v6-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
for old, new in (
    ("y2-beta2-bluetooth-stock-v5-sw-reboot-stock-route",
     "y2-beta2-bluetooth-stock-v6-explicit-stock-handoff"),
    ("Stock-UI Bluetooth V5", "Stock-UI Bluetooth V6"),
    ("Stock Bluetooth V5", "Stock Bluetooth V6"),
    ("bluetooth-stock-v5", "bluetooth-stock-v6"),
    ("bluetooth_stock_v5", "bluetooth_stock_v6"),
    ('manifest.get("iteration") == "v5"',
     'manifest.get("iteration") == "v6"'),
):
    text = text.replace(old, new)

required_anchor = "        'stock_runtime=official-components-only',\n    )"
required_replacement = r'''        'stock_runtime=official-components-only',
        'if [ "$ROUTE" = "stock" ] &&',
        '[ "$PHYSICAL_ROUTE_SOURCE" = "lk-sw-reboot-marker-volume-up" ]; then',
        'am start -W -f 0x04000000 -n "$TARGET_COMPONENT"',
        'snapshot_has_target "$STOCK_HANDOFF_FOCUS"',
        'stock_handoff=success',
        'finish_capture fail-safe explicit-stock-handoff-failed',
    )'''
if text.count(required_anchor) != 1:
    raise SystemExit("Stock Bluetooth V6 required-route anchor drifted")
text = text.replace(required_anchor, required_replacement, 1)

check_anchor = (
    '        all(token in route_text for token in required_route)\n'
    '        and all(token not in route_text for token in forbidden_route),\n'
)
check_replacement = (
    '        all(token in route_text for token in required_route)\n'
    '        and all(token not in route_text for token in forbidden_route)\n'
    '        and route_text.count(\'am start -W -f 0x04000000 -n "$TARGET_COMPONENT"\') == 1,\n'
)
if text.count(check_anchor) != 1:
    raise SystemExit("Stock Bluetooth V6 route-check anchor drifted")
text = text.replace(check_anchor, check_replacement, 1)

required = (
    "build_y2_beta2_bluetooth_stock_v6.py",
    "beta2-07-bluetooth-stock-v6-test.zip",
    "beta2-07-bluetooth-stock-v6-focused-validation.json",
    "y2-beta2-bluetooth-stock-v6-explicit-stock-handoff",
    'am start -W -f 0x04000000 -n "$TARGET_COMPONENT"',
    'finish_capture fail-safe explicit-stock-handoff-failed',
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Stock Bluetooth V6 validator anchors drifted: {missing}")

GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
