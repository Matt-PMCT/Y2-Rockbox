#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for boot-feedback v2."""

from __future__ import annotations

import hashlib
import json
import os
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT.parent / "y2-rbox-toolchains"
PACKAGE = ROOT / "build-intermediates/beta2-01-boot-feedback-v2-focused-test.zip"
MANIFEST = ROOT / "config/y2-beta2-boot-v2-guarded-writer-package-manifest.json"
BINDING = ROOT / "00_tools/run_y2_beta2_boot_v2_guarded_writer_offline.py"
WRAPPER = TOOLS / "run_y2_beta2_boot_v2_guarded_flash.py"
LAUNCHER = TOOLS / "Launch Y2 Beta2 Boot V2 Guarded Flash.command"
SOURCE_WRITER_SHA256 = (
    "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
)
SCATTER_SHA256 = (
    "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def manifest_bytes(package_sha: str) -> bytes:
    with zipfile.ZipFile(PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Focused-test package failed CRC")
        members = [
            {"name": item.filename, "size": item.file_size,
             "sha256": sha256_bytes(archive.read(item))}
            for item in archive.infolist()
        ]
    return (json.dumps({
        "output": {"sha256": package_sha, "member_count": len(members)},
        "members": members,
    }, indent=2) + "\n").encode("utf-8")


def binding_source(package_sha: str, manifest_sha: str) -> bytes:
    text = f'''#!/usr/bin/env python3
"""Offline binding for the Beta 2 boot-feedback v2 guarded writer."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLCHAINS = ROOT.parent / "y2-rbox-toolchains"
SOURCE_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
SOURCE_WRITER_SHA256 = "{SOURCE_WRITER_SHA256}"
LOCKED_PACKAGE = ROOT / "build-intermediates/beta2-01-boot-feedback-v2-focused-test.zip"
LOCKED_PACKAGE_SHA256 = "{package_sha}"
LOCKED_MANIFEST = ROOT / "config/y2-beta2-boot-v2-guarded-writer-package-manifest.json"
LOCKED_MANIFEST_SHA256 = "{manifest_sha}"
LOCKED_SCATTER_SHA256 = "{SCATTER_SHA256}"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_locked_writer():
    if not SOURCE_WRITER.is_file() or sha256_file(SOURCE_WRITER) != SOURCE_WRITER_SHA256:
        raise RuntimeError("Proven V88 single-process writer is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_gate_c_beta2_boot_v2", SOURCE_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(SOURCE_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_locked_writer()
writer.LOCKED_PACKAGE = LOCKED_PACKAGE
writer.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
writer.LOCKED_MANIFEST = LOCKED_MANIFEST
writer.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = LOCKED_SCATTER_SHA256


def offline_plan() -> dict[str, object]:
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    plan.update({{
        "binding": "beta2-01-boot-feedback-v2-focused-test",
        "source_writer": str(SOURCE_WRITER),
        "source_writer_sha256": SOURCE_WRITER_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "signed_app_verified": True,
        "execution_enabled": False,
        "device_accessed": False,
        "next_authority_required": "separate explicit physical approval",
    }})
    return plan


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", required=True)
    parser.parse_args()
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError) as exc:
        print(f"Boot v2 guarded-writer offline failure: {{exc}}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
'''
    return text.encode("utf-8")


def wrapper_source(package_sha: str, manifest_sha: str, binding_sha: str) -> bytes:
    token = f"Y2-BETA2-BOOT-V2-{package_sha[:8].upper()}"
    text = f'''#!/usr/bin/env python3
"""Execution wrapper for the exact Beta 2 boot-feedback v2 focused test."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path

TOOLCHAINS = Path(__file__).resolve().parent
PROJECT_ROOT = TOOLCHAINS.parent / "y2-rbox"
OFFLINE_BINDING = PROJECT_ROOT / "00_tools/run_y2_beta2_boot_v2_guarded_writer_offline.py"
OFFLINE_BINDING_SHA256 = "{binding_sha}"
LOCKED_PACKAGE_SHA256 = "{package_sha}"
LOCKED_MANIFEST_SHA256 = "{manifest_sha}"
APPROVAL_TOKEN = "{token}"


class BootV2ExecutionGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_binding():
    if not OFFLINE_BINDING.is_file() or sha256_file(OFFLINE_BINDING) != OFFLINE_BINDING_SHA256:
        raise BootV2ExecutionGuardError("Validated boot-v2 offline binding is missing or drifted")
    spec = importlib.util.spec_from_file_location("boot_v2_binding", OFFLINE_BINDING)
    if spec is None or spec.loader is None:
        raise BootV2ExecutionGuardError(OFFLINE_BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


binding = load_binding()


def validated_plan() -> dict[str, object]:
    if binding.LOCKED_PACKAGE_SHA256 != LOCKED_PACKAGE_SHA256:
        raise BootV2ExecutionGuardError("Boot-v2 package binding drifted")
    if binding.LOCKED_MANIFEST_SHA256 != LOCKED_MANIFEST_SHA256:
        raise BootV2ExecutionGuardError("Boot-v2 manifest binding drifted")
    plan = binding.offline_plan()
    required = {{"package_sha256": LOCKED_PACKAGE_SHA256, "write_count": 12,
                "auxiliary_resets": 0, "whole_user_erase": False,
                "format_user_before_flash": False, "format_skippable_partitions": False,
                "protected_range_overlaps": 0, "preloader_target": "EMMC_BOOT_1-last",
                "execution_model": "single-process-direct-mtk-core",
                "extracted_payload_rehash_before_connect": True,
                "signed_app_verified": True, "execution_enabled": False,
                "device_accessed": False}}
    drifted = {{key: {{"expected": expected, "actual": plan.get(key)}}
               for key, expected in required.items() if plan.get(key) != expected}}
    if drifted:
        raise BootV2ExecutionGuardError(f"Boot-v2 guarded plan drifted: {{drifted}}")
    if tuple(plan.get("write_order", [])) != binding.writer.EXPECTED_FINAL_ORDER:
        raise BootV2ExecutionGuardError("Boot-v2 final write order drifted")
    return plan


def execute(approval_token: str) -> int:
    if approval_token != APPROVAL_TOKEN:
        raise BootV2ExecutionGuardError("Exact boot-v2 physical approval token required")
    validated_plan()
    return binding.writer.run_execute()


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--offline", action="store_true")
    mode.add_argument("--execute", action="store_true")
    parser.add_argument("--approval-token", default="")
    args = parser.parse_args()
    try:
        if args.offline:
            if args.approval_token:
                raise BootV2ExecutionGuardError("Approval token is invalid in offline mode")
            plan = validated_plan()
            plan.update({{"execution_wrapper": str(Path(__file__).resolve()),
                         "execution_wrapper_mode": "offline-preflight-only",
                         "physical_execution_started": False}})
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        return execute(args.approval_token)
    except (BootV2ExecutionGuardError, binding.writer.GateCGuardError,
            zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"Boot v2 guarded execution failure: {{exc}}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
'''
    return text.encode("utf-8")


def launcher_source(package_sha: str, wrapper_sha: str) -> bytes:
    token = f"Y2-BETA2-BOOT-V2-{package_sha[:8].upper()}"
    text = f'''#!/bin/zsh
set -euo pipefail

TOOL_DIR="${{0:A:h}}"
PROJECT_ROOT="${{TOOL_DIR:h}}/y2-rbox"
PYTHON="$TOOL_DIR/innioasis-readback-venv/bin/python"
SCRIPT="$TOOL_DIR/run_y2_beta2_boot_v2_guarded_flash.py"
PACKAGE="$PROJECT_ROOT/build-intermediates/beta2-01-boot-feedback-v2-focused-test.zip"
EXPECTED_SCRIPT_SHA256="{wrapper_sha}"
EXPECTED_PACKAGE_SHA256="{package_sha}"
APPROVAL_TOKEN="{token}"

export PYTHONDONTWRITEBYTECODE=1

[[ -x "$PYTHON" ]] || {{ print -u2 "Missing dedicated Python environment: $PYTHON"; exit 1; }}
[[ -f "$SCRIPT" ]] || {{ print -u2 "Missing guarded boot-v2 writer: $SCRIPT"; exit 1; }}
[[ -f "$PACKAGE" ]] || {{ print -u2 "Missing locked boot-v2 package: $PACKAGE"; exit 1; }}

SCRIPT_SHA256="$(shasum -a 256 "$SCRIPT" | awk '{{print $1}}')"
PACKAGE_SHA256="$(shasum -a 256 "$PACKAGE" | awk '{{print $1}}')"
[[ "$SCRIPT_SHA256" == "$EXPECTED_SCRIPT_SHA256" ]] || {{
  print -u2 "Guarded boot-v2 writer hash mismatch: $SCRIPT_SHA256"; exit 1; }}
[[ "$PACKAGE_SHA256" == "$EXPECTED_PACKAGE_SHA256" ]] || {{
  print -u2 "Locked boot-v2 package hash mismatch: $PACKAGE_SHA256"; exit 1; }}
if pgrep -f 'InnioasisUpdater|SP.?Flash|flash_tool|run_y2_.*guarded_flash' >/dev/null; then
  print -u2 "Another updater or writer process is already running."
  exit 1
fi
if /usr/sbin/ioreg -p IOUSB -l -w 0 | grep -Eiq 'mediatek|mt65|0x0e8d'; then
  print -u2 "A MediaTek USB device is already attached. Disconnect it first."
  exit 1
fi

"$PYTHON" -B "$SCRIPT" --offline

print
print "BETA 2 BOOT-FEEDBACK V2 OFFLINE PREFLIGHT PASSED."
print "This is an internal focused test, not a Beta 2 release."
print "This operation overwrites all 12 downloadable Y2 firmware partitions."
print "It performs no whole-USER erase and suppresses protected auxiliary resets."
print "Package SHA-256: $EXPECTED_PACKAGE_SHA256"
read "answer?Arm the guarded boot-v2 writer? [Y/N] "
case "${{answer:l}}" in
  y|yes) ;;
  *) print "Stopped without device access."; exit 0 ;;
esac

read "phrase?Type FLASH BOOT V2 to confirm the 12-partition write: "
if [[ "$phrase" != "FLASH BOOT V2" ]]; then
  print "Confirmation did not match. Stopped without device access."
  exit 0
fi

if "$PYTHON" -B "$SCRIPT" --execute --approval-token "$APPROVAL_TOKEN"; then
  flash_status=0
else
  flash_status=$?
fi
print
if (( flash_status == 0 )); then
  print "Boot-feedback v2 guarded flash completed successfully."
else
  print -u2 "Boot-feedback v2 guarded flash did not complete successfully."
fi
read "?Press Return to close..."
exit $flash_status
'''
    return text.encode("utf-8")


def main() -> None:
    if not PACKAGE.is_file():
        raise FileNotFoundError(PACKAGE)
    package_sha = sha256(PACKAGE)
    manifest = manifest_bytes(package_sha)
    MANIFEST.write_bytes(manifest)
    manifest_sha = sha256_bytes(manifest)
    binding = binding_source(package_sha, manifest_sha)
    BINDING.write_bytes(binding)
    binding_sha = sha256_bytes(binding)
    wrapper = wrapper_source(package_sha, manifest_sha, binding_sha)
    WRAPPER.write_bytes(wrapper)
    wrapper_sha = sha256_bytes(wrapper)
    launcher = launcher_source(package_sha, wrapper_sha)
    LAUNCHER.write_bytes(launcher)
    os.chmod(LAUNCHER, 0o755)
    print(json.dumps({
        "package_sha256": package_sha,
        "manifest_sha256": manifest_sha,
        "binding_sha256": binding_sha,
        "wrapper_sha256": wrapper_sha,
        "launcher_sha256": sha256_bytes(launcher),
        "confirmation": "FLASH BOOT V2",
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
