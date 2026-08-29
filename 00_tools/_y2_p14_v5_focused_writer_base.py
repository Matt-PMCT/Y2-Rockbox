#!/usr/bin/env python3
"""Audited focused-writer base retained for the P14 V5 binding."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import signal
import struct
import zipfile
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
TOOLCHAINS = next(
    (path for path in (
        ROOT.parent / "y2-rbox-toolchains",
        ROOT.parents[1] / "y2-rbox-toolchains",
    ) if path.is_dir()),
    ROOT.parent / "y2-rbox-toolchains",
)
SOURCE_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
SOURCE_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
LOCKED_PACKAGE = ROOT / "build-intermediates/beta2-01-boot-performance-v9-test.zip"
LOCKED_PACKAGE_SHA256 = "07e30ad0a0221a4128975cef7f6061d0431bad68525c10eb139126ef1f8dcefe"
LOCKED_MANIFEST = ROOT / "config/y2-beta2-boot-v9-guarded-writer-package-manifest.json"
LOCKED_MANIFEST_SHA256 = "a83c0ca1b3991b96373867c954f2e2505591b55de54c712b226918d95e7da915"
LOCKED_SCATTER_SHA256 = "89652557a07e2a347c33826cdd2870eb3254b3e4180558df12b7b5a047a6eb4d"

EXPECTED_SCATTER_ORDER = ("UBOOT", "BOOTIMG", "RECOVERY", "LOGO")
EXPECTED_FINAL_ORDER = EXPECTED_SCATTER_ORDER
EXPECTED_FILES = {
    "UBOOT": "lk.bin",
    "BOOTIMG": "boot.img",
    "RECOVERY": "recovery.img",
    "LOGO": "logo.bin",
}
EXPECTED_USER_STARTS = {
    "uboot": 0x028A0000,
    "bootimg": 0x02900000,
    "recovery": 0x03900000,
    "logo": 0x04F80000,
}
EXPECTED_USER_SIZE = 0x1D2000000
EXPECTED_BOOT_SIZE = 0x00400000
EXPECTED_CID = "4e58324d15010046e0f5444d42063522"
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


def load_locked_writer():
    if not SOURCE_WRITER.is_file() or sha256_file(SOURCE_WRITER) != SOURCE_WRITER_SHA256:
        raise RuntimeError("Proven V88 single-process writer is missing or drifted")
    spec = importlib.util.spec_from_file_location("y2_gate_c_beta2_boot_v9", SOURCE_WRITER)
    if spec is None or spec.loader is None:
        raise RuntimeError(SOURCE_WRITER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


writer = load_locked_writer()


def ranges_overlap(a_start: int, a_len: int, b_start: int, b_len: int) -> bool:
    return a_start < b_start + b_len and b_start < a_start + a_len


def validate_locked_package() -> dict[str, Any]:
    writer.require_hash(LOCKED_PACKAGE, LOCKED_PACKAGE_SHA256, "locked Boot V9 package")
    writer.require_hash(LOCKED_MANIFEST, LOCKED_MANIFEST_SHA256, "locked Boot V9 manifest")
    manifest = json.loads(LOCKED_MANIFEST.read_text("utf-8"))
    output = manifest.get("output", {})
    members = manifest.get("members", [])
    if output != {"sha256": LOCKED_PACKAGE_SHA256, "member_count": len(members)}:
        raise writer.GateCGuardError("Boot V9 manifest output contract changed")

    with zipfile.ZipFile(LOCKED_PACKAGE) as archive:
        infos = archive.infolist()
        names = [item.filename for item in infos]
        if len(names) != len(set(names)):
            raise writer.GateCGuardError("Boot V9 contains duplicate ZIP members")
        if names != [item["name"] for item in members]:
            raise writer.GateCGuardError(f"Boot V9 ZIP member order changed: {names}")
        for recorded, info in zip(members, infos):
            data = archive.read(info)
            if info.file_size != recorded["size"] or hashlib.sha256(data).hexdigest() != recorded["sha256"]:
                raise writer.GateCGuardError(f"Boot V9 member changed: {info.filename}")
        scatter = archive.read("MT6582_Android_scatter.txt")

    if hashlib.sha256(scatter).hexdigest() != LOCKED_SCATTER_SHA256:
        raise writer.GateCGuardError("Boot V9 scatter changed")
    parts = writer.parse_scatter(scatter.decode("utf-8"))
    downloads = [
        part for part in parts
        if part.get("is_download", "").lower() == "true"
        and part.get("file_name", "").upper() != "NONE"
    ]
    order = tuple(part["partition_name"].upper() for part in downloads)
    if order != EXPECTED_SCATTER_ORDER:
        raise writer.GateCGuardError(f"Boot V9 write order changed: {order}")
    files = {part["partition_name"].upper(): part["file_name"] for part in downloads}
    if files != EXPECTED_FILES:
        raise writer.GateCGuardError(f"Boot V9 image mapping changed: {files}")

    ranges: list[dict[str, Any]] = []
    for part in downloads:
        name = part["partition_name"].lower()
        if part["region"].upper() != "EMMC_USER":
            raise writer.GateCGuardError(f"Unexpected Boot V9 write region: {name}")
        start = int(part["linear_start_addr"], 16) - 0x00880000
        length = int(part["partition_size"], 16)
        if EXPECTED_USER_STARTS.get(name) != start:
            raise writer.GateCGuardError(f"Boot V9 USER start changed for {name}: {start:#x}")
        for protected_name, protected_start, protected_length in PROTECTED_RANGES:
            if ranges_overlap(start, length, protected_start, protected_length):
                raise writer.GateCGuardError(
                    f"Boot V9 target {name} overlaps protected {protected_name}"
                )
        ranges.append({"name": name.upper(), "start": start, "length": length})

    return {
        "status": "offline-pass-explicit-physical-approval-required",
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
        "preserved_partitions": [
            "PRELOADER", "MBR", "EBR1", "SEC_RO", "EBR2",
            "ANDROID", "CACHE", "USRDATA",
        ],
        "accepted_connection_modes": ["BROM", "PRELOADER"],
        "exact_emmc_identity_required": {
            "user_size": EXPECTED_USER_SIZE,
            "boot1_size": EXPECTED_BOOT_SIZE,
            "boot2_size": EXPECTED_BOOT_SIZE,
            "cid": EXPECTED_CID,
        },
    }


def validate_extracted_payload(extract_dir: Path) -> None:
    writer.require_hash(LOCKED_MANIFEST, LOCKED_MANIFEST_SHA256, "locked Boot V9 manifest")
    manifest = json.loads(LOCKED_MANIFEST.read_text("utf-8"))
    recorded = {item["name"]: item["sha256"] for item in manifest["members"]}
    required = set(EXPECTED_FILES.values()) | {"MT6582_Android_scatter.txt"}
    if not required.issubset(recorded):
        raise writer.GateCGuardError("Boot V9 manifest does not cover every write payload")
    root = extract_dir.resolve()
    for name in sorted(required):
        path = (root / name).resolve()
        if path.parent != root:
            raise writer.GateCGuardError(f"Extracted payload escaped its directory: {name}")
        writer.require_hash(path, recorded[name], f"extracted Boot V9 payload {name}")


def install_runtime_guards(FlashWorker: type) -> None:
    original_do_flash = FlashWorker._do_flash
    original_build_strategy = FlashWorker._build_write_strategy

    def guarded_do_flash(self: Any) -> Any:
        validate_locked_package()
        if Path(self.package_path).resolve() != LOCKED_PACKAGE.resolve():
            raise writer.GateCGuardError(f"Boot V9 package path changed: {self.package_path}")
        self._y2_boot_v9_guard_armed = True
        self.log_message.emit(
            "Boot V9 guard armed: exact four-partition package and signed writer verified"
        )
        return original_do_flash(self)

    def guarded_build_strategy(
        self: Any, profile: Any, image_files: list[tuple[str, Path]]
    ) -> Any:
        if not getattr(self, "_y2_boot_v9_guard_armed", False):
            raise writer.GateCGuardError("Boot V9 guard was not armed")
        parsed_order = tuple(name.upper() for name, _path in image_files)
        if parsed_order != EXPECTED_SCATTER_ORDER:
            raise writer.GateCGuardError(f"Boot V9 parsed order changed: {parsed_order}")
        profile_values = (profile.hwcode, profile.cpu, profile.flashmode, profile.storage)
        if profile_values != (0x6582, "MT6582_MT6574_MT8382", "LEGACY", "emmc"):
            raise writer.GateCGuardError(f"Boot V9 device profile mismatch: {profile_values}")
        mtk = getattr(self, "_active_mtk", None)
        if mtk is None:
            raise writer.GateCGuardError("Boot V9 active MTK session is missing")
        try:
            daloader = mtk.daloader
            emmc = daloader.daconfig.legacy_storage.emmc
            live_identity = {
                "hwcode": int(mtk.config.hwcode),
                "is_brom": bool(mtk.config.is_brom),
                "flashmode": int(daloader.flashmode),
                "storage": str(daloader.daconfig.storage.flashtype),
                "user_size": int(emmc.m_emmc_ua_size),
                "boot1_size": int(emmc.m_emmc_boot1_size),
                "boot2_size": int(emmc.m_emmc_boot2_size),
                "cid": struct.pack("<QQ", *emmc.m_emmc_cid).hex(),
            }
        except (AttributeError, TypeError, ValueError, struct.error) as exc:
            raise writer.GateCGuardError("Boot V9 could not read exact eMMC identity") from exc
        expected_identity = {
            "hwcode": 0x6582,
            "is_brom": bool(profile.is_brom),
            "flashmode": 3,
            "storage": "emmc",
            "user_size": EXPECTED_USER_SIZE,
            "boot1_size": EXPECTED_BOOT_SIZE,
            "boot2_size": EXPECTED_BOOT_SIZE,
            "cid": EXPECTED_CID,
        }
        if live_identity != expected_identity:
            raise writer.GateCGuardError(f"Boot V9 exact Y2/eMMC identity mismatch: {live_identity}")

        strategy = original_build_strategy(self, profile, image_files)
        # The vendor writer infers that a partial scatter is unsafe and would
        # otherwise format USER first. Boot V9 is an intentional Download Only
        # update: preserve initialized CACHE/USRDATA and all untargeted ranges.
        strategy.format_user_before_flash = False
        strategy_values = {
            "safe_full_flash": strategy.safe_full_flash,
            "format_user_before_flash": strategy.format_user_before_flash,
            "format_skippable_partitions": strategy.format_skippable_partitions,
            "legacy_preloader_last": strategy.legacy_preloader_last,
            "force_segmented_user_writes": strategy.force_segmented_user_writes,
            "segmented_write_bytes": strategy.segmented_write_bytes,
        }
        expected_strategy = {
            "safe_full_flash": False,
            "format_user_before_flash": False,
            "format_skippable_partitions": False,
            "legacy_preloader_last": True,
            "force_segmented_user_writes": True,
            "segmented_write_bytes": 50 * 1024 * 1024,
        }
        if strategy_values != expected_strategy:
            raise writer.GateCGuardError(f"Boot V9 strategy changed: {strategy_values}")
        self._y2_boot_v9_strategy_guarded = True
        self.log_message.emit(
            "Boot V9 guard: exact Y2 identity and four-partition Download Only strategy verified"
        )
        return strategy

    def guarded_runtime_resets(
        self: Any,
        mtk: Any,
        scatter_path: Path,
        image_files: list[tuple[str, Path]],
        safe_full_flash: bool,
        gpt_cache: dict[str, tuple[int, int]] | None = None,
    ) -> list[tuple[str, int, int]]:
        del mtk, gpt_cache
        if not getattr(self, "_y2_boot_v9_strategy_guarded", False):
            raise writer.GateCGuardError("Boot V9 write strategy was not guarded")
        if hashlib.sha256(scatter_path.read_bytes()).hexdigest() != LOCKED_SCATTER_SHA256:
            raise writer.GateCGuardError("Extracted Boot V9 scatter changed")
        final_order = tuple(name.upper() for name, _path in image_files)
        if final_order != EXPECTED_FINAL_ORDER:
            raise writer.GateCGuardError(f"Boot V9 final order changed: {final_order}")
        if safe_full_flash:
            raise writer.GateCGuardError("Boot V9 unexpectedly entered full-flash mode")
        starts = {
            name: int(value[0]) for name, value in self._scatter_user_addr_map.items()
            if name in EXPECTED_USER_STARTS
        }
        if starts != EXPECTED_USER_STARTS:
            raise writer.GateCGuardError(f"Boot V9 calibrated USER ranges changed: {starts}")
        self.log_message.emit(
            "Boot V9 guard: no auxiliary reset, whole-USER erase, preloader, or table write"
        )
        return []

    def direct_mtk_core(
        self: Any, extract_dir: Path, scatter_file: Path, scatter_platform: str = ""
    ) -> Any:
        if not getattr(self, "_y2_boot_v9_guard_armed", False):
            raise writer.GateCGuardError("Boot V9 direct writer was not armed")
        validate_extracted_payload(Path(extract_dir))
        self.log_message.emit(
            "Boot V9 execution: four payloads rehashed; direct single-process MTK core"
        )
        return self._flash_via_mtkclient_core(extract_dir, scatter_file, scatter_platform)

    FlashWorker._do_flash = guarded_do_flash
    FlashWorker._build_write_strategy = guarded_build_strategy
    FlashWorker._scatter_runtime_reset_partitions = guarded_runtime_resets
    FlashWorker._flash_via_mtkclient = direct_mtk_core


def offline_plan() -> dict[str, object]:
    plan = validate_locked_package()
    writer.prepare_runtime()
    plan.update({
        "binding": "beta2-01-boot-performance-v9-focused-test",
        "source_writer": str(SOURCE_WRITER),
        "source_writer_sha256": SOURCE_WRITER_SHA256,
        "package_manifest": str(LOCKED_MANIFEST),
        "package_manifest_sha256": LOCKED_MANIFEST_SHA256,
        "signed_app_verified": True,
        "execution_enabled": False,
        "device_accessed": False,
        "next_authority_required": "separate explicit physical approval",
    })
    return plan


def run_execute() -> int:
    if writer.mtk_usb_present():
        raise writer.GateCGuardError(
            "A MediaTek USB device is already attached. Disconnect the Y2 before arming Boot V9."
        )
    plan = validate_locked_package()
    FlashWorker = writer.prepare_runtime()
    install_runtime_guards(FlashWorker)
    print(json.dumps(plan, indent=2, sort_keys=True), flush=True)
    print("\nBoot V9 writer ready. Keep Y2 off until the waiting prompt appears.\n", flush=True)

    result: dict[str, Any] = {"finished": False, "success": False, "error": ""}
    worker = FlashWorker(str(LOCKED_PACKAGE))
    worker.progress.connect(lambda value: print(f"PROGRESS:{value}", flush=True))
    worker.step_changed.connect(lambda value: print(f"STEP:{value}", flush=True))
    worker.log_message.connect(lambda value: print(value, flush=True))

    def finished(success: bool, error: str) -> None:
        result.update(finished=True, success=bool(success), error=str(error))

    worker.finished.connect(finished)

    def cancel(_signum: int, _frame: Any) -> None:
        print("Received signal; cancelling Boot V9 writer...", flush=True)
        worker.cancel()

    signal.signal(signal.SIGINT, cancel)
    signal.signal(signal.SIGTERM, cancel)
    worker.run()
    if not result["finished"]:
        raise writer.GateCGuardError("Boot V9 writer exited without a completion signal")
    if not result["success"]:
        raise writer.GateCGuardError(f"Boot V9 flash failed: {result['error']}")
    print("Boot V9 four-partition flash complete.", flush=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", required=True)
    parser.parse_args()
    try:
        print(json.dumps(offline_plan(), indent=2, sort_keys=True))
        return 0
    except (RuntimeError, writer.GateCGuardError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f"Boot V9 guarded-writer offline failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
