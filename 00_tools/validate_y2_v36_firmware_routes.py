#!/usr/bin/env python3
"""Validate V36 LK routing, ramdisk payload ownership, APK, and package integrity."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V33 = ROOT / "12_build_outputs" / "y2-v33-adbd-privdrop-bypass"
OUT = ROOT / "12_build_outputs" / "y2-v36-firmware-routes"
ZIP = ROOT / "12_build_outputs" / "y2-v36-firmware-routes.zip"
SYSTEM_BUILD = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v36-firmware-route"
APK_BUILD = ROOT / "12_build_outputs" / "rockbox-android-y2-v36"
LOG_DIR = ROOT / "Progress logs" / "v36-offline-validation"
JSON_OUT = LOG_DIR / "v36-structural-validation.json"
MD_OUT = LOG_DIR / "v36-structural-validation.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


boot_tools = load_module("v29_boot_tools", ROOT / "00_tools" / "build_y2_v29_firmware_debug_root.py")
builder = load_module("v36_builder", ROOT / "00_tools" / "build_y2_v36_firmware_routes.py")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def boot_entries(path: Path) -> tuple[dict, dict[str, dict]]:
    parts = boot_tools.parse_boot_image(path.read_bytes())
    _, cpio = boot_tools.parse_mtk_ramdisk(parts["ramdisk"])
    entries = {entry["name"]: entry for entry in boot_tools.parse_cpio_newc(cpio)}
    return parts, entries


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_files = set(builder.FILES) | {
        "y2-v36-firmware-routes.json",
        "y2-v36-firmware-routes.md",
    }
    with zipfile.ZipFile(ZIP) as archive:
        names = set(archive.namelist())
        bad_member = archive.testzip()
        member_hashes = {
            name: sha256_bytes(archive.read(name)) for name in sorted(names)
        }
    check("zip_integrity", bad_member is None, {"bad_member": bad_member})
    check("zip_members", names == expected_files, {
        "missing": sorted(expected_files - names),
        "extra": sorted(names - expected_files),
    })
    check("zip_members_match_output", all(
        member_hashes[name] == sha256(OUT / name) for name in names
    ), "all extracted build files match ZIP members")

    unchanged = set(builder.FILES) - {"lk.bin", "boot.img", "recovery.img", "system.img"}
    changed = {"lk.bin", "boot.img", "recovery.img", "system.img"}
    check("unchanged_stock_files", all(
        sha256(OUT / name) == sha256(STOCK / name) for name in unchanged
    ), sorted(unchanged))
    check("intentional_changed_files", all(
        sha256(OUT / name) != sha256(STOCK / name) for name in changed
    ), sorted(changed))

    stock_lk = (STOCK / "lk.bin").read_bytes()
    v36_lk = (OUT / "lk.bin").read_bytes()
    diff_offsets = [i for i, (old, new) in enumerate(zip(stock_lk, v36_lk)) if old != new]
    expected_patch = bytes.fromhex(builder.PATCH_EXPECTED_HEX)
    check("lk_size_unchanged", len(v36_lk) == len(stock_lk), len(v36_lk))
    check("lk_diff_confined", diff_offsets and all(
        builder.PATCH_OFFSET <= offset < builder.PATCH_END for offset in diff_offsets
    ), {
        "diff_count": len(diff_offsets),
        "first": hex(min(diff_offsets)),
        "last": hex(max(diff_offsets)),
    })
    check("lk_patch_exact", v36_lk[builder.PATCH_OFFSET:builder.PATCH_END] == expected_patch,
          expected_patch.hex())

    v33_parts, v33_entries = boot_entries(V33 / "boot.img")
    boot_parts, boot = boot_entries(OUT / "boot.img")
    recovery_parts, recovery = boot_entries(OUT / "recovery.img")
    for label, parts in (("boot", boot_parts), ("recovery", recovery_parts)):
        target_entries = boot if label == "boot" else recovery
        check(f"{label}_kernel_preserved", parts["kernel"] == v33_parts["kernel"],
              sha256_bytes(parts["kernel"]))
        check(f"{label}_second_preserved", parts["second"] == v33_parts["second"],
              len(parts["second"]))
        check(f"{label}_dt_preserved", parts["dt"] == v33_parts["dt"],
              sha256_bytes(parts["dt"]))
        check(f"{label}_fits_partition", (OUT / f"{label}.img").stat().st_size <= 0x1000000,
              (OUT / f"{label}.img").stat().st_size)
        check(f"{label}_root_properties_preserved",
              target_entries["default.prop"]["data"] == v33_entries["default.prop"]["data"],
              "default.prop equals V33 root-ADB image")
        check(f"{label}_root_adbd_preserved",
              target_entries["sbin/adbd"]["data"] == v33_entries["sbin/adbd"]["data"],
              sha256_bytes(target_entries["sbin/adbd"]["data"]))
        check(f"{label}_route_script_exact",
              target_entries["sbin/y2v36route.sh"]["data"] == builder.ROUTE_SCRIPT.encode("ascii"),
              sha256_bytes(target_entries["sbin/y2v36route.sh"]["data"]))

    boot_init = boot["init.rc"]["data"].decode("utf-8")
    factory_init = boot["factory_init.rc"]["data"].decode("utf-8")
    recovery_init = recovery["init.rc"]["data"].decode("utf-8")
    check("normal_init_stock_only",
          "y2v36stockroute" in boot_init
          and "y2v36rockboxroute" not in boot_init
          and "y2v36settingsroute" not in boot_init,
          "normal boot image dispatches stock")
    check("factory_init_settings_only",
          "y2v36settingsroute" in factory_init
          and "y2v36stockroute" not in factory_init
          and "y2v36rockboxroute" not in factory_init,
          "factory boot dispatches settings")
    check("factory_project_promoted",
          boot["factory_init.project.rc"]["data"] == boot["init.project.rc"]["data"]
          and len(boot["factory_init.project.rc"]["data"]) > 0,
          len(boot["factory_init.project.rc"]["data"]))
    check("recovery_init_rockbox_only",
          "y2v36rockboxroute" in recovery_init
          and "y2v36stockroute" not in recovery_init
          and "y2v36settingsroute" not in recovery_init,
          "recovery image dispatches Rockbox")

    sparse = json.loads((SYSTEM_BUILD / "sparse_analysis.txt").read_text(encoding="utf-8"))
    check("system_sparse_no_fill", sparse["has_fill_chunks"] is False,
          sparse["chunk_counts"])
    check("system_sparse_hash", sparse["sha256"] == sha256(OUT / "system.img"),
          sparse["sha256"])
    apk = APK_BUILD / "rockbox-y2-v36-firmware-route.apk"
    dumped_apk = SYSTEM_BUILD / "Rockbox.dump.apk"
    check("system_apk_exact", sha256(apk) == sha256(dumped_apk), sha256(apk))
    native_diff = (SYSTEM_BUILD / "native-library-diff.txt").read_text(encoding="utf-8")
    check("native_library_inventory_stable", "library_count=42" in native_diff
          and "changed_count=0" in native_diff, native_diff.strip())
    with zipfile.ZipFile(apk) as archive:
        dex = archive.read("classes.dex")
    check("apk_firmware_receiver_present",
          b"Y2FirmwareRouteReceiver" in dex and b"org.rockbox.y2.FIRMWARE_ROUTE" in dex,
          "receiver class and route action found in classes.dex")

    check("v36_manifest_source_disables_android_selector",
          'android:name=".Y2BootReceiver"' in (
              ROOT / "11_rockbox_android" / "rockbox-y1" / "android" / "AndroidManifest.xml"
          ).read_text(encoding="utf-8")
          and 'android:enabled="false"' in (
              ROOT / "11_rockbox_android" / "rockbox-y1" / "android" / "AndroidManifest.xml"
          ).read_text(encoding="utf-8")
          and 'android.intent.category.HOME' not in (
              ROOT / "11_rockbox_android" / "rockbox-y1" / "android" / "AndroidManifest.xml"
          ).read_text(encoding="utf-8"),
          "BOOT_COMPLETED receiver disabled and Rockbox HOME filter removed")

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v36-firmware-routes",
        "passed": passed,
        "zip_sha256": sha256(ZIP),
        "check_count": len(checks),
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V36 Structural Validation",
        "",
        f"Overall: `{'PASS' if passed else 'FAIL'}`",
        "",
        f"ZIP SHA-256: `{report['zip_sha256']}`",
        "",
        "| Check | Result | Detail |",
        "| --- | --- | --- |",
    ]
    for name, item in checks.items():
        detail = json.dumps(item["detail"], sort_keys=True).replace("|", "\\|")
        lines.append(f"| `{name}` | `{'PASS' if item['passed'] else 'FAIL'}` | {detail} |")
    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": report["zip_sha256"],
        "json": str(JSON_OUT.relative_to(ROOT)),
        "markdown": str(MD_OUT.relative_to(ROOT)),
    }, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
