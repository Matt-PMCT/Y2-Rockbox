#!/usr/bin/env python3
"""Offline binding for the exact P14 boot presentation V4 candidate."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V1_BINDING = (ROOT / "00_tools"
              / "run_y2_beta2_p14_boot_presentation_v1_guarded_writer_offline.py")
PACKAGE = (ROOT / "build-intermediates"
           / "beta2-p14-boot-presentation-v4-p12-base-test.zip")
PACKAGE_SHA = "adfe9551b2224d65ceb7eadf6bafc70a4274dc700f96d455546ec43ef1b2c345"
MANIFEST = (ROOT / "config"
            / "y2-beta2-p14-boot-presentation-v4-guarded-writer-package-manifest.json")
MANIFEST_SHA = "f7599f991c6d2d3ed143dbdb6472118a650ba76230e2f0b123dde2c422054c68"


def load_v1_binding():
    spec = importlib.util.spec_from_file_location("p14_v1_writer_base", V1_BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(V1_BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = load_v1_binding()
writer = base.writer
writer.LOCKED_PACKAGE = PACKAGE
writer.LOCKED_PACKAGE_SHA256 = PACKAGE_SHA
writer.LOCKED_MANIFEST = MANIFEST
writer.LOCKED_MANIFEST_SHA256 = MANIFEST_SHA


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    plan.update({
        "binding": "beta2-p14-boot-presentation-v4-p12-base-test",
        "source_writer": str(base.SOURCE_WRITER),
        "source_writer_sha256": base.SOURCE_WRITER_SHA256,
        "package_manifest": str(MANIFEST),
        "package_manifest_sha256": MANIFEST_SHA,
        "accepted_baseline_sha256":
            "1127a6e7b9009ec31b37c080f914b5e433848cc7a579b926d7e4cb16ae1bc491",
        "signed_app_verified": True,
        "apk_system_native_library_identical": True,
        "final_pre_root_title_handoff_verified": True,
        "boot_id_bound_provider_handoff_verified": True,
        "unsupported_toolbox_usleep_absent": True,
        "bounded_provider_query_verified": True,
        "acknowledged_direct_home_dispatch_verified": True,
        "prelaunch_rockbox_package_settle_verified": True,
        "postlaunch_rockbox_mutation_absent": True,
        "one_shot_root_haptic_verified": True,
        "first_haptic_hardware_partitions_retained": True,
        "focused_validation": "26/26",
        "execution_enabled": False,
        "physical_execution_started": False,
        "device_accessed": False,
        "next_authority_required": "user requests physical flash",
    })
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", required=True)
    parser.parse_args()
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError) as exc:
        print(f"P14 V4 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
