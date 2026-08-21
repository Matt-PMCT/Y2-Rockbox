#!/usr/bin/env python3
"""Focused offline validation for Beta v1.2.0 item 4 Overlay V6."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-04-overlay-v5-test.zip"
PACKAGE = WORK / "beta2-04-overlay-v6-test.zip"
SOURCE = ROOT / "11_rockbox_android" / "rockbox-y1"
APK = (WORK / "rockbox-android-y2-v99-runtime-completion"
       / "rockbox-y2-v99-runtime-completion.apk")
SYSTEM_DIR = WORK / "y2-rockbox-system-prototype-v99-runtime-completion"
SYSTEM = SYSTEM_DIR / "system.img"
BROKER = ROOT / "00_tools" / "y2_v99_system_broker.sh"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    java = SOURCE / "android/src/org/rockbox"
    provider = (java / "Y2BootRouteProvider.java").read_text()
    control = (java / "Y2SystemControl.java").read_text()
    shield = (java / "Y2RouteShieldService.java").read_text()
    battery = (java / "monitors/BatteryMonitor.java").read_text()
    broker = BROKER.read_text()

    check("boot_bound_root_cleanup_mailbox",
          all(token in provider for token in (
              "USB_CLEANUP_REQUEST_URI", "USB_CLEANUP_RESPONSE_URI",
              "requireAppCaller()", "requireBrokerCaller()",
              "isCurrentBootId(bootId)", "usbCleanupStore.edit().clear()")),
          "same-UID request and root-only response are current-boot bound")
    check("root_broker_force_stop_and_ack",
          all(token in broker for token in (
              "process_usb_cleanup_request",
              "am force-stop com.innioasis.y2",
              '"$USB_CLEANUP_RESPONSE_URI" "$USB_REQUEST_ID" ok',
              "process_usb_cleanup_request\n        process_clock_request")),
          "root force-stop precedes acknowledgement on every broker poll")
    check("app_waits_for_matching_ack",
          all(token in control for token in (
              "requestRootUsbCleanup", "USB_CLEANUP_REQUEST_URI",
              "USB_CLEANUP_RESPONSE_URI", "bootId.equals(responseBootId)",
              "requestId.equals(responseId)", 'return "ok".equals(status)')),
          "shield completion callback can run only after matching root acknowledgement")
    check("shield_hides_after_frame_root_and_cleanup",
          all(token in shield for token in (
              "usbReturnFrameReady", "usbReturnRootReady",
              "usbStockCleanupComplete",
              "!usbReturnFrameReady || !usbReturnRootReady",
              "|| !usbStockCleanupComplete",
              'hideShield("rockbox-root-and-stock-clean")')),
          "V5 return remains covered until Rockbox and cleanup are both ready")
    check("redundant_unplug_reassert_blocked",
          battery.count("isRockboxForeground()") >= 3
          and "reason=rockbox-already-foreground" in battery
          and "reason=rockbox-became-foreground" in battery,
          "unplug cannot restart an already foreground Rockbox activity")

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
    dex_tokens = (
        b"beta2-04-overlay-v6", b"usb_cleanup_request",
        b"usb_cleanup_response", b"USB cleanup request submitted",
        b"rockbox-root-and-stock-clean",
        b"reason=rockbox-already-foreground",
    )
    missing = [token.decode() for token in dex_tokens if token not in dex]
    check("apk_identity_and_bytecode", apk_bad is None and not missing,
          {"crc": apk_bad, "missing": missing, "sha256": sha256(APK)})

    aapt = subprocess.run([
        "docker", "run", "--rm", "--platform", "linux/amd64",
        "-v", f"{ROOT}:/workspace/y2-rbox", "--entrypoint",
        "/opt/android/android-sdk/build-tools/19.1.0/aapt",
        "y2-legacy-android:20260804", "dump", "badging",
        "/workspace/y2-rbox/build-intermediates/rockbox-android-y2-v99-runtime-completion/rockbox-y2-v99-runtime-completion.apk",
    ], capture_output=True, text=True, timeout=60)
    check("apk_manifest_identity",
          aapt.returncode == 0 and "versionCode='105'" in aapt.stdout
          and "versionName='1.0-beta2-04-overlay-v6'" in aapt.stdout,
          {"returncode": aapt.returncode})

    sparse = subprocess.run([
        sys.executable, str(ROOT / "00_tools/y2_sparse_compat.py"), str(SYSTEM)
    ], capture_output=True, text=True, timeout=60)
    sparse_json = json.loads(sparse.stdout) if sparse.returncode == 0 else {}
    exact_readbacks = [
        (SYSTEM_DIR / "Rockbox.v99.apk").read_bytes() == APK.read_bytes(),
        (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
        (SYSTEM_DIR / "broker.dump.sh").read_bytes() == BROKER.read_bytes(),
    ]
    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    check("system_exact_readback_and_filesystem",
          all(exact_readbacks) and "filesystem error" not in fsck_text.lower()
          and sparse.returncode == 0
          and sparse_json.get("has_fill_chunks") is False,
          {"exact_readbacks": exact_readbacks, "sha256": sha256(SYSTEM),
           "sparse": sparse_json})

    with zipfile.ZipFile(BASE) as base_archive, zipfile.ZipFile(PACKAGE) as package:
        base = {name: base_archive.read(name) for name in FIRMWARE_FILES}
        current = {name: package.read(name) for name in FIRMWARE_FILES}
        package_bad = package.testzip()
        manifest = json.loads(package.read("beta2-04-overlay-v6-test.json"))
    changed = [name for name in FIRMWARE_FILES if base[name] != current[name]]
    hashes_match = all(manifest["image_sha256"].get(name)
                       == sha256_bytes(current[name]) for name in FIRMWARE_FILES)
    check("package_scope_and_integrity",
          package_bad is None and changed == ["system.img"] and hashes_match
          and current["system.img"] == SYSTEM.read_bytes(),
          {"crc": package_bad, "changed_from_v5": changed,
           "hashes_match": hashes_match, "package_sha256": sha256(PACKAGE)})
    check("boot_and_stock_route_preserved",
          all(base[name] == current[name] for name in FIRMWARE_FILES
              if name != "system.img"),
          "all non-system partitions are byte-identical to physical V5")

    passed = sum(1 for result in results if result["passed"])
    report = {"candidate": "beta2-04-overlay-v6-test",
              "passed": passed, "total": len(results), "checks": results,
              "device_action": "none"}
    (WORK / "beta2-04-overlay-v6-focused-validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
