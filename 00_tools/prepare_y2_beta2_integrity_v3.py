#!/usr/bin/env python3
"""Stage the exact light Integrity Baseline V3 guarded-flash bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_PACKAGE = ROOT / "build-intermediates/beta2-integrity-v3-test.zip"
SOURCE_SHA256 = "0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c"
SOURCE_MANIFEST = ROOT / "config/y2-beta2-integrity-v3-guarded-writer-package-manifest.json"
SOURCE_MANIFEST_SHA256 = "012c0c7bdb96766fc791d9f079ae9dc3e8664986e3fc4886b395e8bcf2876047"
SOURCE_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
PACKAGE_NAME = "beta2-integrity-v3-test.zip"
APPROVAL_TOKEN = "Y2-INTEGRITY-V3-0E800FDC"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git(*args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(ROOT), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def wrapper_text() -> str:
    return f'''#!/usr/bin/env python3
"""Hash-pinned guarded writer for Y2 Integrity Baseline V3."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


BUNDLE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BUNDLE_DIR.parents[1]
LOCKED_PACKAGE = BUNDLE_DIR / {PACKAGE_NAME!r}
LOCKED_PACKAGE_SHA256 = {SOURCE_SHA256!r}
LOCKED_MANIFEST = PROJECT_ROOT / "config/y2-beta2-integrity-v3-guarded-writer-package-manifest.json"
LOCKED_MANIFEST_SHA256 = {SOURCE_MANIFEST_SHA256!r}
LOCKED_SCATTER_SHA256 = "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"
SOURCE_WRITER_SHA256 = {SOURCE_WRITER_SHA256!r}
APPROVAL_TOKEN = {APPROVAL_TOKEN!r}


class IntegrityGuardError(RuntimeError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def locate_toolchains() -> Path:
    for parent in (PROJECT_ROOT, *PROJECT_ROOT.parents):
        candidate = parent / "y2-rbox-toolchains"
        if (candidate / "run_y2_v88_gate_c_flash.py").is_file():
            return candidate
    raise IntegrityGuardError("shared y2-rbox-toolchains directory was not found")


def load_writer():
    source = locate_toolchains() / "run_y2_v88_gate_c_flash.py"
    if sha256_file(source) != SOURCE_WRITER_SHA256:
        raise IntegrityGuardError("proven V88 writer is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_integrity_v3_writer", source)
    if spec is None or spec.loader is None:
        raise IntegrityGuardError(str(source))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_writer()
writer.LOCKED_PACKAGE = LOCKED_PACKAGE
writer.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
writer.LOCKED_MANIFEST = LOCKED_MANIFEST
writer.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
writer.LOCKED_SCATTER_SHA256 = LOCKED_SCATTER_SHA256


def validated_plan() -> dict[str, object]:
    if sha256_file(LOCKED_PACKAGE) != LOCKED_PACKAGE_SHA256:
        raise IntegrityGuardError("Integrity V3 package is missing or drifted")
    if sha256_file(LOCKED_MANIFEST) != LOCKED_MANIFEST_SHA256:
        raise IntegrityGuardError("Integrity V3 package manifest is missing or drifted")
    plan = writer.validate_locked_package()
    writer.prepare_runtime()
    required = {{
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "write_count": 12,
        "auxiliary_resets": 0,
        "whole_user_erase": False,
        "format_user_before_flash": False,
        "format_skippable_partitions": False,
        "protected_range_overlaps": 0,
        "preloader_target": "EMMC_BOOT_1-last",
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
    }}
    drifted = {{
        key: {{"expected": expected, "actual": plan.get(key)}}
        for key, expected in required.items() if plan.get(key) != expected
    }}
    if drifted:
        raise IntegrityGuardError(f"guarded plan drifted: {{drifted}}")
    if tuple(plan.get("write_order", [])) != writer.EXPECTED_FINAL_ORDER:
        raise IntegrityGuardError("final partition write order drifted")
    plan.update({{
        "binding": "y2-beta2-integrity-baseline-v3",
        "execution_enabled": False,
        "device_accessed": False,
        "physical_execution_started": False,
    }})
    return plan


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
                raise IntegrityGuardError("approval token is invalid in offline mode")
            print(json.dumps(validated_plan(), indent=2, sort_keys=True))
            return 0
        if args.approval_token != APPROVAL_TOKEN:
            raise IntegrityGuardError("exact Integrity V3 approval token required")
        validated_plan()
        return writer.run_execute()
    except (IntegrityGuardError, writer.GateCGuardError, zipfile.BadZipFile,
            json.JSONDecodeError) as exc:
        print(f"Integrity V3 guarded execution failure: {{exc}}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
'''


def launcher_text(expected_head: str, wrapper_sha: str) -> str:
    return f'''#!/bin/zsh
set -euo pipefail

BUNDLE_DIR="${{0:A:h}}"
PROJECT_ROOT="${{BUNDLE_DIR:h:h}}"
WORKSPACE_ROOT="${{PROJECT_ROOT:h:h}}"
PYTHON="$WORKSPACE_ROOT/y2-rbox-toolchains/innioasis-readback-venv/bin/python"
SCRIPT="$BUNDLE_DIR/run_y2_integrity_v3_guarded_flash.py"
PACKAGE="$BUNDLE_DIR/{PACKAGE_NAME}"
EXPECTED_COMMIT="{expected_head}"
EXPECTED_SCRIPT_SHA256="{wrapper_sha}"
EXPECTED_PACKAGE_SHA256="{SOURCE_SHA256}"
APPROVAL_TOKEN="{APPROVAL_TOKEN}"

export PYTHONDONTWRITEBYTECODE=1

[[ -x "$PYTHON" ]] || {{ print -u2 "Missing dedicated Python 3.10 environment: $PYTHON"; exit 1; }}
[[ -f "$SCRIPT" ]] || {{ print -u2 "Missing Integrity V3 guarded writer: $SCRIPT"; exit 1; }}
[[ -f "$PACKAGE" ]] || {{ print -u2 "Missing locked Integrity V3 package: $PACKAGE"; exit 1; }}
[[ "$(git -C "$PROJECT_ROOT" rev-parse HEAD)" == "$EXPECTED_COMMIT" ]] || {{
  print -u2 "Integration main advanced after Integrity V3 was prepared."; exit 1; }}

SCRIPT_SHA256="$(shasum -a 256 "$SCRIPT" | awk '{{print $1}}')"
PACKAGE_SHA256="$(shasum -a 256 "$PACKAGE" | awk '{{print $1}}')"
[[ "$SCRIPT_SHA256" == "$EXPECTED_SCRIPT_SHA256" ]] || {{
  print -u2 "Integrity V3 writer hash mismatch: $SCRIPT_SHA256"; exit 1; }}
[[ "$PACKAGE_SHA256" == "$EXPECTED_PACKAGE_SHA256" ]] || {{
  print -u2 "Integrity V3 package hash mismatch: $PACKAGE_SHA256"; exit 1; }}
if pgrep -f 'InnioasisUpdater|SP.?Flash|flash_tool|run_y2_integrity_v3_guarded_flash.py.*--execute' >/dev/null; then
  print -u2 "Another updater or writer process is already running."
  exit 1
fi
if /usr/sbin/ioreg -p IOUSB -l -w 0 | grep -Eiq 'mediatek|mt65|0x0e8d'; then
  print -u2 "A MediaTek USB device is already attached. Disconnect it first."
  exit 1
fi

"$PYTHON" -B "$SCRIPT" --offline

print
print "INTEGRITY BASELINE V3 OFFLINE PREFLIGHT PASSED."
print "This operation overwrites all 12 downloadable Y2 firmware partitions."
print "It performs no whole-USER erase and suppresses protected auxiliary resets."
print "Package SHA-256: $EXPECTED_PACKAGE_SHA256"
read "answer?Arm the guarded Integrity V3 writer? [Y/N] "
case "${{answer:l}}" in
  y|yes) ;;
  *) print "Stopped without device access."; exit 0 ;;
esac

read "phrase?Type FLASH INTEGRITY V3 to confirm the 12-partition write: "
if [[ "$phrase" != "FLASH INTEGRITY V3" ]]; then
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
  print "Integrity Baseline V3 guarded flash completed successfully."
else
  print -u2 "Integrity Baseline V3 guarded flash did not complete successfully."
fi
read "?Press Return to close..."
exit $flash_status
'''


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    allowed_parent = (ROOT / "12_build_outputs").resolve()
    if output.parent != allowed_parent:
        raise SystemExit(f"output must be a direct child of {allowed_parent}")
    if output.exists():
        raise SystemExit(f"refusing to overwrite existing output: {output}")

    expected_head = git("rev-parse", "HEAD")
    if git("rev-parse", "main") != expected_head:
        raise SystemExit("checked-out commit does not match local main")
    if git("status", "--porcelain", "--untracked-files=no"):
        raise SystemExit("tracked worktree changes must be committed before bundle preparation")
    if not SOURCE_PACKAGE.is_file() or sha256(SOURCE_PACKAGE) != SOURCE_SHA256:
        raise SystemExit("Integrity V3 package is missing or drifted")
    if not SOURCE_MANIFEST.is_file() or sha256(SOURCE_MANIFEST) != SOURCE_MANIFEST_SHA256:
        raise SystemExit("Integrity V3 writer manifest is missing or drifted")
    with zipfile.ZipFile(SOURCE_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise SystemExit("Integrity V3 package failed CRC")

    output.mkdir(parents=True)
    shutil.copyfile(SOURCE_PACKAGE, output / PACKAGE_NAME)
    wrapper = wrapper_text().encode("utf-8")
    wrapper_path = output / "run_y2_integrity_v3_guarded_flash.py"
    wrapper_path.write_bytes(wrapper)
    launcher = launcher_text(expected_head, hashlib.sha256(wrapper).hexdigest()).encode("utf-8")
    launcher_path = output / "Launch Y2 Integrity Baseline V3 Guarded Flash.command"
    launcher_path.write_bytes(launcher)
    launcher_path.chmod(0o755)

    gates = {
        "P01": "accepted Bluetooth/Stock V8 payload retained byte-exact outside the V3 APK",
        "P02": "centre-button WAKE_DROPPED implementation retained",
        "P03": "Now Playing short/long Back mappings retained",
        "P04": "current-boot proof repairs route swaps; Volume Down remains fixed",
        "P05": "accepted clock writer and monotonic native library retained",
        "P06": "post-USB Android key sounds now isolated with wheel haptics",
        "P07-P08": "accepted USB guard retained byte-exact",
        "P09": "preservation-safe scatter/writer flow retained",
    }
    manifest = {
        "candidate": "y2-beta2-integrity-baseline-v3",
        "status": "internal focused integrity-test candidate; not a Beta release",
        "main_commit": expected_head,
        "firmware_source": PACKAGE_NAME,
        "firmware_sha256": SOURCE_SHA256,
        "firmware_bytes": SOURCE_PACKAGE.stat().st_size,
        "firmware_delta_from_integrity_v2": ["boot.img", "recovery.img", "system.img"],
        "fastboot_beta_feature": False,
        "gates": gates,
        "writer_source_sha256": SOURCE_WRITER_SHA256,
        "writer_manifest_sha256": SOURCE_MANIFEST_SHA256,
        "wrapper_sha256": hashlib.sha256(wrapper).hexdigest(),
        "launcher_sha256": hashlib.sha256(launcher).hexdigest(),
        "device_action": "none",
    }
    (output / "INTEGRITY-V3-MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (output / "README-FIRST.md").write_text(
        "# Y2 Integrity Baseline V3\n\n"
        f"Main: `{expected_head}`  \n"
        f"Firmware SHA-256: `{SOURCE_SHA256}`\n\n"
        "This light V3 retains the accepted Integrity V2 baseline and changes "
        "only boot, recovery, and system for current-boot route proof and "
        "post-USB key-sound isolation. Fastboot is not a beta feature.\n\n"
        "The physical gate is intentionally narrow: saved-Stock Volume-Up to "
        "Rockbox, post-USB Rockbox feedback, and one ordinary boot smoke check.\n",
        encoding="utf-8",
    )
    (output / "FOCUSED-PHYSICAL-TEST.md").write_text(
        "# Integrity V3 focused physical test\n\n"
        "1. After the guarded flash, insert the diagnostic microSD and cold boot "
        "with no volume button. Require Rockbox root and confirm time/date and "
        "the saved wheel setting remain correct.\n"
        "2. Cold boot with Volume Down, select Y2 Stock, then Save & restart. "
        "Require Stock with no upper-right artifact.\n"
        "3. Power off. Hold Volume Up, press Power, and keep Volume Up held "
        "through the route cue. Require Rockbox root with no artifact, black "
        "stranding, or sleep-timeout failure.\n"
        "4. In Rockbox, enable USB storage; require both Mac volumes. Safely "
        "eject both, disable USB storage, and require Rockbox to return cleanly.\n"
        "5. Move the wheel and press navigation keys. Require only the configured "
        "Rockbox wheel feedback: no Stock key tones after USB.\n"
        "6. Play a known track and power-cycle once into the saved normal route. "
        "Require playback and route smoke checks to pass. Then power off and "
        "return the microSD to the Mac for diagnostics.\n\n"
        "Stop at the first failure and preserve the complete SD debug folder. "
        "Do not test simultaneous-volume input or fastboot.\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
