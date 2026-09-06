#!/usr/bin/env python3
"""Run the established FM mailbox/broker host simulation on V2.5."""

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCE = (
    ROOT.parent / "P07-fm-radio-clean/00_tools/"
    "test_y2_beta2_p13_fm_v5_broker.py"
)
BROKER = (
    ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v1/system/"
    "payloads/y2_boot_route_broker-v25.sh"
)

spec = importlib.util.spec_from_file_location("fm_broker_test", REFERENCE)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)
module.BROKER = BROKER

if __name__ == "__main__":
    module.main()
