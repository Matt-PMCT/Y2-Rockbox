#!/usr/bin/env python3
"""Offline integrity and authenticated-title settle gates for Beta V2.5 V14."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v14_candidate.py"
SPEC = importlib.util.spec_from_file_location("v14_candidate", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)

V14_PACKAGE_SHA256 = "7008f885d6ee28b2b23f9a413532dd94d78e893bcc02c6e67f13ecd0703030a4"
V14_WRITER_MANIFEST_SHA256 = "740a936e6cf77818c88b02827176a237f494f421b745f6505442cbf2cbcf7cb3"
V14_GUARD_SHA256 = "658e9af126a73d864ffeb6c3cafb7b198beeb4d32eab5ac9feb0101f17227f16"


def check(results: list[dict[str, object]], name: str, condition: bool) -> None:
    results.append({"name": name, "passed": bool(condition)})


def main() -> None:
    results: list[dict[str, object]] = []
    tools = BUILD.V13.V12.V7.V6.V5.V4.V3
    package_members = BUILD.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS

    check(results, "v13-base-hash-pinned",
          BUILD.file_hash(BUILD.V13_PACKAGE) == BUILD.V13_PACKAGE_SHA256)
    check(results, "v13-frozen-base-identity",
          BUILD.V13_PACKAGE_SHA256
          == "118b349459176addd9430ab058b68a57be6857c7f280689cc48ac8e398d64f17")
    check(results, "v14-package-hash-pinned",
          BUILD.file_hash(BUILD.OUT) == V14_PACKAGE_SHA256)
    check(results, "v14-writer-manifest-hash-pinned",
          BUILD.file_hash(BUILD.WRITER_MANIFEST) == V14_WRITER_MANIFEST_SHA256)
    check(results, "v14-guard-audit-hash-pinned",
          BUILD.file_hash(BUILD.GUARD_AUDIT) == V14_GUARD_SHA256)

    with zipfile.ZipFile(BUILD.OUT) as archive, \
            zipfile.ZipFile(BUILD.V13_PACKAGE) as base:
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
        enabled: list[bytes] = []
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
        check(results, "v14-build-identity",
              manifest["build_identity"]["build_id"] == BUILD.BUILD_ID)
        check(results, "official-stock-320-foundation",
              manifest["system"]["base"] == "official FM Stock 3.2.0 raw system")
        check(results, "exact-beta-v2-rockbox-apk",
              manifest["system"]["rockbox_apk_sha256"]
              == BUILD.V13.V12.V7.V6.V5.V4.V3.V2.ACCEPTED_APK_SHA256)
        check(results, "state-preserving-policy",
              manifest["whole_user_erase"] is False
              and manifest["format_all"] is False)
        check(results, "manifest-declares-v13-guard-only-delta",
              manifest["isolation_contract"]["changed_from_v13"] == [
                  "boot.img:sbin/y2v40routeguard.sh",
                  "recovery.img:sbin/y2v40routeguard.sh",
              ])
        check(results, "manifest-declares-v13-runtime-unchanged",
              manifest["isolation_contract"]["unchanged_from_v13"] == [
                  "lk.bin", "logo.bin", "system.img", "Rockbox.apk",
                  "native Rockbox core", "sbin/y2v36route.sh",
                  "Stock 3.2.0 filesystem foundation",
              ])
        correction = manifest["v14_title_settle_correction"]
        check(results, "manifest-title-settle-contract",
              correction["correction"] == (
                  "after the protocol-v3 current-boot final-title record, wait exactly "
                  "750 ms for compositor settle and revalidate physical route, effective "
                  "route, dispatch boot ID and title record before release"
              ))

        sums: dict[str, str] = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check(results, "checksum-coverage", set(sums) == set(package_members))
        check(results, "checksum-values", all(
            BUILD.digest(archive.read(name)) == value
            for name, value in sums.items()))

        guard_audit = BUILD.GUARD_AUDIT.read_bytes()
        expected_guard = BUILD.v14_guard()
        v13_guard = BUILD.V13.V12.GUARD_SOURCE.read_bytes()
        route_path = "sbin/y2v36route.sh"
        guard_path = "sbin/y2v40routeguard.sh"

        check(results, "generated-guard-exact-and-pinned",
              guard_audit == expected_guard
              and BUILD.digest(guard_audit) == V14_GUARD_SHA256)
        check(results, "guard-changed-from-v13", guard_audit != v13_guard)

        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = tools.ramdisk(archive.read(image_name))
            base_parts, base_header, base_entries = tools.ramdisk(base.read(image_name))
            current_entries = {entry["name"]: entry for entry in entries}
            base_entries_by_name = {entry["name"]: entry for entry in base_entries}
            delta = sorted(
                name for name in set(current_entries) | set(base_entries_by_name)
                if current_entries.get(name) != base_entries_by_name.get(name)
            )
            check(results, f"{image_name}-ramdisk-delta-guard-only",
                  delta == [guard_path])
            check(results, f"{image_name}-kernel-unchanged",
                  parts["kernel"] == base_parts["kernel"])
            check(results, f"{image_name}-second-dt-unchanged",
                  parts["second"] == base_parts["second"]
                  and parts["dt"] == base_parts["dt"])
            check(results, f"{image_name}-wrapper-unchanged",
                  header[:4] == base_header[:4] and header[8:] == base_header[8:])

            route = current_entries[route_path]["data"]
            guard = current_entries[guard_path]["data"]
            check(results, f"{image_name}-v13-route-byte-identical",
                  route == base_entries_by_name[route_path]["data"])
            check(results, f"{image_name}-embedded-guard-exact",
                  guard == guard_audit and BUILD.digest(guard) == V14_GUARD_SHA256)

            auth_function = guard.find(b"read_title_ready() {")
            auth_function_end = guard.find(b"\n}\n", auth_function) + 3
            auth = guard[auth_function:auth_function_end]
            check(results, f"{image_name}-protocol-v3-current-boot-title-auth",
                  auth.count(b'<string name="protocol_version">3</string>') == 1
                  and auth.count(b'<string name="boot_id">') == 1
                  and auth.count(b'"$BOOT_ID"') == 1
                  and auth.count(b'<string name="route">rockbox</string>') == 1
                  and auth.count(b'<string name="title_ready">1</string>') == 1)

            dispatch_auth = guard.find(b'if [ "$DISPATCHED" = "$BOOT_ID" ]; then')
            rockbox_auth = guard.find(
                b'if [ "$ROUTE" = "rockbox" ] && read_title_ready; then',
                dispatch_auth)
            authenticated_log = guard.find(b'event=title-authenticated', rockbox_auth)
            settle = guard.find(b'"$TOOLBOX" usleep 750000')
            release = guard.find(b'setprop "$TITLE_PROPERTY" 1', settle)
            check(results, f"{image_name}-settle-after-authentication",
                  0 <= dispatch_auth < rockbox_auth < authenticated_log < settle < release)
            check(results, f"{image_name}-exactly-one-bounded-settle",
                  guard.count(b'"$TOOLBOX" usleep 750000') == 1
                  and guard.count(b"usleep") == 1
                  and b"while" not in guard[authenticated_log:settle])

            revalidate_start = settle + len(b'"$TOOLBOX" usleep 750000')
            revalidate_end = guard.find(b'if [ -n "$RELEASE" ]; then', revalidate_start)
            revalidate = guard[revalidate_start:revalidate_end]
            physical_check = (
                b'[ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ]')
            effective_check = (
                b'[ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" != "rockbox" ]')
            dispatch_check = (
                b'[ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ]')
            title_check = b'|| ! read_title_ready; then'
            check(results, f"{image_name}-post-settle-authority-revalidated",
                  all(revalidate.count(token) == 1 for token in (
                      physical_check, effective_check, dispatch_check, title_check,
                  )))
            cancel = revalidate.find(b'RELEASE=""')
            complete = revalidate.find(b"event=title-settle-complete")
            check(results, f"{image_name}-failed-revalidation-cancels-release",
                  0 <= cancel < complete
                  and b"event=title-settle-cancelled" in revalidate[:complete])
            check(results, f"{image_name}-settle-event-order",
                  guard.find(b"event=title-settle-begin") < settle
                  < guard.find(b"event=title-settle-complete") < release)

            # V14 is presentation-only. It must not introduce routing, package,
            # storage, vibration, or destructive behavior into the changed guard.
            check(results, f"{image_name}-no-new-activity-or-package-mutation",
                  guard.count(b"am start") == v13_guard.count(b"am start")
                  and guard.count(b"pm enable") == v13_guard.count(b"pm enable")
                  and guard.count(b"pm disable") == v13_guard.count(b"pm disable")
                  and guard.count(b"am force-stop") == v13_guard.count(b"am force-stop")
                  and guard.count(b"pm clear") == v13_guard.count(b"pm clear"))
            check(results, f"{image_name}-no-new-destructive-or-storage-actions", all(
                guard.count(token) == v13_guard.count(token)
                for token in (b"rm -rf", b"mkfs", b"format", b"/Music", b"/music",
                              b"mount ", b"umount", b"vibrator/enable")
            ))

    # The exact pinned guard plus the exact builder reconstruction proves that
    # identity/header and authenticated-settle replacement are the only source edits.
    subprocess.run(["sh", "-n", str(BUILD.GUARD_AUDIT)], check=True)
    check(results, "guard-shell-syntax", True)

    writer_manifest = json.loads(BUILD.WRITER_MANIFEST.read_text())
    check(results, "writer-manifest-bound",
          writer_manifest["output"]["sha256"] == V14_PACKAGE_SHA256
          and writer_manifest["output"]["sha256"] == BUILD.file_hash(BUILD.OUT))
    check(results, "writer-member-count",
          writer_manifest["output"]["member_count"] == len(package_members) + 2)
    check(results, "writer-inventory-exact", [
        item["name"] for item in writer_manifest["members"]
    ] == list(package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")))
    report = json.loads(BUILD.REPORT.read_text())
    check(results, "build-report-test-only",
          report["status"] == "TEST_ONLY_NOT_FOR_PUBLICATION"
          and report["publication_authorized"] is False
          and report["device_accessed"] is False
          and report["physical_tested"] is False)
    check(results, "build-report-hashes-bound",
          report["sha256"] == V14_PACKAGE_SHA256
          and report["writer_manifest_sha256"] == V14_WRITER_MANIFEST_SHA256
          and report["guard_sha256"] == V14_GUARD_SHA256)

    failed = [result["name"] for result in results if not result["passed"]]
    output = {
        "passed": len(results) - len(failed),
        "total": len(results),
        "failed": failed,
        "results": results,
    }
    print(json.dumps(output, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
