#!/usr/bin/env python3
"""Build V52 with V51 stock HOME behavior, restored routes, and robust diagnostics."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v51 = load_module(
    "v51_builder_base",
    ROOT / "00_tools" / "build_y2_v51_full_stock_v42_boot_no_firmware_home.py",
)
v44 = load_module(
    "v44_builder_base",
    ROOT / "00_tools" / "build_y2_v44_nonstopping_route_guard.py",
)
v40 = v44.v40_builder
boot_tools = v44.boot_tools

OFFICIAL = v51.OFFICIAL
V44 = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard"
V52_SYSTEM = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v52-observable-routes"
    / "system.img"
)
V52_APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v52"
    / "rockbox-y2-v52-observable-routes.apk"
)
FILES = v51.FILES

EXPECTED_V44_LK_SHA256 = (
    "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45"
)
EXPECTED_V44_BOOT_SHA256 = (
    "9E5FEE21C454BE01324D08AD97B16BA6848014AC55BFB06EEAD20ED0BB687FB4"
)
EXPECTED_V44_RECOVERY_SHA256 = (
    "E9FE80114357A1A01A554A153D4D0E2E5428DB68361C7A459C3C33FF893D7365"
)
EXPECTED_V52_SYSTEM_SHA256 = (
    "33839DFA1CB97AFD70A9E1C4EB9CF166F4B4FE239073F02A6B64380A7ADE3D79"
)
EXPECTED_V52_APK_SHA256 = (
    "7B0AA2216F500BA5ED2558E786E5B2BF838A1442FC6C822029939223D8D56ADF"
)

OUT = ROOT / "12_build_outputs" / "y2-v52-observable-routes"
ZIP = ROOT / "12_build_outputs" / "y2-v52-observable-routes.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v52-observable-routes.zip.sha256.txt"
REPORT_JSON = "y2-v52-observable-routes.json"
REPORT_MD = "y2-v52-observable-routes.md"
BUILD_TIMESTAMP_UTC = "2026-07-16T14:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 14, 0, 0)
CPIO_MTIME = 1784210400
PARTITION_SIZE = 16 * 1024 * 1024

SCRIPT_INPUTS = {
    "sbin/y2v36route.sh": ROOT / "00_tools" / "y2v52route.sh",
    "sbin/y2v40routeguard.sh": ROOT / "00_tools" / "y2v52routeguard.sh",
}
USB_SCRIPT_INPUT = ROOT / "00_tools" / "y2v52usbguard.sh"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def verify_sources() -> None:
    missing = [str(OFFICIAL / name) for name in FILES if not (OFFICIAL / name).is_file()]
    missing += [
        str(V44 / name)
        for name in ("lk.bin", "boot.img", "recovery.img")
        if not (V44 / name).is_file()
    ]
    missing += [
        str(path)
        for path in (V52_SYSTEM, V52_APK, *SCRIPT_INPUTS.values(), USB_SCRIPT_INPUT)
        if not path.is_file()
    ]
    if missing:
        raise FileNotFoundError("Missing V52 inputs: " + ", ".join(missing))
    expected = {
        V44 / "lk.bin": EXPECTED_V44_LK_SHA256,
        V44 / "boot.img": EXPECTED_V44_BOOT_SHA256,
        V44 / "recovery.img": EXPECTED_V44_RECOVERY_SHA256,
        V52_SYSTEM: EXPECTED_V52_SYSTEM_SHA256,
        V52_APK: EXPECTED_V52_APK_SHA256,
    }
    for path, wanted in expected.items():
        actual = sha256(path)
        if actual != wanted:
            raise ValueError(f"{path} SHA-256 {actual} does not match {wanted}")


def script_bytes(path: Path) -> bytes:
    data = path.read_text(encoding="ascii").replace("\r\n", "\n").encode("ascii")
    if not data.endswith(b"\n"):
        data += b"\n"
    return data


def patch_image(image_name: str) -> dict:
    path = OUT / image_name
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = v40.v39_builder.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError(f"{image_name} CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}

    replacements = {
        name: script_bytes(source) for name, source in SCRIPT_INPUTS.items()
    }
    if image_name == "recovery.img":
        replacements["sbin/y2v39usbguard.sh"] = script_bytes(USB_SCRIPT_INPUT)
    missing = sorted(set(replacements) - set(entry_map))
    if missing:
        raise RuntimeError(f"{image_name} missing scripts: {', '.join(missing)}")

    before_scripts = {}
    for name, data in replacements.items():
        entry = entry_map[name]
        before_scripts[name] = sha256_bytes(entry["data"])
        entry["data"] = data
        entry["mode"] = 0o100750
        entry["mtime"] = CPIO_MTIME

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError(f"{image_name} exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = v40.v39_builder.parse_mtk_ramdisk(
        final_parts["ramdisk"]
    )
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, data in replacements.items():
        if final_entries[name]["data"] != data:
            raise RuntimeError(f"{image_name}:{name} replacement did not verify")
    if final_label != label or final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{image_name} container label or kernel changed")

    return {
        "image": image_name,
        "mtk_label": label,
        "changed_cpio_entries": sorted(replacements),
        "before_script_sha256": before_scripts,
        "after_script_sha256": {
            name: sha256_bytes(data) for name, data in replacements.items()
        },
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "outer_name_unchanged": final_parts["name"] == parts["name"],
        "size": len(after),
    }


def compose() -> tuple[dict, dict]:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    for name in ("lk.bin", "boot.img", "recovery.img"):
        shutil.copy2(V44 / name, OUT / name)
    shutil.copy2(V52_SYSTEM, OUT / "system.img")
    return patch_image("boot.img"), patch_image("recovery.img")


def write_reports(boot_patch: dict, recovery_patch: dict) -> dict:
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        official_hash = sha256(OFFICIAL / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "official_sha256": official_hash,
            "matches_official": output_hash == official_hash,
            "source": (
                "V44/V42 LK with firmware-owned button routes"
                if name == "lk.bin"
                else "V44 non-stopping route image plus V52 diagnostics"
                if name in {"boot.img", "recovery.img"}
                else "V42 filesystem with V52 no-HOME Rockbox.apk"
                if name == "system.img"
                else "exact official stock"
            ),
        }
    manifest = {
        "build": "y2-v52-observable-routes",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "package_kind": "complete route-restoration and diagnostic package",
        "physical_basis": {
            "v51_stock_result": (
                "Normal stock UI, idle timeout, sleep/wake, long-power menu, USB, "
                "and post-USB power behavior passed with Rockbox HOME ownership absent."
            ),
            "v51_usb_note": "USB storage required a second physical connection.",
            "v51_sd_evidence": (
                "No fresh V51 app marker or boot session reached the removable SD; "
                "the old collector copied only once before mount readiness."
            ),
        },
        "functional_change": (
            "Restore V42 LK and V44 process-only alternate-route boot/recovery images "
            "while preserving V51 zero-HOME-category Android behavior."
        ),
        "diagnostics": {
            "internal_primary": "/data/local/tmp/Y2_V52_DEBUG/<session>/",
            "shared_retries": [
                "/storage/sdcard0/Y2_V52_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V52_DEBUG/<session>/",
            ],
            "duration_seconds": 1200,
            "sample_interval_seconds": 15,
            "captures": [
                "continuous logcat",
                "continuous kernel input events",
                "fifteen-second power/USB/activity/process timeline",
                "timed full power/display/window/activity/USB/storage/wakelock/dmesg snapshots",
                "route dispatch result",
                "process-only stock guard events",
                "Rockbox USB guard state changes",
                "shared-storage copy success/failure history",
            ],
            "shared_copy_schedule_seconds": [15, 60, 120, 180, 300, 600, 900, 1200],
            "bounded": True,
        },
        "android": {
            "apk_sha256": sha256(V52_APK),
            "system_sha256": sha256(V52_SYSTEM),
            "home_categories": 0,
            "functional_behavior_vs_v51": "unchanged",
            "compiled_changes_vs_v51": [
                "Y2Marker diagnostic build and filenames",
                "Y2FirmwareRouteReceiver diagnostic message only",
            ],
            "native_libraries": "all 42 byte-identical to V42",
        },
        "boot_image": boot_patch,
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "After a complete passing stock baseline, flash V52 by manual Download Only. "
            "Gate A rechecks no-button stock because boot diagnostics changed. Only after "
            "Gate A passes may Gate B cold-boot Volume Down into Rockbox. Do not test "
            "Rockbox USB or Boot Settings until Rockbox launch, sleep, and return-to-stock "
            "power behavior pass."
        ),
        "flash_safety": (
            "Use only the proven manual SP Flash Tool Download Only full-ZIP workflow. "
            "Never use the Innioasis automatic updater/CLI or Format All."
        ),
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Y2 V52 Observable Routes",
        "",
        "V52 preserves V51's proven stock-HOME correction and restores the V42/V44",
        "firmware-owned Rockbox, Boot Settings, and FASTBOOT route components.",
        "",
        "## Diagnostic upgrade",
        "",
        "- Primary logs persist internally under /data/local/tmp/Y2_V52_DEBUG.",
        "- Storage copies retry eight times over 20 minutes instead of copying once.",
        "- Continuous logcat and hardware-input logs capture the physical test window.",
        "- Fifteen-second samples cover screen power, USB, focused activity, processes,",
        "  and mounts; timed full snapshots add wake locks, dmesg, display, and package state.",
        "- Route-guard and USB-guard events use the same V52 evidence root.",
        "",
        "## Physical boundary",
        "",
        "After a passing official-stock baseline, run V52 no-button stock Gate A first.",
        "Only if it passes may Volume Down Rockbox launch/sleep and return-to-stock be",
        "tested. Defer Rockbox USB and Boot Settings. Stop at the first failure.",
        "",
        "Use only manual SP Flash Tool Download Only. Never use Format All.",
        "",
    ]
    (OUT / REPORT_MD).write_text("\n".join(lines), encoding="utf-8")
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(FILES + [REPORT_JSON, REPORT_MD]):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (OUT / name).read_bytes())


def main() -> None:
    boot_patch, recovery_patch = compose()
    manifest = write_reports(boot_patch, recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(OUT.relative_to(ROOT)),
                "zip": str(ZIP.relative_to(ROOT)),
                "zip_sha256": zip_hash,
                "changed_files_vs_official": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_official"]
                ],
                "boot_sha256": sha256(OUT / "boot.img"),
                "recovery_sha256": sha256(OUT / "recovery.img"),
                "system_sha256": sha256(OUT / "system.img"),
                "apk_sha256": sha256(V52_APK),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
