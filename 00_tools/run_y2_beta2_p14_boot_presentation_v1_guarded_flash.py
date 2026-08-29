#!/usr/bin/env python3
"""Execution wrapper for the exact hash-bound P14 V1 candidate."""

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = (ROOT / "00_tools"
                / "run_y2_beta2_p14_boot_presentation_v1_guarded_writer_offline.py")
APPROVAL_TOKEN = "Y2-P14-BOOT-PRESENTATION-V1-EC9C96EB"


def load_binding():
    spec = importlib.util.spec_from_file_location("p14_v1_binding", BINDING_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(BINDING_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


binding = load_binding()


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--approval-token")
    args = parser.parse_args()
    try:
        if args.offline:
            if args.approval_token is not None:
                raise RuntimeError("approval token is invalid in offline mode")
            print(json.dumps(binding.offline_plan(), indent=2, sort_keys=True))
            return 0
        if args.approval_token != APPROVAL_TOKEN:
            raise RuntimeError("approval token required for physical execution")
        binding.offline_plan()
        return int(binding.writer.run_execute())
    except (RuntimeError, binding.writer.GateCGuardError) as exc:
        print(f"P14 V1 guarded execution failure: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
