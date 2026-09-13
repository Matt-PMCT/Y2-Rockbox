#!/usr/bin/env python3
"""Offline integrity and post-boot ordering gates for Beta V2.5 V13."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v13_candidate.py"
SPEC = importlib.util.spec_from_file_location("v13_candidate", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)


def check(results: list[dict[str, object]], name: str, condition: bool) -> None:
    results.append({"name": name, "passed": bool(condition)})


def main() -> None:
    results: list[dict[str, object]] = []
    package_members = BUILD.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS

    check(results, "v12-base-hash-pinned",
          BUILD.file_hash(BUILD.V12_PACKAGE) == BUILD.V12_PACKAGE_SHA256)
    check(results, "v12-frozen-base-identity",
          BUILD.V12_PACKAGE_SHA256
          == "230553ddff394e242a40ca0778428ed786d9c794d7cb0220bc2ee88f4e246e42")

    with zipfile.ZipFile(BUILD.OUT) as archive, zipfile.ZipFile(BUILD.V12_PACKAGE) as base:
        check(results, "zip-crc", archive.testzip() is None)
        check(results, "inventory-exact", archive.namelist() == list(
            package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
        ))
        changed = [name for name in package_members
                   if archive.read(name) != base.read(name)]
        check(results, "payload-delta-boot-recovery-only",
              changed == ["boot.img", "recovery.img"])
        check(results, "no-full-install-payloads", all(
            name not in archive.namelist() for name in (
                "preloader_eastaeon82_wet_kk.bin", "MBR", "EBR1", "EBR2",
                "secro.img", "cache.img", "userdata.img",
            )))

        scatter = archive.read("MT6582_Android_scatter.txt")
        enabled = []
        current = b""
        for line in scatter.splitlines():
            stripped = line.strip()
            if stripped.startswith(b"partition_name:"):
                current = stripped.split(b":", 1)[1].strip()
            elif stripped.startswith(b"is_download:") \
                    and stripped.split(b":", 1)[1].strip().lower() == b"true":
                enabled.append(current)
        check(results, "five-target-scatter-exact", enabled == [
            b"UBOOT", b"BOOTIMG", b"RECOVERY", b"LOGO", b"ANDROID",
        ])
        check(results, "no-format-policy",
              b"FormatAll" not in scatter and b"format-download" not in scatter)

        manifest = json.loads(archive.read("UPDATE-MANIFEST.json"))
        check(results, "test-only-status",
              manifest["status"] == "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION")
        check(results, "publication-blocked",
              manifest["publication_authorized"] is False)
        check(results, "v13-build-identity",
              manifest["build_identity"]["build_id"] == BUILD.BUILD_ID)
        check(results, "official-stock-320-foundation",
              manifest["system"]["base"] == "official FM Stock 3.2.0 raw system")
        check(results, "exact-beta-v2-rockbox-apk",
              manifest["system"]["rockbox_apk_sha256"]
              == BUILD.V12.V7.V6.V5.V4.V3.V2.ACCEPTED_APK_SHA256)
        check(results, "state-preserving-policy",
              manifest["whole_user_erase"] is False
              and manifest["format_all"] is False)
        check(results, "manifest-declares-v12-only-route-delta",
              manifest["isolation_contract"]["changed_from_v12"] == [
                  "boot.img:sbin/y2v36route.sh",
                  "recovery.img:sbin/y2v36route.sh",
              ])

        sums = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check(results, "checksum-coverage", set(sums) == set(package_members))
        check(results, "checksum-values", all(
            BUILD.digest(archive.read(name)) == value
            for name, value in sums.items()))

        route_audit = BUILD.ROUTE_AUDIT.read_bytes()
        v12_guard = BUILD.V12.GUARD_SOURCE.read_bytes()
        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = BUILD.V12.V7.V6.V5.V4.V3.ramdisk(
                archive.read(image_name))
            base_parts, base_header, base_entries = \
                BUILD.V12.V7.V6.V5.V4.V3.ramdisk(base.read(image_name))
            current_entries = {entry["name"]: entry for entry in entries}
            base_entries_by_name = {entry["name"]: entry for entry in base_entries}
            delta = sorted(
                name for name in set(current_entries) | set(base_entries_by_name)
                if current_entries.get(name) != base_entries_by_name.get(name)
            )
            check(results, f"{image_name}-ramdisk-delta-route-only",
                  delta == ["sbin/y2v36route.sh"])
            check(results, f"{image_name}-kernel-unchanged",
                  parts["kernel"] == base_parts["kernel"])
            check(results, f"{image_name}-wrapper-unchanged",
                  header[:4] == base_header[:4] and header[8:] == base_header[8:])

            route = current_entries["sbin/y2v36route.sh"]["data"]
            guard = current_entries["sbin/y2v40routeguard.sh"]["data"]
            check(results, f"{image_name}-generated-route-exact",
                  route == route_audit)
            check(results, f"{image_name}-v12-presentation-byte-identical",
                  guard == v12_guard
                  and guard == base_entries_by_name["sbin/y2v40routeguard.sh"]["data"])

            readiness_start = route.find(b"READINESS_TICKS=0")
            readiness_accept = route.find(
                b'if [ "$BOOT_COMPLETE" -eq 1 ] && [ "$ROUTE_RECEIVER_READY" -eq 1 ]')
            readiness_timeout = route.find(b'if [ "$READINESS_READY" -ne 1 ]')
            initial_dispatch = route.find(b"dispatch_route initial")
            repair_start = route.find(b'if [ -r "$STOCK_ISOLATION_MARKER" ]')
            check(results, f"{image_name}-post-boot-gate-before-dispatch",
                  0 <= readiness_start < readiness_accept < readiness_timeout
                  < repair_start < initial_dispatch)
            check(results, f"{image_name}-real-boot-completion-required",
                  b'[ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ] && BOOT_COMPLETE=1'
                  in route[readiness_start:readiness_accept]
                  and b'"$BOOT_COMPLETE" -eq 1' in route[readiness_accept:readiness_timeout])

            # The only shell Activity launch is encapsulated by dispatch_route;
            # no invocation of it may occur before the complete readiness gate.
            check(results, f"{image_name}-no-preboot-activity-launch",
                  route.count(b"am start") == 1
                  and b'am start -n "$ROUTER_HOME"' in route
                  and route.count(b"dispatch_route initial") == 1
                  and initial_dispatch > readiness_timeout)

            check(results, f"{image_name}-receiver-readiness-required",
                  b"dumpsys package org.rockbox" in route[readiness_start:readiness_accept]
                  and b'grep -F "Y2FirmwareRouteReceiver"' in route[readiness_start:readiness_accept]
                  and b"ROUTE_RECEIVER_READY=1" in route[readiness_start:readiness_accept]
                  and b'"$ROUTE_RECEIVER_READY" -eq 1' in route[readiness_accept:readiness_timeout])
            check(results, f"{image_name}-rockbox-writable-primary-required",
                  b'is_mounted /storage/sdcard0' in route[readiness_start:readiness_accept]
                  and b': > "$PRIMARY_PROBE"' in route[readiness_start:readiness_accept]
                  and b'[ "$ROUTE" = "rockbox" ]' in route[readiness_start:readiness_accept]
                  and b'ROUTE_STORAGE_READY=0' in route[readiness_start:readiness_accept]
                  and b'"$ROUTE_STORAGE_READY" -eq 1' in route[readiness_accept:readiness_timeout])

            preboot = route[:readiness_timeout]
            check(results, f"{image_name}-no-preboot-package-mutation",
                  b"pm enable" not in preboot
                  and b"pm disable" not in preboot
                  and b"am force-stop" not in preboot
                  and b"pm clear" not in preboot)

            repair_end = route.find(b"DISPATCH_ATTEMPT=0", repair_start)
            repair = route[repair_start:repair_end]
            check(results, f"{image_name}-v11-repair-after-boot-completion",
                  repair_start > readiness_timeout
                  and b'REPAIR_OK=1' in repair)
            check(results, f"{image_name}-v11-five-enable-transaction", all(
                repair.count(token) == 1 for token in (
                    b'pm enable "$STOCK_BOOT" >> "$LOG" 2>&1 || REPAIR_OK=0',
                    b'pm enable "$STOCK_SD" >> "$LOG" 2>&1 || REPAIR_OK=0',
                    b'pm enable "$STOCK_PLAY" >> "$LOG" 2>&1 || REPAIR_OK=0',
                    b'pm enable "$STOCK_HOME" >> "$LOG" 2>&1 || REPAIR_OK=0',
                    b'pm enable "$STOCK_MAIN" >> "$LOG" 2>&1 || REPAIR_OK=0',
                )))
            success_branch = repair.find(b'if [ "$REPAIR_OK" -eq 1 ]')
            marker_remove = repair.find(b'rm -f "$STOCK_ISOLATION_MARKER"')
            failure_branch = repair.find(b"else", success_branch)
            check(results, f"{image_name}-marker-remove-only-on-full-success",
                  0 <= success_branch < marker_remove < failure_branch
                  and repair.count(b'rm -f "$STOCK_ISOLATION_MARKER"') == 1
                  and b"result=failed marker=retained" in repair[failure_branch:]
                  and b"exit 0" in repair[failure_branch:])

            check(results, f"{image_name}-no-stock-disable-or-force-stop",
                  b'pm disable "$STOCK_' not in route
                  and b'am force-stop "$STOCK' not in route)
            check(results, f"{image_name}-no-user-media-delete", all(
                token not in route + guard
                for token in (b"rm -rf", b"/Music", b"/music", b"mkfs", b"format")
            ))

    subprocess.run(["sh", "-n", str(BUILD.ROUTE_AUDIT)], check=True)
    check(results, "route-shell-syntax", True)
    writer_manifest = json.loads(BUILD.WRITER_MANIFEST.read_text())
    check(results, "writer-manifest-bound",
          writer_manifest["output"]["sha256"] == BUILD.file_hash(BUILD.OUT))
    check(results, "writer-member-count",
          writer_manifest["output"]["member_count"]
          == len(package_members) + 2)

    failed = [result["name"] for result in results if not result["passed"]]
    report = {
        "passed": len(results) - len(failed),
        "total": len(results),
        "failed": failed,
        "results": results,
    }
    print(json.dumps(report, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
