#!/usr/bin/env python3
"""Offline safety, integrity, and delta gates for Beta V2.5 V16."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v16_usb_overlay_guard.py"
SPEC = importlib.util.spec_from_file_location("v16_candidate", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)

PACKAGE_SHA256 = "efda0da2e15f0e4e09c6882ac57d08499278dea9d3cd21e98b90a798f348cb13"
WRITER_MANIFEST_SHA256 = "20bcabb023af44db42cf6d3911695c433990ed46a13a0005df18c1b2d3e0dc04"
ROUTE_GUARD_SHA256 = "8eaec6eab6b6cdbd4023038649a77240dc54801c87ac22f9b9e66bf4699feff1"
USB_GUARD_SHA256 = "b54fe231a3278468448f74fae1ded4b330187de524937d9a6a5479da68b0164f"


def main() -> None:
    results = []
    def check(name, condition):
        results.append({"name": name, "passed": bool(condition)})

    tools = BUILD.V15.V14.V13.V12.V7.V6.V5.V4.V3
    package_members = BUILD.V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    check("v15-base-pinned", BUILD.file_hash(BUILD.V15_PACKAGE) == BUILD.V15_PACKAGE_SHA256)
    check("v16-package-pinned", BUILD.file_hash(BUILD.OUT) == PACKAGE_SHA256)
    check("writer-manifest-pinned", BUILD.file_hash(BUILD.WRITER_MANIFEST) == WRITER_MANIFEST_SHA256)
    check("route-guard-pinned", BUILD.file_hash(BUILD.ROUTE_GUARD_AUDIT) == ROUTE_GUARD_SHA256)
    check("usb-guard-pinned", BUILD.file_hash(BUILD.USB_GUARD_AUDIT) == USB_GUARD_SHA256)

    with zipfile.ZipFile(BUILD.OUT) as archive, zipfile.ZipFile(BUILD.V15_PACKAGE) as base:
        check("zip-crc", archive.testzip() is None)
        check("inventory-exact", archive.namelist() == list(package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")))
        changed = [name for name in package_members if archive.read(name) != base.read(name)]
        check("payload-delta-boot-recovery-only", changed == ["boot.img", "recovery.img"])
        check("stock-system-byte-identical", archive.read("system.img") == base.read("system.img"))
        check("no-full-install-images", all(name not in archive.namelist() for name in
              ("preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2", "secro.img", "cache.img", "userdata.img")))
        scatter = archive.read("MT6582_Android_scatter.txt")
        enabled, current = [], b""
        for line in scatter.splitlines():
            stripped = line.strip()
            if stripped.startswith(b"partition_name:"):
                current = stripped.split(b":", 1)[1].strip()
            elif stripped.startswith(b"is_download:") and stripped.split(b":", 1)[1].strip().lower() == b"true":
                enabled.append(current)
        check("five-target-scatter", enabled == [b"UBOOT", b"BOOTIMG", b"RECOVERY", b"LOGO", b"ANDROID"])

        manifest = json.loads(archive.read("UPDATE-MANIFEST.json"))
        check("test-only-publication-blocked", manifest["publication_authorized"] is False
              and manifest["status"] == "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION")
        check("build-identity", manifest["build_identity"]["build_id"] == BUILD.BUILD_ID)
        check("stock-320-foundation", manifest["system"]["base"] == "official FM Stock 3.2.0 raw system")
        check("state-preserving", manifest["whole_user_erase"] is False and manifest["format_all"] is False)
        correction = manifest["v16_usb_overlay_correction"]
        check("no-persistent-or-storage-mutation-claim", correction["package_force_stop"] is False
              and correction["component_state_mutation"] is False
              and correction["userdata_or_media_mutation"] is False)

        sums = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check("checksums-cover-payloads", set(sums) == set(package_members))
        check("checksums-match", all(BUILD.digest(archive.read(name)) == value for name, value in sums.items()))

        route_expected = BUILD.v16_route_guard()
        usb_expected = BUILD.v16_usb_guard()
        check("generated-route-exact", BUILD.ROUTE_GUARD_AUDIT.read_bytes() == route_expected)
        check("generated-usb-exact", BUILD.USB_GUARD_AUDIT.read_bytes() == usb_expected)
        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = tools.ramdisk(archive.read(image_name))
            base_parts, base_header, base_entries = tools.ramdisk(base.read(image_name))
            current_entries = {entry["name"]: entry for entry in entries}
            base_map = {entry["name"]: entry for entry in base_entries}
            delta = sorted(name for name in set(current_entries) | set(base_map)
                           if current_entries.get(name) != base_map.get(name))
            check(f"{image_name}-ramdisk-two-guard-delta", delta == ["sbin/y2v39usbguard.sh", "sbin/y2v40routeguard.sh"])
            check(f"{image_name}-kernel-dt-wrapper-unchanged", parts["kernel"] == base_parts["kernel"]
                  and parts["second"] == base_parts["second"] and parts["dt"] == base_parts["dt"]
                  and header[:4] == base_header[:4] and header[8:] == base_header[8:])
            route = current_entries["sbin/y2v40routeguard.sh"]["data"]
            usb = current_entries["sbin/y2v39usbguard.sh"]["data"]
            check(f"{image_name}-guards-exact", route == route_expected and usb == usb_expected)
            check(f"{image_name}-title-two-half-second-checks", b'[ "$SUPPRESS_STABLE" -ge 2 ]' in route
                  and b'[ "$SUPPRESS_ATTEMPT" -lt 8 ] && sleep 0.5' in route)
            check(f"{image_name}-usb-no-package-component-mutation", all(token not in usb for token in
                  (b"am force-stop", b"pm disable", b"pm enable", b"set-stopped-state", b"pm clear")))
            check(f"{image_name}-usb-one-exact-pid-kill", usb.count(b'kill -9 "$PID"') == 1
                  and b'"$STOCK_PACKAGE"|"$STOCK_PACKAGE":*' in usb
                  and b'[ "$PID" -gt 1 ]' in usb)
            check(f"{image_name}-usb-authority-before-kill", usb.find(b"if ! authority_valid; then")
                  < usb.find(b'kill -9 "$PID"'))
            check(f"{image_name}-usb-current-boot-authority", all(token in usb for token in
                  (b'/proc/sys/kernel/random/boot_id', b'getprop sys.boot_completed',
                   b'getprop "$ROUTE_PROPERTY"', b'getprop "$DISPATCH_PROPERTY"',
                   b'getprop "$SUPPRESSED_PROPERTY"')))
            check(f"{image_name}-usb-fast-nonblocking-poll", b'POLL_SECONDS="0.1"' in usb
                  and b'am start -n "$USB_ACTIVITY"' in usb and b"am start -W" not in usb)
            check(f"{image_name}-usb-bounded-session", b'MAX_KILLS_PER_SESSION=12' in usb
                  and b'DISCONNECT_REARM_POLLS=10' in usb)
            check(f"{image_name}-no-storage-destruction", all(token not in route + usb for token in
                  (b"rm -rf", b"mkfs", b"format ", b"/Music", b"/music", b"mount ", b"umount")))

    subprocess.run(["sh", "-n", str(BUILD.ROUTE_GUARD_AUDIT)], check=True)
    subprocess.run(["sh", "-n", str(BUILD.USB_GUARD_AUDIT)], check=True)
    check("shell-syntax", True)
    writer = json.loads(BUILD.WRITER_MANIFEST.read_text())
    check("writer-bound", writer["output"]["sha256"] == PACKAGE_SHA256
          and writer["output"]["member_count"] == len(package_members) + 2)
    report = json.loads(BUILD.REPORT.read_text())
    check("report-test-only", report["status"] == "TEST_ONLY_NOT_FOR_PUBLICATION"
          and report["physical_tested"] is False and report["publication_authorized"] is False)
    failed = [item["name"] for item in results if not item["passed"]]
    output = {"passed": len(results) - len(failed), "total": len(results), "failed": failed, "results": results}
    print(json.dumps(output, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
