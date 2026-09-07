#!/usr/bin/env python3
"""Fail-closed five-target writer for the exact P14 V5 candidate."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import signal
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
VARIANT = os.environ.get("Y2_P14_WRITER_VARIANT", "v5")
if VARIANT not in ("v5", "v6", "v7", "v8"):
    raise RuntimeError(f"unsupported P14 writer variant: {VARIANT}")
VARIANT_LABEL = VARIANT.upper()
TOOLCHAINS = ROOT.parent / "y2-rbox-toolchains"
BASE_BINDING = ROOT / "00_tools/_y2_p14_v5_focused_writer_base.py"
BASE_BINDING_SHA256 = "2482b0373ad1fac7105e86f4c2f1352ceae48161daf8808c874ee5f628c143da"
LOCKED_PACKAGE = ROOT / (
    f"build-intermediates/beta2-p14-boot-presentation-{VARIANT}-p12-base-test.zip")
LOCKED_PACKAGE_SHA256 = {
    "v5": "48efd12d0afe50f22a900878cd99a7967c371ebbb61eee3e87905a9014655147",
    "v6": "59449b90b05de4b99344c9f0522c781eb23ef6a9180b549300b700b3a057960f",
    "v7": "6d498baba0ae5a80229c0772ae5ec586553bb02dfbb80228eae4376f718a999a",
    "v8": "3feb37a830a10b9677145b4282415f46a5017f475d69a6629e7848d0be91e689",
}[VARIANT]
LOCKED_MANIFEST = ROOT / (
    f"config/y2-beta2-p14-boot-presentation-{VARIANT}-guarded-writer-package-manifest.json")
LOCKED_MANIFEST_SHA256 = {
    "v5": "baef4a7812b58ba345fad2b1c59e6141312943da994189cdc1b6ea2389afab8c",
    "v6": "cbaa6d518479a17da87bae1427277a51d8398a71cab44a243ba3e1364f04b6a0",
    "v7": "9922ddc1e60ca3bd71d315173da4a724de5679ffef0a33c2c56ff2682a3972d4",
    "v8": "a65d866cde6d04ec31c1d336085fab6662ca0817b357080c1f8c7c9d49b3bf48",
}[VARIANT]
LOCKED_SCATTER_SHA256 = "dc2f0769ed4697fe16846fab092a2d7fd91f6ea117957c9ec4b8ef5eca83e658"
SYSTEM_RAW = (ROOT / "build-intermediates"
              / f"beta2-p14-boot-presentation-{VARIANT}-system/system.raw.img")
SYSTEM_RAW_SHA256 = {
    "v5": "4c43651a837d3c5fd37924c7b38a3b2dc2fa7a6405983ce623e5c970d41695c2",
    "v6": "efdd346f4d2bd1e64efa875a3a7619d49c58a88ff05b33b42cc19c579d1702dc",
    "v7": "b651b0ce0196e42bb062302fcb971b52a6a0627fcf968319f524c3f84ab2850f",
    "v8": "d539b740039d5da938098787a60fef28b3609788a7ef60e1cac4749bbdea5deb",
}[VARIANT]
SYSTEM_RAW_BYTES = 859832320

EXPECTED_SCATTER_ORDER = ("UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID")
EXPECTED_FINAL_ORDER = EXPECTED_SCATTER_ORDER
EXPECTED_FILES = {
    "UBOOT": "lk.bin",
    "BOOTIMG": "boot.img",
    "RECOVERY": "recovery.img",
    "LOGO": "logo.bin",
    "ANDROID": "system.img",
}
EXPECTED_USER_STARTS = {
    "uboot": 0x028A0000,
    "bootimg": 0x02900000,
    "recovery": 0x03900000,
    "logo": 0x04F80000,
    "android": 0x05D00000,
}
TABLE_PROBES = {
    "MBR": (0x00B80000, "4be9c92be18ba4169d4b050e18811c6650eab27a487f1c67f4a49efa01cd32a1"),
    "EBR1": (0x00C00000, "0eca0f26847ffd17426ffd7c9e976a7e28017cf6bc454d6478c68d3b2c52a64e"),
    "EBR2": (0x05280000, "699e1e33054e944e7b1776a539cd41551f4a066abc51535ccfc3d50b44c4ffc7"),
}
# Focused update packages deliberately omit partition-table payloads.  A
# candidate binding may supply immutable reference bytes here so the guard can
# still compare the live, preserved MBR/EBRs without making those tables write
# targets.  Legacy P14 packages leave this unset and use their bundled tables.
TABLE_PROBE_REFERENCE_BYTES: dict[str, bytes] | None = None
PROTECTED_RANGES = (
    ("pro_info", 0x00100000, 0x00300000),
    ("nvram", 0x00400000, 0x00500000),
    ("protect_f", 0x01480000, 0x00A00000),
    ("protect_s", 0x01E80000, 0x00A00000),
    ("seccfg", 0x02880000, 0x00020000),
    ("expdb", 0x05300000, 0x00A00000),
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_base_binding():
    if not BASE_BINDING.is_file() or sha256_file(BASE_BINDING) != BASE_BINDING_SHA256:
        raise RuntimeError("Validated Boot V9 writer base is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_p14_v5_writer_base", BASE_BINDING)
    if spec is None or spec.loader is None:
        raise RuntimeError(BASE_BINDING)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = load_base_binding()
writer = base.writer


def ranges_overlap(a_start: int, a_len: int, b_start: int, b_len: int) -> bool:
    return a_start < b_start + b_len and b_start < a_start + a_len


def table_probe_reference_bytes() -> dict[str, bytes]:
    if TABLE_PROBE_REFERENCE_BYTES is None:
        with zipfile.ZipFile(LOCKED_PACKAGE) as archive:
            references = {name: archive.read(name) for name in TABLE_PROBES}
    else:
        references = dict(TABLE_PROBE_REFERENCE_BYTES)
    if set(references) != set(TABLE_PROBES):
        raise writer.GateCGuardError("Pinned partition-table probe set changed")
    for name, (_start, expected_hash) in TABLE_PROBES.items():
        data = references[name]
        if len(data) != 512 or hashlib.sha256(data).hexdigest() != expected_hash:
            raise writer.GateCGuardError(f"Pinned stock {name} probe changed")
    return references


def validate_locked_package() -> dict[str, Any]:
    if (not SYSTEM_RAW.is_file() or SYSTEM_RAW.stat().st_size != SYSTEM_RAW_BYTES
            or sha256_file(SYSTEM_RAW) != SYSTEM_RAW_SHA256):
        raise writer.GateCGuardError("Pinned P14 V5 raw Android image is absent or drifted")
    writer.require_hash(LOCKED_PACKAGE, LOCKED_PACKAGE_SHA256, "locked P14 V5 package")
    writer.require_hash(LOCKED_MANIFEST, LOCKED_MANIFEST_SHA256, "locked P14 V5 manifest")
    manifest = json.loads(LOCKED_MANIFEST.read_text("utf-8"))
    members = manifest.get("members", [])
    if manifest.get("output") != {
        "sha256": LOCKED_PACKAGE_SHA256,
        "member_count": len(members),
    }:
        raise writer.GateCGuardError("P14 V5 manifest output contract changed")

    with zipfile.ZipFile(LOCKED_PACKAGE) as archive:
        infos = archive.infolist()
        names = [item.filename for item in infos]
        if len(names) != len(set(names)):
            raise writer.GateCGuardError("P14 V5 contains duplicate ZIP members")
        if names != [item["name"] for item in members]:
            raise writer.GateCGuardError(f"P14 V5 ZIP member order changed: {names}")
        for recorded, info in zip(members, infos):
            digest = hashlib.sha256()
            with archive.open(info) as stream:
                for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
                    digest.update(block)
            if info.file_size != recorded["size"] or digest.hexdigest() != recorded["sha256"]:
                raise writer.GateCGuardError(f"P14 V5 member changed: {info.filename}")
        scatter = archive.read("MT6582_Android_scatter.txt")

    if hashlib.sha256(scatter).hexdigest() != LOCKED_SCATTER_SHA256:
        raise writer.GateCGuardError("P14 V5 scatter changed")
    parts = writer.parse_scatter(scatter.decode("utf-8"))
    downloads = [
        part for part in parts
        if part.get("is_download", "").lower() == "true"
        and part.get("file_name", "").upper() != "NONE"
    ]
    order = tuple(part["partition_name"].upper() for part in downloads)
    if order != EXPECTED_SCATTER_ORDER:
        raise writer.GateCGuardError(f"P14 V5 write order changed: {order}")
    files = {part["partition_name"].upper(): part["file_name"] for part in downloads}
    if files != EXPECTED_FILES:
        raise writer.GateCGuardError(f"P14 V5 image mapping changed: {files}")
    table_probe_reference_bytes()

    ranges: list[dict[str, Any]] = []
    for part in downloads:
        name = part["partition_name"].lower()
        if part["region"].upper() != "EMMC_USER":
            raise writer.GateCGuardError(f"Unexpected P14 V5 write region: {name}")
        start = int(part["linear_start_addr"], 16) - 0x00880000
        length = int(part["partition_size"], 16)
        if EXPECTED_USER_STARTS.get(name) != start:
            raise writer.GateCGuardError(f"P14 V5 USER start changed for {name}: {start:#x}")
        for protected_name, protected_start, protected_length in PROTECTED_RANGES:
            if ranges_overlap(start, length, protected_start, protected_length):
                raise writer.GateCGuardError(
                    f"P14 V5 target {name} overlaps protected {protected_name}"
                )
        ranges.append({"name": name.upper(), "start": start, "length": length})

    return {
        "status": "offline-pass-physical-boundary",
        "device_accessed": False,
        "package": str(LOCKED_PACKAGE),
        "package_sha256": LOCKED_PACKAGE_SHA256,
        "scatter_sha256": LOCKED_SCATTER_SHA256,
        "write_order": list(EXPECTED_FINAL_ORDER),
        "write_count": len(EXPECTED_FINAL_ORDER),
        "auxiliary_resets": 0,
        "whole_user_erase": False,
        "format_user_before_flash": False,
        "format_skippable_partitions": False,
        "preloader_target": "not-written",
        "protected_range_overlaps": 0,
        "user_target_ranges": ranges,
        "execution_model": "single-process-direct-mtk-core",
        "extracted_payload_rehash_before_connect": True,
        "prewrite_table_probes": list(TABLE_PROBES),
        "postwrite_full_readbacks": list(EXPECTED_FINAL_ORDER),
        "focused_final_verifier":
            f"five-target-full-readback; Android compared to pinned P14 {VARIANT_LABEL} raw image",
        "android_full_readback_bytes": SYSTEM_RAW_BYTES,
        "android_full_readback_sha256": SYSTEM_RAW_SHA256,
        "preserved_partitions": [
            "PRELOADER", "MBR", "EBR1", "SEC_RO", "EBR2", "CACHE", "USRDATA"
        ],
        "accepted_connection_modes": ["BROM", "PRELOADER"],
        "exact_emmc_identity_required": {
            "user_size": base.EXPECTED_USER_SIZE,
            "boot1_size": base.EXPECTED_BOOT_SIZE,
            "boot2_size": base.EXPECTED_BOOT_SIZE,
            "cid": base.EXPECTED_CID,
        },
    }


def validate_extracted_payload(extract_dir: Path) -> None:
    writer.require_hash(LOCKED_MANIFEST, LOCKED_MANIFEST_SHA256, "locked P14 V5 manifest")
    manifest = json.loads(LOCKED_MANIFEST.read_text("utf-8"))
    recorded = {item["name"]: item["sha256"] for item in manifest["members"]}
    required = set(EXPECTED_FILES.values()) | {"MT6582_Android_scatter.txt"}
    if not required.issubset(recorded):
        raise writer.GateCGuardError("P14 V5 manifest does not cover every write payload")
    root = extract_dir.resolve()
    for name in sorted(required):
        path = (root / name).resolve()
        if path.parent != root:
            raise writer.GateCGuardError(f"Extracted payload escaped its directory: {name}")
        writer.require_hash(path, recorded[name], f"extracted P14 V5 payload {name}")


def install_runtime_guards(FlashWorker: type) -> None:
    # Reuse only the already-audited identity/range/write-strategy machinery.
    # Its globals are rebound to this immutable five-target package first.
    base.LOCKED_PACKAGE = LOCKED_PACKAGE
    base.LOCKED_PACKAGE_SHA256 = LOCKED_PACKAGE_SHA256
    base.LOCKED_MANIFEST = LOCKED_MANIFEST
    base.LOCKED_MANIFEST_SHA256 = LOCKED_MANIFEST_SHA256
    base.LOCKED_SCATTER_SHA256 = LOCKED_SCATTER_SHA256
    base.EXPECTED_SCATTER_ORDER = EXPECTED_SCATTER_ORDER
    base.EXPECTED_FINAL_ORDER = EXPECTED_FINAL_ORDER
    base.EXPECTED_FILES = EXPECTED_FILES
    base.EXPECTED_USER_STARTS = EXPECTED_USER_STARTS
    base.PROTECTED_RANGES = PROTECTED_RANGES
    base.validate_locked_package = validate_locked_package
    base.validate_extracted_payload = validate_extracted_payload

    # Including ANDROID makes the vendor planner initially label this focused
    # set as safe_full_flash even though tables, cache, userdata and preloader
    # are absent. Normalize that classification before the audited V9 guard
    # sees it. This is Download Only: never permit a whole-USER format or the
    # full-ROM auxiliary-reset path.
    original_build_strategy = FlashWorker._build_write_strategy

    def focused_build_strategy(
        self: Any, profile: Any, image_files: list[tuple[str, Path]]
    ) -> Any:
        strategy = original_build_strategy(self, profile, image_files)
        strategy.safe_full_flash = False
        strategy.format_user_before_flash = False
        strategy.format_skippable_partitions = False
        return strategy

    FlashWorker._build_write_strategy = focused_build_strategy
    base.install_runtime_guards(FlashWorker)

    original_read_partition_cache = FlashWorker._read_partition_cache

    def guarded_read_partition_cache(
        self: Any,
        mtk: Any,
        image_files: list[tuple[str, Path]],
        reconnect_check: bool = False,
    ) -> tuple[dict[str, tuple[int, int]], bool]:
        if not reconnect_check and not getattr(self, "_y2_p14_v5_tables_probed", False):
            references = table_probe_reference_bytes()
            for name, (start, _expected_hash) in TABLE_PROBES.items():
                expected = references[name]
                actual = self._read_user_blob(mtk, start, len(expected))
                if actual != expected:
                    raise writer.GateCGuardError(
                        f"Prewrite {name} probe failed at USER {start:#x}"
                    )
            self._y2_p14_v5_tables_probed = True
            self.log_message.emit("P14 V5 guard: prewrite MBR/EBR1/EBR2 probes passed")
        return original_read_partition_cache(self, mtk, image_files, reconnect_check)

    def focused_final_verifier(
        self: Any,
        mtk: Any,
        scatter_path: Path,
        image_files: list[tuple[str, Path]],
    ) -> None:
        if not getattr(self, "_y2_p14_v5_tables_probed", False):
            raise writer.GateCGuardError("P14 V5 prewrite table probes did not run")
        if hashlib.sha256(scatter_path.read_bytes()).hexdigest() != LOCKED_SCATTER_SHA256:
            raise writer.GateCGuardError("Extracted P14 V5 scatter changed before final verify")
        order = tuple(name.upper() for name, _path in image_files)
        if order != EXPECTED_FINAL_ORDER:
            raise writer.GateCGuardError(f"P14 V5 final verification order changed: {order}")
        with tempfile.TemporaryDirectory(prefix="y2-p14-v5-full-readback-") as temp:
            temp_root = Path(temp)
            for part_name, file_path in image_files:
                upper = part_name.upper()
                lower = part_name.lower()
                target = self._scatter_user_addr_map.get(lower)
                if target is None or int(target[0]) != EXPECTED_USER_STARTS[lower]:
                    raise writer.GateCGuardError(
                        f"P14 V5 full readback target changed: {part_name}")
                expected = SYSTEM_RAW if upper == "ANDROID" else file_path
                expected_hash = (SYSTEM_RAW_SHA256 if upper == "ANDROID"
                                 else sha256_file(file_path))
                length = expected.stat().st_size
                output = temp_root / f"{lower}.full.bin"
                self.log_message.emit(
                    f"P14 V5 full readback: {upper} {length} bytes")
                result = mtk.daloader.readflash(
                    addr=int(target[0]), length=length, filename=str(output),
                    parttype="user", display=True)
                if (result is not True or not output.is_file()
                        or output.stat().st_size != length):
                    raise writer.GateCGuardError(
                        f"P14 V5 full readback failed for {upper}")
                actual_hash = sha256_file(output)
                if actual_hash != expected_hash:
                    raise writer.GateCGuardError(
                        f"P14 V5 full readback mismatch for {upper}: {actual_hash}")
                self.log_message.emit(
                    f"P14 V5 full readback passed: {upper} {actual_hash}")
        self._y2_p14_v5_full_readback_passed = True
        self.log_message.emit(
            "P14 V5 final verification passed: full readback of all five targets")
        return None

    FlashWorker._read_partition_cache = guarded_read_partition_cache
    FlashWorker._verify_partition_table_after_flash = focused_final_verifier


def offline_plan() -> dict[str, object]:
    plan = validate_locked_package()
    writer.prepare_runtime()
    plan.update({
        "binding": f"beta2-p14-boot-presentation-{VARIANT}-state-preserving",
        "base_binding": str(BASE_BINDING),
        "base_binding_sha256": BASE_BINDING_SHA256,
        "source_writer": str(base.SOURCE_WRITER),
        "source_writer_sha256": base.SOURCE_WRITER_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "signed_app_verified": True,
        "execution_enabled": False,
        "device_accessed": False,
        "state_preserving_update": True,
        "next_authority_required": "connect powered-off Y2 after validation",
    })
    return plan


def run_execute() -> int:
    if writer.mtk_usb_present():
        raise writer.GateCGuardError(
            "A MediaTek USB device is already attached. Disconnect Y2 before arming P14 V5."
        )
    plan = validate_locked_package()
    FlashWorker = writer.prepare_runtime()
    install_runtime_guards(FlashWorker)
    print(json.dumps(plan, indent=2, sort_keys=True), flush=True)
    print("\nP14 V5 writer ready. Keep Y2 off until the waiting prompt appears.\n", flush=True)

    result: dict[str, Any] = {"finished": False, "success": False, "error": ""}
    worker = FlashWorker(str(LOCKED_PACKAGE))
    worker.progress.connect(lambda value: print(f"PROGRESS:{value}", flush=True))
    worker.step_changed.connect(lambda value: print(f"STEP:{value}", flush=True))
    worker.log_message.connect(lambda value: print(value, flush=True))

    def finished(success: bool, error: str) -> None:
        result.update(finished=True, success=bool(success), error=str(error))

    worker.finished.connect(finished)

    def cancel(_signum: int, _frame: Any) -> None:
        print("Received signal; cancelling P14 V5 writer...", flush=True)
        worker.cancel()

    signal.signal(signal.SIGINT, cancel)
    signal.signal(signal.SIGTERM, cancel)
    worker.run()
    if not result["finished"]:
        raise writer.GateCGuardError("P14 V5 writer exited without a completion signal")
    if not result["success"]:
        raise writer.GateCGuardError(f"P14 V5 flash failed: {result['error']}")
    if not getattr(worker, "_y2_p14_v5_full_readback_passed", False):
        raise writer.GateCGuardError("P14 V5 completed without its full readback gate")
    print("P14 V5 five-partition flash and full readback verification complete.", flush=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", required=True)
    parser.parse_args()
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"P14 V5 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
