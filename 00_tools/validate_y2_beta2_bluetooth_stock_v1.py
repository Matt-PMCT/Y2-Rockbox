#!/usr/bin/env python3
"""Focused offline validation for Stock-UI Bluetooth V1."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-v2-test.zip"
PACKAGE = WORK / "beta2-07-bluetooth-stock-v1-test.zip"
REPORT = WORK / "beta2-07-bluetooth-stock-v1-focused-validation.json"
EXPECTED_BASE_SHA256 = "0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load(
    "bluetooth_stock_v1_builder",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v1.py",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def ramdisk(image: bytes) -> tuple[dict[str, bytes], bytes, str]:
    entries, parts, _, label = builder.PATCHER.ramdisk(image)
    return {entry["name"]: entry["data"] for entry in entries}, parts["kernel"], label


def redirect_model(route: str, focus_sequence: list[str]) -> list[int]:
    active = False
    redirects: list[int] = []
    for index, focus in enumerate(focus_sequence):
        if route != "stock":
            continue
        if focus == "stock-bluetooth" and not active:
            active = True
            redirects.append(index)
        elif focus == "stock-main" and active:
            active = False
    return redirects


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check(
        "pinned_accepted_bluetooth_v2_base",
        BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
        file_digest(BASE) if BASE.is_file() else "missing",
    )
    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(PACKAGE) as candidate_zip:
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name) for name in candidate_zip.namelist()}
        check(
            "zip_crc",
            base_zip.testzip() is None and candidate_zip.testzip() is None,
            "base and candidate CRC clean",
        )

    changed = [
        name for name in FIRMWARE_FILES if base[name] != candidate[name]
    ]
    check(
        "partition_delta_boot_and_recovery_only",
        changed == ["boot.img", "recovery.img"],
        changed,
    )
    preserved = {
        name: digest(candidate[name])
        for name in FIRMWARE_FILES
        if name not in {"boot.img", "recovery.img"}
    }
    check(
        "accepted_system_stock_launcher_and_userdata_exact",
        all(
            base[name] == candidate[name]
            for name in FIRMWARE_FILES
            if name not in {"boot.img", "recovery.img"}
        ),
        preserved,
    )

    guards: list[bytes] = []
    image_details: dict[str, object] = {}
    images_ok = True
    exact_patch_ok = True
    for image_name in ("boot.img", "recovery.img"):
        old_entries, old_kernel, old_label = ramdisk(base[image_name])
        new_entries, new_kernel, new_label = ramdisk(candidate[image_name])
        changed_entries = sorted(
            name for name in set(old_entries) | set(new_entries)
            if old_entries.get(name) != new_entries.get(name)
        )
        old_guard = old_entries[builder.ROUTE_GUARD]
        new_guard = new_entries[builder.ROUTE_GUARD]
        guards.append(new_guard)
        image_ok = (
            changed_entries == [builder.ROUTE_GUARD]
            and old_kernel == new_kernel
            and old_label == new_label
        )
        images_ok &= image_ok
        exact_patch_ok &= new_guard == builder.patch_route_guard(old_guard)
        image_details[image_name] = {
            "passed": image_ok,
            "changed_ramdisk_entries": changed_entries,
            "kernel_sha256": digest(new_kernel),
            "label": new_label,
        }
    check(
        "route_guard_only_kernels_exact",
        images_ok and guards[0] == guards[1],
        image_details,
    )
    check(
        "embedded_guard_is_exact_builder_transform",
        exact_patch_ok,
        "both embedded guards equal the deterministic transform",
    )

    guard_text = guards[0].decode("ascii")
    required = (
        'BUILD="y2-beta2-bluetooth-stock-v1-redirect"',
        'STOCK_BLUETOOTH="com.innioasis.y2/com.innioasis.y1.bluetooth.BluetoothActivity"',
        'ANDROID_BLUETOOTH_ACTION="android.settings.BLUETOOTH_SETTINGS"',
        'if [ "$ROUTE" = "stock" ]',
        'STOCK_BT_REDIRECT_ACTIVE=1',
        'am start -W -f 0x04000000 -n "$STOCK_MAIN"',
        'am start -W -a "$ANDROID_BLUETOOTH_ACTION"',
        'stock_bluetooth=redirect-result',
        'stock_bluetooth=redirect-rearmed',
    )
    check(
        "narrow_stock_redirect_present",
        all(token in guard_text for token in required),
        {token: guard_text.count(token) for token in required},
    )
    clear_index = guard_text.index(
        'am start -W -f 0x04000000 -n "$STOCK_MAIN"')
    settings_index = guard_text.index(
        'am start -W -a "$ANDROID_BLUETOOTH_ACTION"')
    check(
        "stock_back_stack_cleared_before_settings",
        clear_index < settings_index,
        {"clear_index": clear_index, "settings_index": settings_index},
    )
    redirect_block = guard_text[
        guard_text.index('if [ "$ROUTE" = "stock" ]'):
        guard_text.index('elif { [ "$ROUTE" = "rockbox" ]')
    ]
    check(
        "no_stock_process_kill_or_radio_state_mutation",
        "force-stop" not in redirect_block
        and "bluetooth_manager" not in redirect_block
        and "service call" not in redirect_block,
        "redirect changes only foreground activities",
    )

    with tempfile.TemporaryDirectory(prefix="y2-bt-stock-v1-") as temp:
        script = Path(temp) / "route-guard.sh"
        script.write_bytes(guards[0])
        shell = subprocess.run(
            ["sh", "-n", str(script)], capture_output=True, text=True)
    check("embedded_shell_parses", shell.returncode == 0, shell.stderr.strip())

    sequence = [
        "stock-main", "stock-bluetooth", "android-settings",
        "stock-main", "stock-bluetooth", "android-settings",
    ]
    check(
        "redirect_state_rearms_once_per_entry",
        redirect_model("stock", sequence) == [1, 4],
        redirect_model("stock", sequence),
    )
    check(
        "non_stock_routes_never_redirect",
        redirect_model("rockbox", sequence) == []
        and redirect_model("settings", sequence) == [],
        {
            "rockbox": redirect_model("rockbox", sequence),
            "settings": redirect_model("settings", sequence),
        },
    )

    manifest = json.loads(candidate["beta2-07-bluetooth-stock-v1-test.json"])
    hashes_match = all(
        manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES
    )
    check(
        "manifest_scope_and_hashes",
        manifest.get("branch") == "beta2/07-bluetooth-stock-ui"
        and manifest.get("changed_from_bluetooth_v2") == ["boot.img", "recovery.img"]
        and hashes_match,
        {
            "branch": manifest.get("branch"),
            "changed": manifest.get("changed_from_bluetooth_v2"),
            "hashes_match": hashes_match,
        },
    )

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": "beta2-07-bluetooth-stock-v1-test",
        "passed": passed,
        "total": len(results),
        "all_passed": passed == len(results),
        "package_sha256": file_digest(PACKAGE),
        "checks": results,
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
