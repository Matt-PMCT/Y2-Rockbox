#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 V18."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v18_route_handoff_repair.py"
SPEC = importlib.util.spec_from_file_location("v18_candidate", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)

PACKAGE_SHA256 = "8ff86514b8ea12c76c6cc5d42ef7ce51e83c0e859a375905c5780d9304591af1"
WRITER_MANIFEST_SHA256 = "bddc0aedd5d8fa28e526e0953014b9505689830ddb222f56b2808c077c3cfbdb"
ROUTE_SHA256 = "1e48646a41b18ee1321b2e5650894306c276856ce6c332b28dc40388d04fb3fd"
GUARD_SHA256 = "688c8d4fc9249b14b2b85fa669b5d3f74d37f64d9fafa058b420cb970774f8b8"


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, condition: bool) -> None:
        results.append({"name": name, "passed": bool(condition)})

    tools = BUILD.V17.V15.V14.V13.V12.V7.V6.V5.V4.V3
    package_members = BUILD.V17.V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    check("v17-base-pinned", file_hash(BUILD.V17_PACKAGE) == BUILD.V17_PACKAGE_SHA256)
    check("v18-package-pinned", file_hash(BUILD.OUT) == PACKAGE_SHA256)
    check("writer-manifest-pinned", file_hash(BUILD.WRITER_MANIFEST) == WRITER_MANIFEST_SHA256)
    check("route-and-guard-pinned", file_hash(BUILD.ROUTE_AUDIT) == ROUTE_SHA256
          and file_hash(BUILD.GUARD_AUDIT) == GUARD_SHA256)
    check("route-shell-syntax", subprocess.run(["sh", "-n", str(BUILD.ROUTE_AUDIT)]).returncode == 0)
    check("guard-shell-syntax", subprocess.run(["sh", "-n", str(BUILD.GUARD_AUDIT)]).returncode == 0)

    with zipfile.ZipFile(BUILD.OUT) as archive, zipfile.ZipFile(BUILD.V17_PACKAGE) as base:
        check("zip-crc", archive.testzip() is None)
        check("inventory-exact", archive.namelist() == list(package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")))
        changed = [name for name in package_members if archive.read(name) != base.read(name)]
        check("payload-delta-exact", changed == ["boot.img", "recovery.img"])
        check("stock-320-system-byte-identical", archive.read("system.img") == base.read("system.img"))
        check("early-payloads-unchanged", all(archive.read(name) == base.read(name)
              for name in ("lk.bin", "logo.bin", "MT6582_Android_scatter.txt")))
        check("no-recovery-class-images", all(name not in archive.namelist() for name in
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
        check("test-only-publication-blocked", manifest["status"] == "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
              and manifest["publication_authorized"] is False)
        check("build-identity", manifest["build_identity"]["build_id"] == BUILD.BUILD_ID)
        check("stock-320-foundation", manifest["system"]["base"] == "official FM Stock 3.2.0 raw system")
        check("state-preserving", manifest["whole_user_erase"] is False and manifest["format_all"] is False)
        correction = manifest["v18_route_handoff_correction"]
        check("bounded-durable-handoff-claim", correction["system_partition_changed"] is False
              and correction["component_state_mutation"] is False
              and correction["userdata_or_media_mutation"] is False)
        sums = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check("checksum-coverage", set(sums) == set(package_members))
        check("checksum-values", all(BUILD.digest(archive.read(name)) == value for name, value in sums.items()))

        route_expected = BUILD.ROUTE_AUDIT.read_bytes()
        guard_expected = BUILD.GUARD_AUDIT.read_bytes()
        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = tools.ramdisk(archive.read(image_name))
            base_parts, base_header, base_entries = tools.ramdisk(base.read(image_name))
            current_map = {entry["name"]: entry for entry in entries}
            base_map = {entry["name"]: entry for entry in base_entries}
            delta = sorted(name for name in set(current_map) | set(base_map) if current_map.get(name) != base_map.get(name))
            check(f"{image_name}-ramdisk-delta-exact", delta == ["sbin/y2v36route.sh", "sbin/y2v40routeguard.sh"])
            check(f"{image_name}-non-ramdisk-unchanged", parts["kernel"] == base_parts["kernel"]
                  and parts["second"] == base_parts["second"] and parts["dt"] == base_parts["dt"]
                  and header[:4] == base_header[:4] and header[8:] == base_header[8:])
            route = current_map["sbin/y2v36route.sh"]["data"]
            guard = current_map["sbin/y2v40routeguard.sh"]["data"]
            check(f"{image_name}-scripts-exact", route == route_expected and guard == guard_expected)
            check(f"{image_name}-publish-before-dispatch", route.find(b"EFFECTIVE_ROUTE_PUBLISHED=0")
                  < route.find(b"FRAMEWORK_READY=0") < route.find(b"dispatch_route()"))
            check(f"{image_name}-bounded-set-get-verification", b'[ "$EFFECTIVE_ROUTE_ATTEMPT" -lt 30 ]' in route
                  and b'OBSERVED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY"' in route
                  and b'[ "$OBSERVED_ROUTE" = "$ROUTE" ]' in route
                  and b"effective-route-publication-timeout" in route)
            check(f"{image_name}-current-boot-file-fallback", all(token in guard for token in
                  (b'ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"',
                   b'FILE_PHYSICAL=$(read_kv "$ROUTE_FILE" physical_route)',
                   b'FILE_ROUTE=$(read_kv "$ROUTE_FILE" route)',
                   b'FILE_BOOT_ID=$(read_kv "$ROUTE_FILE" boot_id)',
                   b'[ "$FILE_BOOT_ID" != "$BOOT_ID" ]',
                   b'[ "$FILE_PHYSICAL" != "$PHYSICAL_ROUTE" ]')))
            check(f"{image_name}-fallback-heals-property", b'setprop "$EFFECTIVE_ROUTE_PROPERTY" "$RESOLVED_ROUTE"' in guard
                  and b'HEALED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY"' in guard)
            check(f"{image_name}-strict-title-authority-retained", all(token in guard for token in
                  (b'[ "$(getprop "$DISPATCH_PROPERTY"', b"read_title_ready",
                   b"stock_process_running", b"pre-reveal-revalidation-passed")))
            check(f"{image_name}-v17-overlay-bounds-retained", b'[ "$SUPPRESS_STABLE" -ge 2 ]' in guard
                  and b'[ "$SUPPRESS_ATTEMPT" -lt 8 ] && sleep 0.5' in guard)

    failed = [item["name"] for item in results if not item["passed"]]
    output = {"passed": len(results) - len(failed), "total": len(results), "failed": failed, "results": results}
    print(json.dumps(output, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
