#!/usr/bin/env python3
"""Fail-closed offline validation for Beta V2.5 FM Stock 3.2.0 V8."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


V7 = load("fm_v7_validator", ROOT / "00_tools/validate_y2_beta_v25_fm_stock_v7.py")
BUILDER = load("fm_v8_builder", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v8.py")
BUILD_ID = "beta-v2.5-fm-stock-3.2.0-v8"
PACKAGE = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
EXPECTED_PACKAGE_SHA256 = "1C1BC384691D2BC8B4F910446738B7AD6D2A48EF1E77E06629C280C74CF342A2"

V7.BUILD_ID = BUILD_ID
V7.BASE.BUILD_ID = BUILD_ID
V7.BASE.BASE.BUILD_ID = BUILD_ID
V7.BASE.BASE.VALIDATOR.BUILD_ID = BUILD_ID
V7.BASE.BASE.VALIDATOR.PACKAGE = PACKAGE
V7.BASE.BASE.VALIDATOR.EXPECTED_PACKAGE_SHA256 = EXPECTED_PACKAGE_SHA256
V7.BASE.BASE.VALIDATOR.APK = (
    ROOT / f"build-intermediates/rockbox-android-y2-{BUILD_ID}/"
    f"rockbox-y2-{BUILD_ID}.apk")
V7.BASE.BASE.VALIDATOR.REPORT = ROOT / f"build-intermediates/{BUILD_ID}-offline-validation.json"
V7.BASE.BASE.VALIDATOR.builder = BUILDER.BASE


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def validate():
    report = V7.validate()
    with zipfile.ZipFile(PACKAGE) as archive, zipfile.ZipFile(BUILDER.BASE.BETA_V2) as beta:
        members = {name: archive.read(name) for name in archive.namelist()}
        if members["lk.bin"] != beta.read("lk.bin"):
            raise RuntimeError("V8 LK is not the accepted Beta V2 payload")
        if members["logo.bin"] != beta.read("logo.bin"):
            raise RuntimeError("V8 LOGO is not the accepted Beta V2 payload")
        scripts = {}
        kernels = {}
        for image in ("boot.img", "recovery.img"):
            parts, _header, entries = BUILDER.BASE.parse_ramdisk(members[image])
            entry_map = {entry["name"]: entry["data"] for entry in entries}
            scripts[image] = {
                name: entry_map[name] for name in (
                    "sbin/y2v39usbguard.sh", "sbin/y2v40routeguard.sh")}
            kernels[image] = parts["kernel"]
            fm_parts, _fm_header, _fm_entries = BUILDER.BASE.parse_ramdisk(
                (BUILDER.BASE.FM_STOCK / image).read_bytes())
            if kernels[image] != fm_parts["kernel"]:
                raise RuntimeError(f"{image} did not retain Stock 3.2.0 kernel")
        if scripts["boot.img"] != scripts["recovery.img"]:
            raise RuntimeError("V8 runtime guards differ between boot and recovery")

    broker = (ROOT / f"build-intermediates/{BUILD_ID}/system/payloads/"
              "y2_boot_route_broker-v25.sh").read_text("ascii")
    presentation = scripts["boot.img"]["sbin/y2v40routeguard.sh"].decode("ascii")
    usb = scripts["boot.img"]["sbin/y2v39usbguard.sh"].decode("ascii")
    for text, label in ((broker, "broker"), (presentation, "presentation guard")):
        for token in (
            'BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"',
            'BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"',
            'export BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE',
        ):
            if token not in text:
                raise RuntimeError(f"{label} lacks runtime token: {token}")
    for token in (
        "bounded_content() {", "CONTENT_TIMEOUT_TICKS=50",
        "return 124", 'kill -9 "$CONTENT_PID"', "export_fm_log() {",
        "y2_beta_v25_fm_v8_root_broker-$EXPECTED_BOOT_ID.txt",
    ):
        if token not in broker:
            raise RuntimeError(f"V8 broker contract absent: {token}")
    if '"$CONTENT" query' in broker or '"$CONTENT" insert' in broker \
            or '"$CONTENT" delete' in broker:
        raise RuntimeError("unbounded content client remains in V8 broker")
    for token in (
        "fm_session_allows_stock() {", '"$DATA_ROOT/fm-session-$BOOT_ID.txt"',
        '"$1" = "-rw-------"', '"$2" = "0"', '"$3" = "0"',
        '"$(read_kv "$FM_SESSION_FILE" boot_id)" = "$BOOT_ID"',
        '"$(read_kv "$FM_SESSION_FILE" component)" = "$FM_ACTIVITY"',
        '""|0|0*|*[!0-9]*) return 1', 'FM_AGE_UPPER_MS',
        '"$FM_AGE_UPPER_MS" -le 15000',
        'dumpsys activity activities', 'grep -F "mFocusedActivity:"',
        'grep -F " $FM_ACTIVITY "',
        "allow-authenticated-fm-session", 'am force-stop "$STOCK_PACKAGE"',
    ):
        if token not in usb:
            raise RuntimeError(f"V8 FM isolation token absent: {token}")
    with tempfile.TemporaryDirectory(prefix="y2-v8-shell-") as temp:
        paths = []
        for name, payload in (
            ("broker.sh", broker.encode("ascii")),
            ("presentation.sh", presentation.encode("ascii")),
            ("usb.sh", usb.encode("ascii")),
        ):
            path = Path(temp) / name
            path.write_bytes(payload)
            paths.append(path)
        for path in paths:
            result = subprocess.run(["sh", "-n", str(path)], capture_output=True,
                                    text=True)
            if result.returncode:
                raise RuntimeError(f"shell parse failed {path.name}: {result.stderr}")
    report["checks"].extend([
        "accepted Beta V2 LK and LOGO restored byte-exact",
        "official Stock 3.2.0 boot and recovery kernels retained byte-exact",
        "boot and recovery V8 runtime guards byte-identical",
        "init broker and presentation guard export exact Stock 3.2.0 Android runtime",
        "all broker content-provider clients bounded to five seconds",
        "root broker continuously exports FM evidence to mounted SD roots",
        "USB Stock suppression permits only current-boot exact-component FM session",
        "FM exception requires root-owned mode-0600 session and exact live FM activity",
        "launch-intent exception is capped at 15 seconds and suppression remains armed",
        "all three embedded Android 4.4 shell scripts parse",
    ])
    report["v8"] = {
        "package_sha256": sha(PACKAGE.read_bytes()),
        "lk_sha256": sha(members["lk.bin"]),
        "logo_sha256": sha(members["logo.bin"]),
        "broker_sha256": sha(broker.encode("ascii")),
        "usb_guard_sha256": sha(scripts["boot.img"]["sbin/y2v39usbguard.sh"]),
        "presentation_guard_sha256": sha(
            scripts["boot.img"]["sbin/y2v40routeguard.sh"]),
    }
    V7.BASE.BASE.VALIDATOR.REPORT.write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(validate(), indent=2))
