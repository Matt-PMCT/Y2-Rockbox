#!/usr/bin/env python3
"""Independent offline gate for Beta 2 issue 01 boot-feedback v2."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import struct
import zipfile
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "y2-v99-runtime-completion-innioasis-full.zip"
CANDIDATE = WORK / "beta2-01-boot-feedback-v2-focused-test.zip"
REPORT = WORK / "beta2-01-boot-feedback-v2-independent-validation.json"
EXPECTED_BASE_SHA256 = (
    "259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81"
)
EXPECTED_CANDIDATE_SHA256 = (
    "1129D68507E8B3947455FEC03683511632A7DF6DE242E460581F6AB7510D44BF"
)
EXPECTED_LK_SHA256 = (
    "66B609ADE69A71C8DE4F49B8D4CEB986825655E11E531616498EF062C247CFBA"
)
EXPECTED_LOGO_SHA256 = (
    "B1D37FF6C4B4868FE62FB97E662FBA768699D0C27219E2199EE816BF643A1A2D"
)
LK_PATCH_OFFSET = 0x0836
LK_PATCH_END = 0x087C
LK_ROUTE_OFFSET = 0x1672
LK_ROUTE_END = 0x16A2
EXPECTED_LK_PATCH = bytes.fromhex(
    "40f2445005210722052306f0f4ff40f24250012101220f2306f0edff"
    "10f0cdfffff723fe3c2008f0a6fa40f24250002101220f2306f0dfff"
    "03b0bde8f08f00bf00bf00bf00bf"
)
ANDROID_EARLY_HAPTIC = r'''# Earliest safe haptic available after kernel/init has exposed the vibrator.
if [ -w /sys/class/timed_output/vibrator/enable ]; then
    echo 45 > /sys/class/timed_output/vibrator/enable
fi
'''.encode("ascii")


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v99 = load(
    "beta2_boot_v2_validator_v99",
    ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py",
)
PATCHER = v99.PATCHER
ROUTE_SCRIPT = v99.ROUTE_SCRIPT


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def thumb_bl_target(code: bytes, address: int) -> int:
    first, second = struct.unpack("<HH", code)
    if first & 0xF800 != 0xF000 or second & 0xD000 != 0xD000:
        raise AssertionError(f"Not a Thumb BL at 0x{address:X}: {code.hex()}")
    sign = (first >> 10) & 1
    imm10 = first & 0x03FF
    j1 = (second >> 13) & 1
    j2 = (second >> 11) & 1
    imm11 = second & 0x07FF
    i1 = (~(j1 ^ sign)) & 1
    i2 = (~(j2 ^ sign)) & 1
    offset = ((sign << 24) | (i1 << 23) | (i2 << 22)
              | (imm10 << 12) | (imm11 << 1))
    if sign:
        offset -= 1 << 25
    return address + 4 + offset


def logo_images(data: bytes) -> list[bytes]:
    magic, outer_size = struct.unpack_from("<II", data, 0)
    if magic != 0x58881688 or outer_size != len(data) - 0x200:
        raise AssertionError("Invalid MTK outer logo header")
    count, pack_size = struct.unpack_from("<II", data, 0x200)
    if count != 39 or pack_size != outer_size:
        raise AssertionError("Invalid MTK logo pack header")
    offsets = list(struct.unpack_from(f"<{count}I", data, 0x208))
    if offsets != sorted(offsets) or offsets[0] != 8 + count * 4:
        raise AssertionError("Invalid MTK logo offsets")
    pack = data[0x200:0x200 + pack_size]
    limits = offsets[1:] + [pack_size]
    return [zlib.decompress(pack[start:end])
            for start, end in zip(offsets, limits)]


def package(path: Path) -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise AssertionError(f"ZIP CRC failed: {path}")
        return {name: archive.read(name) for name in archive.namelist()}


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, evidence: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "evidence": evidence})
        if not passed:
            raise AssertionError(f"{name}: {evidence}")

    check("base_sha256", sha256(BASE) == EXPECTED_BASE_SHA256, sha256(BASE))
    check("candidate_sha256", sha256(CANDIDATE) == EXPECTED_CANDIDATE_SHA256,
          sha256(CANDIDATE))
    base = package(BASE)
    candidate = package(CANDIDATE)
    firmware = v99.FIRMWARE_FILES
    changed = [name for name in firmware
               if candidate[name] != base[name]]
    check("only_expected_partitions_changed",
          set(changed) == {"boot.img", "recovery.img", "lk.bin", "logo.bin"},
          changed)
    check("system_exact_v99", candidate["system.img"] == base["system.img"],
          sha256_bytes(candidate["system.img"]))
    check("preloader_exact_v99",
          candidate["preloader_eastaeon82_wet_kk.bin"]
          == base["preloader_eastaeon82_wet_kk.bin"],
          sha256_bytes(candidate["preloader_eastaeon82_wet_kk.bin"]))

    old_lk = base["lk.bin"]
    lk = candidate["lk.bin"]
    differences = [index for index, pair in enumerate(zip(old_lk, lk))
                   if pair[0] != pair[1]]
    check("lk_sha256", sha256_bytes(lk) == EXPECTED_LK_SHA256, sha256_bytes(lk))
    check("lk_size_unchanged", len(lk) == len(old_lk), len(lk))
    check("lk_patch_exact", lk[LK_PATCH_OFFSET:LK_PATCH_END] == EXPECTED_LK_PATCH,
          lk[LK_PATCH_OFFSET:LK_PATCH_END].hex())
    check("lk_delta_confined",
          differences and min(differences) >= LK_PATCH_OFFSET
          and max(differences) < LK_PATCH_END,
          {"count": len(differences), "first": min(differences),
           "last": max(differences)})
    check("accepted_route_patch_preserved",
          lk[LK_ROUTE_OFFSET:LK_ROUTE_END]
          == old_lk[LK_ROUTE_OFFSET:LK_ROUTE_END],
          sha256_bytes(lk[LK_ROUTE_OFFSET:LK_ROUTE_END]))
    check("keypad_pmic_call_preserved", lk[0x7A2:0x7A6] == old_lk[0x7A2:0x7A6]
          == bytes.fromhex("09f0b5fe"), lk[0x7A2:0x7A6].hex())
    check("normal_logo_call_preserved", lk[0x87C:0x880] == old_lk[0x87C:0x880]
          == bytes.fromhex("11f0baf8"), lk[0x87C:0x880].hex())

    calls = {
        0x0840: 0x782C,
        0x084E: 0x782C,
        0x0852: 0x117F0,
        0x0856: 0x04A0,
        0x085C: 0x8DAC,
        0x086A: 0x782C,
    }
    decoded = {f"0x{address:04X}": f"0x{thumb_bl_target(lk[address:address + 4], address):X}"
               for address in calls}
    check("lk_call_targets_exact",
          all(thumb_bl_target(lk[address:address + 4], address) == target
              for address, target in calls.items()), decoded)
    check("lk_return_epilogue_exact",
          lk[0x086E:0x0874] == bytes.fromhex("03b0bde8f08f"),
          lk[0x086E:0x0874].hex())

    old_logo = logo_images(base["logo.bin"])
    logo = logo_images(candidate["logo.bin"])
    check("logo_sha256", sha256_bytes(candidate["logo.bin"])
          == EXPECTED_LOGO_SHA256, sha256_bytes(candidate["logo.bin"]))
    check("logo_first_frame_nonblack", len(set(logo[0])) > 1,
          {"unique_bytes": len(set(logo[0])), "sha256": sha256_bytes(logo[0])})
    check("logo_normal_slots_match", logo[0] == logo[38], sha256_bytes(logo[0]))
    check("logo_charging_error_slots_preserved",
          all(logo[index] == old_logo[index] for index in range(1, 38)),
          "slots 1..37")

    for name in ("boot.img", "recovery.img"):
        old_parts = PATCHER.boot_tools.parse_boot_image(base[name])
        new_parts = PATCHER.boot_tools.parse_boot_image(candidate[name])
        check(f"{name}_kernel_exact", new_parts["kernel"] == old_parts["kernel"],
              sha256_bytes(new_parts["kernel"]))
        old_entries, *_ = PATCHER.ramdisk(base[name])
        new_entries, *_ = PATCHER.ramdisk(candidate[name])
        old_files = {entry["name"]: entry["data"] for entry in old_entries}
        new_files = {entry["name"]: entry["data"] for entry in new_entries}
        changed_ramdisk = sorted(
            path for path in old_files if old_files[path] != new_files.get(path))
        check(f"{name}_only_route_script_changed",
              changed_ramdisk == [ROUTE_SCRIPT], changed_ramdisk)
        check(f"{name}_android_early_haptic_removed",
              old_files[ROUTE_SCRIPT].count(ANDROID_EARLY_HAPTIC) == 1
              and new_files[ROUTE_SCRIPT].count(ANDROID_EARLY_HAPTIC) == 0,
              ROUTE_SCRIPT)
        expected_route = old_files[ROUTE_SCRIPT].replace(ANDROID_EARLY_HAPTIC, b"", 1)
        check(f"{name}_route_script_exact", new_files[ROUTE_SCRIPT] == expected_route,
              sha256_bytes(new_files[ROUTE_SCRIPT]))

    manifest_name = "beta2-01-boot-feedback-v2-focused-test.json"
    manifest = json.loads(candidate[manifest_name])
    check("manifest_iteration", manifest["iteration"] == "v2", manifest["iteration"])
    check("manifest_not_release", "not a Beta 2 release" in manifest["status"],
          manifest["status"])
    check("guarded_writer_warning",
          b"GUARDED SINGLE-PROCESS WRITER"
          in candidate["BETA2-01-BOOT-V2-READ-ME-FIRST.txt"],
          "readme warning present")

    report = {
        "candidate": CANDIDATE.name,
        "candidate_sha256": sha256(CANDIDATE),
        "result": "PASS",
        "checks_passed": len(checks),
        "checks": checks,
        "physical_status": "not flashed; physical confirmation required",
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "result": report["result"],
        "checks_passed": report["checks_passed"],
        "candidate_sha256": report["candidate_sha256"],
        "device_action": report["device_action"],
    }, indent=2))


if __name__ == "__main__":
    main()
