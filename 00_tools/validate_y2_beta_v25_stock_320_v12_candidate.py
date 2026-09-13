#!/usr/bin/env python3
"""Offline integrity, safety, and V11-regression checks for V12."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v12_candidate.py"
SPEC = importlib.util.spec_from_file_location("v12_candidate", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)


def check(results: list[dict[str, object]], name: str, condition: bool) -> None:
    results.append({"name": name, "passed": bool(condition)})


def main() -> None:
    results: list[dict[str, object]] = []
    package_members = BUILD.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    with zipfile.ZipFile(BUILD.OUT) as archive, zipfile.ZipFile(BUILD.V7_PACKAGE) as base:
        check(results, "zip-crc", archive.testzip() is None)
        check(results, "inventory-exact", archive.namelist() == list(
            package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
        ))
        changed = [name for name in package_members
                   if archive.read(name) != base.read(name)]
        check(results, "payload-delta-boot-recovery-only",
              changed == ["boot.img", "recovery.img"])
        check(results, "no-full-install-payloads", all(name not in archive.namelist()
              for name in ("MBR", "EBR1", "EBR2", "cache.img", "userdata.img", "secro.img")))
        scatter = archive.read("MT6582_Android_scatter.txt")
        check(results, "five-target-scatter", all(token in scatter for token in (
            b"partition_name: UBOOT", b"partition_name: BOOTIMG",
            b"partition_name: RECOVERY", b"partition_name: LOGO",
            b"partition_name: ANDROID",
        )))
        check(results, "no-format-policy",
              b"FormatAll" not in scatter and b"format-download" not in scatter)

        manifest = json.loads(archive.read("UPDATE-MANIFEST.json"))
        check(results, "test-only-status",
              manifest["status"] == "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION")
        check(results, "publication-blocked", manifest["publication_authorized"] is False)
        check(results, "official-stock-320-foundation",
              manifest["system"]["base"] == "official FM Stock 3.2.0 raw system")
        check(results, "exact-beta-v2-rockbox-apk",
              manifest["system"]["rockbox_apk_sha256"] == BUILD.V7.V6.V5.V4.V3.V2.ACCEPTED_APK_SHA256)
        check(results, "state-preserving-policy",
              manifest["whole_user_erase"] is False and manifest["format_all"] is False)

        sums = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check(results, "checksum-coverage", set(sums) == set(package_members))
        check(results, "checksum-values", all(
            BUILD.digest(archive.read(name)) == value for name, value in sums.items()))

        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = BUILD.V7.V6.V5.V4.V3.ramdisk(archive.read(image_name))
            base_parts, base_header, base_entries = BUILD.V7.V6.V5.V4.V3.ramdisk(base.read(image_name))
            current = {entry["name"]: entry for entry in entries}
            previous = {entry["name"]: entry for entry in base_entries}
            delta = sorted(name for name in set(current) | set(previous)
                           if current.get(name) != previous.get(name))
            check(results, f"{image_name}-ramdisk-delta-exact", delta == [
                "sbin/y2v36route.sh", "sbin/y2v40routeguard.sh"
            ])
            check(results, f"{image_name}-kernel-unchanged",
                  parts["kernel"] == base_parts["kernel"])
            check(results, f"{image_name}-wrapper-unchanged",
                  header[:4] == base_header[:4] and header[8:] == base_header[8:])
            route = current["sbin/y2v36route.sh"]["data"]
            guard = current["sbin/y2v40routeguard.sh"]["data"]
            check(results, f"{image_name}-route-source-exact",
                  route == BUILD.ROUTE_SOURCE.read_bytes())
            check(results, f"{image_name}-guard-source-exact",
                  guard == BUILD.GUARD_SOURCE.read_bytes())
            check(results, f"{image_name}-native-framework-readiness",
                  b"service check package" in route
                  and b"service check activity" in route
                  and b"pm path" not in route
                  and route.find(b"dispatch_route initial") < route.find(b"getprop sys.boot_completed"))
            check(results, f"{image_name}-independent-service-predicates",
                  b'case "$PACKAGE_SERVICE" in *"package: found"*) PACKAGE_FOUND=1' in route
                  and b'case "$ACTIVITY_SERVICE" in *"activity: found"*) ACTIVITY_FOUND=1' in route
                  and b'"$PACKAGE_FOUND" -eq 1 ] && [ "$ACTIVITY_FOUND" -eq 1' in route
                  and b'case "$PACKAGE_SERVICE:$ACTIVITY_SERVICE"' not in route)

            # V11 disabled and force-stopped the Stock package on Rockbox and
            # settings routes. That prevented real Android boot completion,
            # which in turn broke display timeout and USB mass storage.
            check(results, f"{image_name}-no-stock-disable-on-rbox-settings",
                  b'pm disable "$STOCK_' not in route)
            check(results, f"{image_name}-no-stock-force-stop-on-rbox-settings",
                  b'am force-stop "$STOCK_PACKAGE"' not in route
                  and b'am force-stop com.innioasis.y2' not in route)

            # A device that ran V11 may retain its isolation marker and five
            # disabled Stock components. V12 must repair that state before it
            # dispatches a route, then remove the marker.
            marker_check = route.find(b'[ -r "$STOCK_ISOLATION_MARKER" ]')
            marker_remove = route.find(b'rm -f "$STOCK_ISOLATION_MARKER"')
            initial_dispatch = route.find(b"dispatch_route initial")
            check(results, f"{image_name}-v11-marker-recovery-gated",
                  marker_check >= 0 and marker_remove > marker_check
                  and initial_dispatch > marker_remove)
            check(results, f"{image_name}-v11-five-component-recovery", all(
                  route.count(token) == 1 for token in (
                      b'pm enable "$STOCK_BOOT"', b'pm enable "$STOCK_SD"',
                      b'pm enable "$STOCK_PLAY"', b'pm enable "$STOCK_HOME"',
                      b'pm enable "$STOCK_MAIN"',
                  )))

            # Supervision must remain alive until the real framework publishes
            # sys.boot_completed=1. Only one post-completion route reassert is
            # permitted, and no pre-completion final reassert may exist.
            boot_probe = route.find(b'getprop sys.boot_completed')
            reassert = route.find(b'dispatch_route final-framework-reassert')
            check(results, f"{image_name}-real-boot-completion-observed",
                  boot_probe >= 0
                  and b'boot_completed=observed' in route
                  and reassert > boot_probe)
            check(results, f"{image_name}-at-most-one-post-completion-reassert",
                  route.count(b'dispatch_route final-framework-reassert') == 1
                  and b'REASSERTED" -eq 0' in route
                  and b'getprop sys.boot_completed' in route[:reassert])

            # A current-boot, protocol-v3 title record is the presentation
            # proof. Once authenticated, release immediately; V11's extra
            # one-second pause let Rockbox advance past the title surface.
            authenticated = guard.find(b'if [ "$RELEASE" = "rockbox-complete-final-title-direct-record" ]')
            release_block = guard.find(b'if [ -n "$RELEASE" ]', authenticated)
            auth_block = guard[authenticated:release_block]
            check(results, f"{image_name}-current-boot-authenticated-title",
                  b'<string name="protocol_version">3</string>' in guard
                  and b'<string name="boot_id">' in guard
                  and b'event=title-authenticated' in auth_block)
            check(results, f"{image_name}-authenticated-title-immediate-release",
                  authenticated >= 0 and release_block > authenticated
                  and b"pause_one_second" not in auth_block
                  and b"SurfaceFlinger one bounded beat" not in guard)
            check(results, f"{image_name}-no-blind-presentation-release",
                  b"current-boot-dispatch-hard-bound" not in guard
                  and b"rockbox-proven-foreground-fallback" in guard
                  and b"mResumedActivity" in guard)
            check(results, f"{image_name}-internal-log-export",
                  b"/storage/sdcard0" in route and b"/storage/sdcard0" in guard
                  and b'route_${BOOT_ID}.txt' in route
                  and b'presentation_${BOOT_ID}.txt' in guard)
            check(results, f"{image_name}-no-user-media-delete", all(token not in route + guard
                  for token in (b"rm -rf", b"/Music", b"/music", b"format")))

            for rc_name, service in BUILD.V7.RC_SERVICES[image_name].items():
                rc = current[rc_name]["data"].decode("utf-8")
                start = rc.index(f"service {service} /system/bin/sh /sbin/y2v36route.sh")
                block = rc[start:rc.index("\n\n", start)]
                check(results, f"{image_name}-{service}-core-lifecycle",
                      "    class core\n" in block and "    disabled\n" in block
                      and "    oneshot\n" in block)

    subprocess.run(["sh", "-n", str(BUILD.ROUTE_SOURCE)], check=True)
    subprocess.run(["sh", "-n", str(BUILD.GUARD_SOURCE)], check=True)
    check(results, "shell-syntax", True)
    check(results, "base-hash-pinned",
          BUILD.file_hash(BUILD.V7_PACKAGE) == BUILD.V7_PACKAGE_SHA256)
    writer_manifest = json.loads(BUILD.WRITER_MANIFEST.read_text())
    check(results, "writer-manifest-bound",
          writer_manifest["output"]["sha256"] == BUILD.file_hash(BUILD.OUT))

    failed = [result["name"] for result in results if not result["passed"]]
    report = {"passed": len(results) - len(failed), "total": len(results),
              "failed": failed, "results": results}
    print(json.dumps(report, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
