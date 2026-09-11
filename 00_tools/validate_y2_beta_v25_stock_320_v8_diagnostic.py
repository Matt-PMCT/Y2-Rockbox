#!/usr/bin/env python3
"""Offline contract checks for the V8 clean-state diagnostic package."""

from __future__ import annotations

import importlib.util
import json
import shlex
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v8_diagnostic.py"
SPEC = importlib.util.spec_from_file_location("v8_diagnostic", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)


def check(results: list[dict[str, object]], name: str, condition: bool) -> None:
    results.append({"name": name, "passed": bool(condition)})


def main() -> None:
    results: list[dict[str, object]] = []
    with zipfile.ZipFile(BUILD.OUT) as archive, zipfile.ZipFile(BUILD.V7_PACKAGE) as base:
        check(results, "zip-crc", archive.testzip() is None)
        names = archive.namelist()
        check(results, "inventory-exact", names == list(
            BUILD.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
            + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
        ))
        changed = [name for name in BUILD.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
                   if archive.read(name) != base.read(name)]
        check(results, "payload-delta-boot-recovery-only", changed == ["boot.img", "recovery.img"])
        check(results, "five-target-scatter", all(token in archive.read(
            "MT6582_Android_scatter.txt") for token in (
                b"partition_name: UBOOT", b"partition_name: BOOTIMG",
                b"partition_name: RECOVERY", b"partition_name: LOGO",
                b"partition_name: ANDROID",
            )))
        scatter = archive.read("MT6582_Android_scatter.txt")
        check(results, "no-full-install-payloads", all(token not in names for token in (
            "MBR", "EBR1", "EBR2", "cache.img", "userdata.img", "secro.img"
        )))
        check(results, "no-format-policy", b"FormatAll" not in scatter and b"format-download" not in scatter)

        manifest = json.loads(archive.read("UPDATE-MANIFEST.json"))
        check(results, "diagnostic-only-status", manifest["status"] ==
              "DIAGNOSTIC PHYSICAL TEST ONLY - NOT FOR PUBLICATION")
        check(results, "publication-blocked", manifest["publication_authorized"] is False)
        check(results, "internal-log-destination", manifest["v7_failure_hypothesis"][
              "internal_log_directory"] == "/storage/sdcard0/RBOX_TEST_LOGS/<boot-id>")

        sums = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check(results, "checksum-coverage", set(sums) == set(BUILD.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS))
        check(results, "checksum-values", all(BUILD.digest(archive.read(name)) == value
              for name, value in sums.items()))

        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = BUILD.V7.V6.V5.V4.V3.ramdisk(archive.read(image_name))
            base_parts, base_header, base_entries = BUILD.V7.V6.V5.V4.V3.ramdisk(base.read(image_name))
            current = {entry["name"]: entry for entry in entries}
            previous = {entry["name"]: entry for entry in base_entries}
            entry_delta = sorted(name for name in set(current) | set(previous)
                                 if current.get(name) != previous.get(name))
            check(results, f"{image_name}-ramdisk-delta-exact", entry_delta == [
                "sbin/y2v36route.sh", "sbin/y2v54earlydiag.sh"
            ])
            check(results, f"{image_name}-kernel-unchanged", parts["kernel"] == base_parts["kernel"])
            check(results, f"{image_name}-wrapper-unchanged", header[:4] == base_header[:4]
                  and header[8:] == base_header[8:])
            route = current["sbin/y2v36route.sh"]["data"]
            logger = current["sbin/y2v54earlydiag.sh"]["data"]
            check(results, f"{image_name}-final-framework-gate", route.count(
                b'while [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ]') == 1)
            check(results, f"{image_name}-bounded-framework-wait", b'FRAMEWORK_ATTEMPT" -lt 75' in route)
            check(results, f"{image_name}-internal-logger", b"/storage/sdcard0/RBOX_TEST_LOGS" in logger)
            check(results, f"{image_name}-logger-bounded", b'TICK" -lt 120' in logger
                  and b'DUMPSYS_TICKS" -lt 3' in logger)
            check(results, f"{image_name}-no-user-delete", all(token not in logger for token in (
                b"rm -rf", b"format", b"/Music", b"/music"
            )))

    subprocess.run(["sh", "-n", str(BUILD.LOGGER_SOURCE)], check=True)
    check(results, "logger-shell-syntax", True)
    check(results, "base-hash-pinned", BUILD.file_hash(BUILD.V7_PACKAGE) == BUILD.V7_PACKAGE_SHA256)
    check(results, "writer-manifest-bound", json.loads(BUILD.WRITER_MANIFEST.read_text())[
          "output"]["sha256"] == BUILD.file_hash(BUILD.OUT))
    failed = [result["name"] for result in results if not result["passed"]]
    report = {"passed": len(results) - len(failed), "total": len(results),
              "failed": failed, "results": results}
    print(json.dumps(report, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
