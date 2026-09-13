#!/usr/bin/env python3
"""Offline integrity and Stock-overlay quiescence gates for Beta V2.5 V15."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v15_overlay_quiesce.py"
SPEC = importlib.util.spec_from_file_location("v15_candidate", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)

V15_PACKAGE_SHA256 = "80c72963892a4cb747b648554ccd3cd4fc3bc7ff93bae7cb32a6b554c605cdfc"
V15_WRITER_MANIFEST_SHA256 = "ed4d0a76358c6476e764217b93520ab45a63389d22097e16f46db246a8f73d7e"
V15_GUARD_SHA256 = "1eae743198ea1ba9417c051c2d7cda25aa0f7c036d76e340fad987bd429ce3c7"


def check(results: list[dict[str, object]], name: str, condition: bool) -> None:
    results.append({"name": name, "passed": bool(condition)})


def main() -> None:
    results: list[dict[str, object]] = []
    tools = BUILD.V14.V13.V12.V7.V6.V5.V4.V3
    package_members = BUILD.V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS

    check(results, "v14-base-hash-pinned",
          BUILD.file_hash(BUILD.V14_PACKAGE) == BUILD.V14_PACKAGE_SHA256)
    check(results, "v15-package-hash-pinned",
          BUILD.file_hash(BUILD.OUT) == V15_PACKAGE_SHA256)
    check(results, "v15-writer-manifest-hash-pinned",
          BUILD.file_hash(BUILD.WRITER_MANIFEST) == V15_WRITER_MANIFEST_SHA256)
    check(results, "v15-guard-hash-pinned",
          BUILD.file_hash(BUILD.GUARD_AUDIT) == V15_GUARD_SHA256)

    with zipfile.ZipFile(BUILD.OUT) as archive, \
            zipfile.ZipFile(BUILD.V14_PACKAGE) as base:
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
        check(results, "publication-blocked", manifest["publication_authorized"] is False)
        check(results, "v15-build-identity",
              manifest["build_identity"]["build_id"] == BUILD.BUILD_ID)
        check(results, "official-stock-320-foundation",
              manifest["system"]["base"] == "official FM Stock 3.2.0 raw system")
        check(results, "exact-beta-v2-rockbox-apk",
              manifest["system"]["rockbox_apk_sha256"]
              == BUILD.V14.V13.V12.V7.V6.V5.V4.V3.V2.ACCEPTED_APK_SHA256)
        check(results, "state-preserving-policy",
              manifest["whole_user_erase"] is False and manifest["format_all"] is False)
        correction = manifest["v15_overlay_quiesce_correction"]
        check(results, "manifest-evidence-bound", correction["v14_boot_id"]
              == "8f1e0ca8-decb-423c-8c41-ebebf7a39017")
        check(results, "manifest-no-component-or-stock-route-mutation",
              correction["component_state_mutation"] is False
              and correction["stock_route_mutation"] is False)

        sums: dict[str, str] = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check(results, "checksum-coverage", set(sums) == set(package_members))
        check(results, "checksum-values", all(
            BUILD.digest(archive.read(name)) == value for name, value in sums.items()))

        guard_audit = BUILD.GUARD_AUDIT.read_bytes()
        expected_guard = BUILD.v15_guard()
        v14_guard = BUILD.V14.v14_guard()
        route_path = "sbin/y2v36route.sh"
        guard_path = "sbin/y2v40routeguard.sh"
        check(results, "generated-guard-exact-and-pinned",
              guard_audit == expected_guard
              and BUILD.digest(guard_audit) == V15_GUARD_SHA256)
        check(results, "guard-changed-from-v14", guard_audit != v14_guard)

        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = tools.ramdisk(archive.read(image_name))
            base_parts, base_header, base_entries = tools.ramdisk(base.read(image_name))
            current_entries = {entry["name"]: entry for entry in entries}
            base_entries_by_name = {entry["name"]: entry for entry in base_entries}
            delta = sorted(name for name in set(current_entries) | set(base_entries_by_name)
                           if current_entries.get(name) != base_entries_by_name.get(name))
            check(results, f"{image_name}-ramdisk-delta-guard-only", delta == [guard_path])
            check(results, f"{image_name}-kernel-unchanged",
                  parts["kernel"] == base_parts["kernel"])
            check(results, f"{image_name}-second-dt-unchanged",
                  parts["second"] == base_parts["second"]
                  and parts["dt"] == base_parts["dt"])
            check(results, f"{image_name}-wrapper-unchanged",
                  header[:4] == base_header[:4] and header[8:] == base_header[8:])

            route = current_entries[route_path]["data"]
            guard = current_entries[guard_path]["data"]
            check(results, f"{image_name}-v14-route-byte-identical",
                  route == base_entries_by_name[route_path]["data"])
            check(results, f"{image_name}-embedded-guard-exact",
                  guard == guard_audit and BUILD.digest(guard) == V15_GUARD_SHA256)
            check(results, f"{image_name}-rockbox-route-only-suppression",
                  guard.find(b'if [ "$RELEASE" = "rockbox-complete-final-title-direct-record" ]; then')
                  < guard.find(b'if ! suppress_hidden_stock_before_reveal; then')
                  < guard.find(b'setprop "$TITLE_PROPERTY" 1'))
            check(results, f"{image_name}-no-package-force-stop",
                  b'am force-stop "$STOCK_PACKAGE"' not in guard
                  and b"set-stopped-state" not in guard)
            check(results, f"{image_name}-one-exact-pid-kill-site",
                  guard.count(b'kill -9 "$PID"') == 1
                  and b'"$STOCK_PACKAGE"|"$STOCK_PACKAGE":*' in guard)
            check(results, f"{image_name}-two-absent-check-gate",
                  b'[ "$SUPPRESS_STABLE" -ge 2 ]' in guard)
            check(results, f"{image_name}-bounded-eight-attempts",
                  guard.count(b'SUPPRESS_ATTEMPT=0') == 1
                  and guard.count(b'[ "$SUPPRESS_ATTEMPT" -lt 8 ]') == 2
                  and b'SUPPRESS_EXHAUSTED=1' in guard
                  and b'[ "$SUPPRESS_EXHAUSTED" -eq 0 ] || return 1' in guard)
            check(results, f"{image_name}-pre-kill-authority-gate",
                  guard.count(b"suppression_authority_valid") >= 3
                  and guard.find(b"if suppression_authority_valid; then")
                  < guard.find(b'kill -9 "$PID"'))
            check(results, f"{image_name}-current-boot-ack",
                  b'setprop "$STOCK_SUPPRESSED_PROPERTY" "$BOOT_ID"' in guard
                  and b'[ "$(getprop "$STOCK_SUPPRESSED_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ]' in guard)
            check(results, f"{image_name}-authority-revalidated", all(token in guard for token in (
                b'[ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ]',
                b'[ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" != "rockbox" ]',
                b'[ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ]',
                b'|| stock_process_running', b'|| ! read_title_ready; then',
            )))
            check(results, f"{image_name}-no-ineffective-usleep",
                  b"usleep" not in guard)
            check(results, f"{image_name}-no-new-component-mutation",
                  guard.count(b"pm enable") == v14_guard.count(b"pm enable")
                  and guard.count(b"pm disable") == v14_guard.count(b"pm disable"))
            check(results, f"{image_name}-no-data-or-storage-destruction", all(
                token not in guard for token in (
                    b"pm clear", b"rm -rf", b"mkfs", b"format ", b"/Music", b"/music",
                    b"mount ", b"umount",
                )))

    subprocess.run(["sh", "-n", str(BUILD.GUARD_AUDIT)], check=True)
    check(results, "guard-shell-syntax", True)
    writer_manifest = json.loads(BUILD.WRITER_MANIFEST.read_text())
    check(results, "writer-manifest-bound",
          writer_manifest["output"]["sha256"] == V15_PACKAGE_SHA256
          and writer_manifest["output"]["sha256"] == BUILD.file_hash(BUILD.OUT))
    check(results, "writer-member-count",
          writer_manifest["output"]["member_count"] == len(package_members) + 2)
    report = json.loads(BUILD.REPORT.read_text())
    check(results, "build-report-test-only",
          report["status"] == "TEST_ONLY_NOT_FOR_PUBLICATION"
          and report["publication_authorized"] is False
          and report["device_accessed"] is False
          and report["physical_tested"] is False)
    check(results, "build-report-hashes-bound",
          report["sha256"] == V15_PACKAGE_SHA256
          and report["writer_manifest_sha256"] == V15_WRITER_MANIFEST_SHA256
          and report["guard_sha256"] == V15_GUARD_SHA256)

    failed = [result["name"] for result in results if not result["passed"]]
    output = {"passed": len(results) - len(failed), "total": len(results),
              "failed": failed, "results": results}
    print(json.dumps(output, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
