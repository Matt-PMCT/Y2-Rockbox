#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 V17."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILD_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v17_bounded_overlay_guard.py"
SPEC = importlib.util.spec_from_file_location("v17_candidate", BUILD_PATH)
BUILD = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILD)

PACKAGE_SHA256 = "b09addf481b2f4adc1f576b31e6fae627d33b9f05b7efa4ee3498b8c1c642531"
WRITER_MANIFEST_SHA256 = "43c5993ff805846b10f429b769c32b106aaf25f66ff783d3215ac01892a5dfaa"
ROUTE_GUARD_SHA256 = "7feec7750bde465558e9cbb1234ebd1253d62d8f34354cdc8d97c6fdd10595d5"
USB_GUARD_SHA256 = "e261dfbf31d90e8ae14f1f2e95786c3828fcd241649d8ce245892d39c4e3d261"
BROKER_SHA256 = "f1ab9ba43c6fbe2934e1b6ab2e7997a8fd0c201cbabe414bd94660afde3b0e48"
ANDROID_RAW_SHA256 = "2a8e20c16c6ca2be37c82a0b6fac96497bac8dda272a1b2a52358a87d18ddbf7"


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def tree_manifest(root: Path):
    result = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        base_path = Path(base)
        for name in sorted(dirs + files):
            path = base_path / name
            relative = path.relative_to(root).as_posix()
            mode = stat.S_IMODE(path.lstat().st_mode)
            if path.is_symlink():
                result[relative] = ("symlink", mode, os.readlink(path))
            elif path.is_file():
                result[relative] = ("file", mode, file_hash(path))
            else:
                result[relative] = ("directory", mode, "")
    return result


def main() -> None:
    results = []
    def check(name, condition):
        results.append({"name": name, "passed": bool(condition)})

    tools = BUILD.V15.V14.V13.V12.V7.V6.V5.V4.V3
    package_members = BUILD.V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    check("v15-base-pinned", BUILD.file_hash(BUILD.V15_PACKAGE) == BUILD.V15_PACKAGE_SHA256)
    check("v17-package-pinned", BUILD.file_hash(BUILD.OUT) == PACKAGE_SHA256)
    check("writer-manifest-pinned", BUILD.file_hash(BUILD.WRITER_MANIFEST) == WRITER_MANIFEST_SHA256)
    check("three-script-hashes-pinned", BUILD.file_hash(BUILD.ROUTE_GUARD_AUDIT) == ROUTE_GUARD_SHA256
          and BUILD.file_hash(BUILD.USB_GUARD_AUDIT) == USB_GUARD_SHA256
          and BUILD.file_hash(BUILD.BROKER_AUDIT) == BROKER_SHA256)

    with zipfile.ZipFile(BUILD.OUT) as archive, zipfile.ZipFile(BUILD.V15_PACKAGE) as base:
        check("zip-crc", archive.testzip() is None)
        check("inventory-exact", archive.namelist() == list(package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")))
        changed = [name for name in package_members if archive.read(name) != base.read(name)]
        check("payload-delta-exact", changed == ["boot.img", "recovery.img", "system.img"])
        check("early-payloads-unchanged", all(archive.read(name) == base.read(name) for name in ("lk.bin", "logo.bin", "MT6582_Android_scatter.txt")))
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
        check("android-hashes-current", manifest["system"]["sparse_sha256"] == BUILD.digest(archive.read("system.img"))
              and manifest["system"]["raw_sha256"] == ANDROID_RAW_SHA256)
        correction = manifest["v17_bounded_overlay_correction"]
        check("no-component-or-storage-mutation-claim", correction["component_state_mutation"] is False
              and correction["userdata_or_media_mutation"] is False)
        ack = manifest["safety_gate_acknowledgement"]
        check("safety-gate-acknowledged", ack["commit"] == "eb3af6da5f07e191971e7cd2e2046e0a205cebd5"
              and ack["sha256"] == "70ae0ba0f62e603d4324d9df2a271b2baf9b4263e2c2411436c361bcf742963b")

        sums = {}
        for line in archive.read("SHA256SUMS.txt").decode("ascii").splitlines():
            value, name = line.split("  ", 1)
            sums[name] = value
        check("checksum-coverage", set(sums) == set(package_members))
        check("checksum-values", all(BUILD.digest(archive.read(name)) == value for name, value in sums.items()))

        route_expected, usb_expected, broker_expected = BUILD.v17_route_guard(), BUILD.v17_usb_guard(), BUILD.BROKER_AUDIT.read_bytes()
        for image_name in ("boot.img", "recovery.img"):
            parts, header, entries = tools.ramdisk(archive.read(image_name))
            base_parts, base_header, base_entries = tools.ramdisk(base.read(image_name))
            current_map = {entry["name"]: entry for entry in entries}
            base_map = {entry["name"]: entry for entry in base_entries}
            delta = sorted(name for name in set(current_map) | set(base_map) if current_map.get(name) != base_map.get(name))
            check(f"{image_name}-ramdisk-delta-exact", delta == ["sbin/y2v39usbguard.sh", "sbin/y2v40routeguard.sh"])
            check(f"{image_name}-non-ramdisk-unchanged", parts["kernel"] == base_parts["kernel"]
                  and parts["second"] == base_parts["second"] and parts["dt"] == base_parts["dt"]
                  and header[:4] == base_header[:4] and header[8:] == base_header[8:])
            route, usb = current_map["sbin/y2v40routeguard.sh"]["data"], current_map["sbin/y2v39usbguard.sh"]["data"]
            check(f"{image_name}-guards-exact", route == route_expected and usb == usb_expected)
            check(f"{image_name}-title-two-half-second", b'[ "$SUPPRESS_STABLE" -ge 2 ]' in route
                  and b'[ "$SUPPRESS_ATTEMPT" -lt 8 ] && sleep 0.5' in route)
            check(f"{image_name}-usb-no-package-component-mutation", all(token not in usb for token in
                  (b"am force-stop", b"pm disable", b"pm enable", b"set-stopped-state", b"pm clear")))
            check(f"{image_name}-usb-exact-pid-revalidated", usb.count(b'kill -9 "$PID"') == 1
                  and b'PROC_CMDLINE=$(cat "/proc/$PID/cmdline"' in usb
                  and usb.find(b"if ! authority_valid; then") < usb.find(b'kill -9 "$PID"'))
            check(f"{image_name}-usb-complete-authority", all(token in usb for token in
                  (b"PHYSICAL_ROUTE_PROPERTY", b"/proc/sys/kernel/random/boot_id", b"sys.boot_completed",
                   b"DISPATCH_PROPERTY", b"SUPPRESSED_PROPERTY")))
            check(f"{image_name}-usb-quiescent-before-activity", usb.find(b'ABSENT_STABLE=0')
                  < usb.find(b'am start -n "$USB_ACTIVITY"') and b'am start -W' not in usb)
            check(f"{image_name}-usb-bounded-real-disconnect", b'MAX_KILLS_PER_SESSION=12' in usb
                  and b'DISCONNECT_REARM_POLLS=50' in usb and b'[ "$STATE" = "DISCONNECTED" ]' in usb)

        with tempfile.TemporaryDirectory(prefix="v17-validate-") as temp_name:
            temp = Path(temp_name)
            base_sparse, candidate_sparse = temp / "base.img", temp / "candidate.img"
            base_raw, candidate_raw = temp / "base.raw.img", temp / "candidate.raw.img"
            base_sparse.write_bytes(base.read("system.img"))
            candidate_sparse.write_bytes(archive.read("system.img"))
            base_tools = BUILD.V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE
            simg2img = base_tools.command("simg2img", "/opt/homebrew/bin/simg2img")
            debugfs = base_tools.command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
            e2fsck = base_tools.command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
            subprocess.run([simg2img, str(base_sparse), str(base_raw)], check=True)
            subprocess.run([simg2img, str(candidate_sparse), str(candidate_raw)], check=True)
            check("android-raw-hash", file_hash(candidate_raw) == ANDROID_RAW_SHA256)
            fsck = subprocess.run([e2fsck, "-fn", str(candidate_raw)], text=True, capture_output=True)
            check("android-fsck", fsck.returncode in (0, 1) and "Pass 5" in fsck.stdout)
            before_broker, after_broker = temp / "before-broker.sh", temp / "after-broker.sh"
            subprocess.run([debugfs, "-R", f"dump /etc/y2_boot_route_broker.sh {before_broker}", str(base_raw)], check=True, capture_output=True)
            subprocess.run([debugfs, "-R", f"dump /etc/y2_boot_route_broker.sh {after_broker}", str(candidate_raw)], check=True, capture_output=True)
            check("broker-preimage-pinned", file_hash(before_broker) == BUILD.BROKER_PREIMAGE_SHA256)
            check("broker-embedded-exact", after_broker.read_bytes() == broker_expected and file_hash(after_broker) == BROKER_SHA256)
            check("broker-no-package-force-stop", b"am force-stop com.innioasis.y2" not in broker_expected)
            check("broker-exact-pid-current-boot", broker_expected.count(b'kill -9 "$PID"') == 1
                  and b'PROC_CMDLINE=$(cat "/proc/$PID/cmdline"' in broker_expected
                  and b'y2.v25.stock_suppressed' in broker_expected)
            base_tree, candidate_tree = temp / "base-tree", temp / "candidate-tree"
            base_tree.mkdir(); candidate_tree.mkdir()
            subprocess.run([debugfs, "-R", "rdump / base-tree", str(base_raw)], cwd=temp, check=True, capture_output=True)
            subprocess.run([debugfs, "-R", "rdump / candidate-tree", str(candidate_raw)], cwd=temp, check=True, capture_output=True)
            before_manifest, after_manifest = tree_manifest(base_tree), tree_manifest(candidate_tree)
            logical_delta = sorted(name for name in set(before_manifest) | set(after_manifest)
                                   if before_manifest.get(name) != after_manifest.get(name))
            check("system-logical-delta-broker-only", logical_delta == ["etc/y2_boot_route_broker.sh"])

    for script in (BUILD.ROUTE_GUARD_AUDIT, BUILD.USB_GUARD_AUDIT, BUILD.BROKER_AUDIT):
        subprocess.run(["sh", "-n", str(script)], check=True)
    check("shell-syntax-all", True)
    writer = json.loads(BUILD.WRITER_MANIFEST.read_text())
    check("writer-bound", writer["output"]["sha256"] == PACKAGE_SHA256
          and writer["output"]["member_count"] == len(package_members) + 2)
    failed = [item["name"] for item in results if not item["passed"]]
    output = {"passed": len(results) - len(failed), "total": len(results), "failed": failed, "results": results}
    print(json.dumps(output, indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
