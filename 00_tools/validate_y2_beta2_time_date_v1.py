#!/usr/bin/env python3
"""Focused offline validation for Beta v1.2.0 time/date persistence V1."""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-04-overlay-v7-test.zip"
PACKAGE = WORK / "beta2-05-time-date-v1-test.zip"
SYSTEM_DIR = WORK / "beta2-05-time-date-v1-system"
REPORT = WORK / "beta2-05-time-date-v1-focused-validation.json"
EXPECTED_BASE_SHA256 = "2ECCD463BECF733B2D222A23B6250DBF37403F0B8EF0B2FFF903845975CEE2EF"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def tool(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidate = Path(fallback)
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError(f"missing validation tool: {name}")


def debugfs(path: str, raw: Path, request: str, cwd: Path) -> str:
    result = subprocess.run(
        [path, "-R", request, str(raw)], cwd=cwd,
        check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check("pinned_overlay_v7_base",
          BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
          file_digest(BASE) if BASE.is_file() else "missing")
    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(PACKAGE) as candidate_zip:
        check("zip_crc",
              base_zip.testzip() is None and candidate_zip.testzip() is None,
              "base and candidate CRC clean")
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name)
                     for name in candidate_zip.namelist()}

    changed = [name for name in FIRMWARE_FILES
               if base[name] != candidate[name]]
    check("partition_delta_system_only", changed == ["system.img"], changed)
    unchanged = [name for name in FIRMWARE_FILES if name != "system.img"]
    check("boot_recovery_and_other_partitions_exact",
          all(base[name] == candidate[name] for name in unchanged),
          {name: digest(candidate[name]) for name in unchanged})

    manifest = json.loads(candidate["beta2-05-time-date-v1-test.json"])
    hashes_match = all(
        manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES
    )
    check("manifest_scope_and_hashes",
          manifest.get("branch") == "beta2/05-time-date-persistence"
          and manifest.get("changed_from_overlay_v7") == ["system.img"]
          and hashes_match,
          {"branch": manifest.get("branch"), "hashes_match": hashes_match})

    debugfs_path = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    simg2img_path = tool("simg2img", "/opt/homebrew/bin/simg2img")
    with tempfile.TemporaryDirectory(prefix="y2-time-date-v1-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run(
            [simg2img_path, str(sparse), str(raw)], check=True,
            capture_output=True, text=True)
        check("packaged_sparse_matches_validated_raw",
              file_digest(raw) == manifest["system"]["system_raw_sha256"],
              file_digest(raw))

        broker = temp / "broker.sh"
        setter = temp / "y2_clock_set"
        apk = temp / "Rockbox.apk"
        base_apk = temp / "Rockbox.base.apk"
        debugfs(debugfs_path, raw,
                f"dump /etc/y2_boot_route_broker.sh {broker.name}", temp)
        debugfs(debugfs_path, raw,
                f"dump /bin/y2_clock_set {setter.name}", temp)
        debugfs(debugfs_path, raw, f"dump /app/Rockbox.apk {apk.name}", temp)
        base_raw = (
            WORK / "y2-rockbox-system-prototype-v99-runtime-completion"
            / "system.raw.img"
        )
        debugfs(debugfs_path, base_raw,
                f"dump /app/Rockbox.apk {base_apk.name}", temp)

        check("embedded_broker_exact",
              broker.read_bytes()
              == (ROOT / "00_tools/y2_v99_system_broker.sh").read_bytes(),
              file_digest(broker))
        check("rockbox_apk_preserved",
              apk.read_bytes() == base_apk.read_bytes(), file_digest(apk))

        setter_data = setter.read_bytes()
        elf_ok = (
            setter_data[:4] == b"\x7fELF"
            and setter_data[4] == 1
            and setter_data[5] == 1
            and struct.unpack_from("<H", setter_data, 18)[0] == 40
            and b"/system/bin/linker\0" in setter_data
        )
        setter_tokens = (
            b"/dev/alarm", b"/dev/rtc0", b"status=ok",
            b"stage=write", b"stage=readback", b"drift_seconds=",
        )
        check("verified_writer_is_android_arm_elf",
              elf_ok and all(token in setter_data for token in setter_tokens),
              {"sha256": file_digest(setter), "elf_ok": elf_ok,
               "tokens": {token.decode(): token in setter_data
                          for token in setter_tokens}})

        broker_stat = debugfs(
            debugfs_path, raw, "stat /etc/y2_boot_route_broker.sh", temp)
        setter_stat = debugfs(debugfs_path, raw, "stat /bin/y2_clock_set", temp)
        broker_xattr = debugfs(
            debugfs_path, raw,
            "ea_list /etc/y2_boot_route_broker.sh", temp)
        setter_xattr = debugfs(
            debugfs_path, raw, "ea_list /bin/y2_clock_set", temp)
        check("embedded_modes_and_selinux_contexts",
              "Mode:  0644" in broker_stat
              and "system_file:s0" in broker_xattr
              and "Mode:  0755" in setter_stat
              and "toolbox_exec:s0" in setter_xattr,
              {"broker_stat": broker_stat.strip(),
               "setter_stat": setter_stat.strip(),
               "broker_xattr": broker_xattr.strip(),
               "setter_xattr": setter_xattr.strip()})

        shell = subprocess.run(
            ["sh", "-n", str(broker)], capture_output=True, text=True)
        check("embedded_broker_shell_parses", shell.returncode == 0,
              shell.stderr.strip())

    broker_text = (ROOT / "00_tools/y2_v99_system_broker.sh").read_text()
    check("broker_requires_verified_result_before_ok",
          'CLOCK_OUTPUT=$("$CLOCK_SETTER" "$CLOCK_VALUE" 2>&1)' in broker_text
          and 'if [ "$CLOCK_EXIT" -eq 0 ]; then' in broker_text
          and "date -s" not in broker_text
          and "hwclock" not in broker_text,
          "no false-positive toolbox date or absent hwclock path")

    source = (
        ROOT / "00_tools/y2_beta2_time_date_v1_clock_setter.c"
    ).read_text()
    source_tokens = (
        "ANDROID_ALARM_SET_RTC", "set_with_rtc_fallback",
        "settimeofday", "RTC_SET_TIME", "localtime_r",
        "MAX_READBACK_DRIFT_SECONDS", "original = *requested",
    )
    check("writer_source_has_validation_write_fallback_and_readback",
          all(token in source for token in source_tokens),
          {token: source.count(token) for token in source_tokens})

    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    check("system_filesystem_clean",
          all(f"Pass {number}:" in fsck_text for number in range(1, 6))
          and not any(token in fsck_text.lower()
                      for token in ("unexpected inconsistency", "corrupt", "error")),
          fsck_text.strip().splitlines()[-1])

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": "beta2-05-time-date-v1-test",
        "passed": passed,
        "total": len(results),
        "all_passed": passed == len(results),
        "package_sha256": file_digest(PACKAGE),
        "checks": results,
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
