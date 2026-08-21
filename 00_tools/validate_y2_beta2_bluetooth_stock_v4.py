#!/usr/bin/env python3
"""Focused offline validation for Stock-UI Bluetooth V4."""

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
BASE = WORK / "beta2-07-bluetooth-stock-v3-test.zip"
PACKAGE = WORK / "beta2-07-bluetooth-stock-v4-test.zip"
REPORT = WORK / "beta2-07-bluetooth-stock-v4-focused-validation.json"
EXPECTED_BASE_SHA256 = "D073603CD4730291BAB33B2F25A921F827DB7EF81BC546409A56D4F6CF989D18"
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
    "bluetooth_stock_v4_builder",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v4.py",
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


def physical_route(init_route: str, proc_boot_mode: str) -> str:
    if init_route == "stock" and "ALARM BOOT" in proc_boot_mode:
        return "settings"
    return init_route


def effective_route(physical: str, mapping: dict[str, str]) -> str:
    keys = {"stock": "no_button", "settings": "volume_up", "rockbox": "volume_down"}
    defaults = {"no_button": "rockbox", "volume_up": "stock", "volume_down": "settings"}
    key = keys[physical]
    return mapping.get(key, defaults[key])


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check(
        "pinned_stock_v3_base",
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

    changed = [name for name in FIRMWARE_FILES if base[name] != candidate[name]]
    check(
        "partition_delta_boot_lk_recovery_only",
        changed == ["boot.img", "lk.bin", "recovery.img"],
        changed,
    )
    exact_names = [
        name for name in FIRMWARE_FILES
        if name not in {"boot.img", "lk.bin", "recovery.img"}
    ]
    check(
        "bluetooth_payload_system_userdata_and_other_partitions_exact",
        all(base[name] == candidate[name] for name in exact_names),
        {name: digest(candidate[name]) for name in exact_names},
    )

    route_scripts: list[bytes] = []
    image_details: dict[str, object] = {}
    image_scope_ok = True
    exact_transform_ok = True
    for image_name in ("boot.img", "recovery.img"):
        old_entries, old_kernel, old_label = ramdisk(base[image_name])
        new_entries, new_kernel, new_label = ramdisk(candidate[image_name])
        changed_entries = sorted(
            name for name in set(old_entries) | set(new_entries)
            if old_entries.get(name) != new_entries.get(name)
        )
        route_script = new_entries[builder.ROUTE_SCRIPT]
        route_scripts.append(route_script)
        image_ok = (
            changed_entries == [builder.ROUTE_SCRIPT]
            and old_kernel == new_kernel
            and old_label == new_label
        )
        image_scope_ok &= image_ok
        exact_transform_ok &= (
            route_script == builder.patch_route_script(old_entries[builder.ROUTE_SCRIPT])
        )
        image_details[image_name] = {
            "passed": image_ok,
            "changed_ramdisk_entries": changed_entries,
            "kernel_sha256": digest(new_kernel),
            "label": new_label,
        }
    check(
        "route_script_only_kernels_exact",
        image_scope_ok and route_scripts[0] == route_scripts[1],
        image_details,
    )
    check(
        "embedded_route_scripts_are_exact_builder_transforms",
        exact_transform_ok,
        "both images contain deterministic transforms of pinned Stock V3",
    )

    old_lk = base["lk.bin"]
    new_lk = candidate["lk.bin"]
    start, end = builder.LK_PATCH_OFFSET, builder.LK_PATCH_END
    changed_offsets = [
        index for index, (old, new) in enumerate(zip(old_lk, new_lk)) if old != new
    ]
    expected_old = bytes.fromhex(builder.LK_V3_PREIMAGE_HEX)
    expected_new = bytes.fromhex(builder.LK_V4_PATCH_HEX)
    lk_scope_ok = (
        len(old_lk) == len(new_lk) == 242440
        and old_lk[:start] == new_lk[:start]
        and old_lk[end:] == new_lk[end:]
        and old_lk[start:end] == expected_old
        and new_lk[start:end] == expected_new
        and changed_offsets
        and min(changed_offsets) >= start
        and max(changed_offsets) < end
    )
    check(
        "lk_patch_exact_and_bounded",
        lk_scope_ok,
        {
            "window": [hex(start), hex(end)],
            "window_bytes": end - start,
            "changed_bytes": len(changed_offsets),
            "first_changed": hex(min(changed_offsets)) if changed_offsets else None,
            "last_changed": hex(max(changed_offsets)) if changed_offsets else None,
            "lk_bytes": len(new_lk),
        },
    )
    # Exact machine-code sentinels: Volume Up defaults r2 to ALARM_BOOT=7;
    # Volume Down conditionally selects RECOVERY_BOOT=2; both keys select 99.
    lk_window = new_lk[start:end]
    check(
        "lk_route_machine_code_sentinels",
        b"\x07\x22\x02\x28\x08\xbf\x02\x22" in lk_window
        and b"\x00\x28\x08\xbf\x63\x22" in lk_window
        and b"\x17\x4b\xe3\x58\x1a\x60" in lk_window
        and lk_window.endswith(b"\x15\xf0\x6c\xf9\x38\xbd"),
        {"window_hex": lk_window.hex()},
    )

    route_text = route_scripts[0].decode("ascii")
    required_route = (
        'BUILD="y2-beta2-bluetooth-stock-v4-normal-stock-boot"',
        'KERNEL_BOOT_MODE_TEXT=$(cat /proc/boot_mode 2>/dev/null)',
        '*"ALARM BOOT"*)',
        'PHYSICAL_ROUTE="settings"',
        'PHYSICAL_ROUTE_SOURCE="lk-alarm-marker-volume-up"',
        'ROUTE_MAP_KEY="volume_up"',
        'ROUTE_MAP_FILE="/data/system/y2_boot_routes.conf"',
        'am force-stop org.rockbox',
        'stock_runtime=official-components-only',
    )
    forbidden_route = (
        'stock_bluetooth=redirect-',
        'com.android.settings/.Settings$BluetoothSettingsActivity',
        'logcat -v threadtime -f "$OUT/20-logcat-live.txt"',
        'getevent -lt > "$OUT/21-input-events-live.txt"',
    )
    check(
        "normal_boot_volume_up_route_and_v3_isolation_present",
        all(token in route_text for token in required_route)
        and all(token not in route_text for token in forbidden_route),
        {
            "required": {token: route_text.count(token) for token in required_route},
            "forbidden": {token: route_text.count(token) for token in forbidden_route},
        },
    )

    defaults: dict[str, str] = {}
    swapped = {"no_button": "stock", "volume_up": "rockbox", "volume_down": "settings"}
    route_cases = {
        "normal_default": effective_route(physical_route("stock", "NORMAL BOOT"), defaults),
        "volume_up_default": effective_route(physical_route("stock", "ALARM BOOT"), defaults),
        "volume_down_default": effective_route(physical_route("rockbox", "RECOVERY BOOT"), defaults),
        "normal_saved_stock": effective_route(physical_route("stock", "NORMAL BOOT"), swapped),
        "volume_up_saved_rockbox": effective_route(physical_route("stock", "ALARM BOOT"), swapped),
    }
    check(
        "route_mapping_semantics",
        route_cases == {
            "normal_default": "rockbox",
            "volume_up_default": "stock",
            "volume_down_default": "settings",
            "normal_saved_stock": "stock",
            "volume_up_saved_rockbox": "rockbox",
        },
        route_cases,
    )

    shell_results: dict[str, object] = {}
    with tempfile.TemporaryDirectory(prefix="y2-bt-stock-v4-") as temp:
        script = Path(temp) / "route.sh"
        script.write_bytes(route_scripts[0])
        shell = subprocess.run(["sh", "-n", str(script)], capture_output=True, text=True)
        shell_results["route.sh"] = {
            "returncode": shell.returncode, "stderr": shell.stderr.strip()
        }
    check(
        "embedded_shell_script_parses",
        all(item["returncode"] == 0 for item in shell_results.values()),
        shell_results,
    )

    manifest = json.loads(candidate["beta2-07-bluetooth-stock-v4-test.json"])
    hashes_match = all(
        manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES
    )
    check(
        "manifest_scope_and_hashes",
        manifest.get("branch") == "beta2/07-bluetooth-stock-ui"
        and manifest.get("iteration") == "v4"
        and manifest.get("changed_from_stock_v3") == ["boot.img", "lk.bin", "recovery.img"]
        and hashes_match,
        {
            "branch": manifest.get("branch"),
            "iteration": manifest.get("iteration"),
            "changed": manifest.get("changed_from_stock_v3"),
            "hashes_match": hashes_match,
        },
    )

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": "beta2-07-bluetooth-stock-v4-test",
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
