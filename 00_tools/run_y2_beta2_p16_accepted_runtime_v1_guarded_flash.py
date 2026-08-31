#!/usr/bin/env python3
"""Execution wrapper for the exact accepted P15 reinstall in P16."""

from __future__ import annotations

import argparse
import json
import zipfile

import run_y2_beta2_p16_accepted_runtime_v1_guarded_writer_offline as binding


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    try:
        plan = binding.offline_plan()
        if args.offline:
            plan.update({"execution_wrapper_mode": "offline-preflight-only",
                         "physical_execution_started": False})
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        return binding.run_execute()
    except (RuntimeError, binding.writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"P16 accepted-runtime guarded execution failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
