#!/usr/bin/env python3
"""Build V65 with a bounded Android-side reassert after physical USB unplug."""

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


v64 = load_module(
    "v64_builder_base",
    ROOT / "00_tools" / "build_y2_v64_usb_session_latch.py",
)
boot_tools = v64.boot_tools
FILES = v64.FILES
OFFICIAL = v64.OFFICIAL

V64_ZIP = ROOT / "12_build_outputs" / "y2-v64-usb-session-latch.zip"
V64_ZIP_SHA256 = "9AFB5AED2C61DA2871B8C5622BC6CA00509326189844D2BAB241195CD12F0443"
V64_RECOVERY_SHA256 = "58EAF9B8569376D9C9C366E47DA90867E67BD103DD2E3E75A77135B632477DE7"
V65_APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v65"
    / "rockbox-y2-v65-android-unplug-reassert.apk"
)
V65_APK_SHA256 = "C306FCA3F67783C94EA5944B181E33AF058F9B6704CEED54B8C7282202FB6A6B"
V65_SYSTEM = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v65-android-unplug-reassert"
    / "system.img"
)
V65_SYSTEM_SHA256 = "44216A481A04D167EED8151B3DAF693FC38417C9823F98F6323B3C7FB22714A4"

OUT = ROOT / "12_build_outputs" / "y2-v65-android-unplug-reassert"
ZIP = ROOT / "12_build_outputs" / "y2-v65-android-unplug-reassert.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v65-android-unplug-reassert.zip.sha256.txt"
REPORT_JSON = "y2-v65-android-unplug-reassert.json"
REPORT_MD = "y2-v65-android-unplug-reassert.md"
BUILD_TIMESTAMP_UTC = "2026-07-18T10:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 18, 10, 30, 0)
CPIO_MTIME = 1784388600
PARTITION_SIZE = 16 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def replace_identity(text: str) -> str:
    text = text.replace(
        "y2-v64-usb-session-latch", "y2-v65-android-unplug-reassert"
    )
    text = text.replace("Y2_V64_DEBUG", "Y2_V65_DEBUG")
    text = text.replace("Y2 V64", "Y2 V65")
    text = text.replace('y2_v64_"$ROUTE', 'y2_v65_"$ROUTE')
    return text.replace("y2_v64_", "y2_v65_")


def script_payloads() -> dict[str, bytes]:
    payloads = {}
    for name, data in v64.script_payloads().items():
        changed = replace_identity(data.decode("ascii")).encode("ascii")
        if not changed.endswith(b"\n"):
            changed += b"\n"
        if changed == data:
            raise RuntimeError(f"V65 diagnostic identity did not change: {name}")
        payloads[name] = changed
    return payloads


def verify_sources() -> None:
    required = (V64_ZIP, V65_APK, V65_SYSTEM)
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V65 inputs: " + ", ".join(missing))
    expected = {
        V64_ZIP: V64_ZIP_SHA256,
        V65_APK: V65_APK_SHA256,
        V65_SYSTEM: V65_SYSTEM_SHA256,
    }
    for path, wanted in expected.items():
        actual = sha256(path)
        if actual != wanted:
            raise RuntimeError(f"V65 input drifted: {path} {actual} != {wanted}")
    with zipfile.ZipFile(V64_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V64 base ZIP failed CRC verification")
        if any(name not in archive.namelist() for name in FILES):
            raise RuntimeError("V64 base ZIP is incomplete")
        if sha256_bytes(archive.read("recovery.img")) != V64_RECOVERY_SHA256:
            raise RuntimeError("V64 recovery image drifted")
    script_payloads()


def compose_from_v64() -> None:
    verify_sources()
    expected_parent = (ROOT / "12_build_outputs").resolve()
    if OUT.resolve().parent != expected_parent:
        raise RuntimeError(f"Refusing unsafe output path: {OUT}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V64_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))
    shutil.copy2(V65_SYSTEM, OUT / "system.img")


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    parser = v64.recovery_parser()
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V64 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    base_payloads = v64.script_payloads()
    payloads = script_payloads()
    changes = {}
    for name, after_script in payloads.items():
        if name not in entry_map or entry_map[name]["data"] != base_payloads[name]:
            raise RuntimeError(f"Embedded V64 script drifted: {name}")
        entry_map[name]["data"] = after_script
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME
        changes[name] = {
            "before_sha256": sha256_bytes(base_payloads[name]),
            "after_sha256": sha256_bytes(after_script),
            "size": len(after_script),
        }

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V65 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if any(final_entries[name]["data"] != data for name, data in payloads.items()):
        raise RuntimeError("V65 embedded scripts failed post-repack verification")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V65 recovery kernel or MediaTek label changed")

    return {
        "image": "recovery.img",
        "changed_cpio_entries": sorted(payloads),
        "mtk_label": label,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
        "partition_limit": PARTITION_SIZE,
        "scripts": changes,
    }


def write_reports(recovery_patch: dict[str, object]) -> dict[str, object]:
    with zipfile.ZipFile(V64_ZIP) as archive:
        base_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v64_sha256": base_hashes[name],
            "matches_v64": output_hash == base_hashes[name],
        }

    manifest = {
        "build": "y2-v65-android-unplug-reassert",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V64_ZIP.relative_to(ROOT)),
            "sha256": V64_ZIP_SHA256,
            "physical_result": (
                "V64 passed stock boot, Rockbox boot, playback, volume, power, "
                "sleep/wake, persistent USB storage, safe disable, and Rockbox "
                "return. Physical cable unplug still exposed stock MainActivity "
                "for about one second before the shell guard returned Rockbox."
            ),
        },
        "root_cause": (
            "The stock BaseReceiver handles BATTERY_CHANGED and starts MainActivity "
            "as soon as USB power changes from plugged=2 to plugged=0. This occurs "
            "before the kernel USB-state polling guard can execute its shell am-start."
        ),
        "purpose": (
            "Handle the same powered-to-unplugged transition inside the live Rockbox "
            "process and reassert the existing Rockbox task before stock MainActivity "
            "can render."
        ),
        "behavior_delta": (
            "Rockbox BatteryMonitor remains registered during the active native "
            "session. On a plugged-to-unplugged transition, it verifies the Rockbox "
            "route and launch state, refuses to wake a sleeping screen, and requests "
            "the singleTask RockboxActivity at 0, 50, 150, and 350 ms. The bounded "
            "V64 shell guard remains as fallback."
        ),
        "safety_boundary": (
            "No stock process kill, package force-stop, component disable, clear-data, "
            "preferred-HOME mutation, boot-property forgery, stock APK modification, "
            "or Android platform-service suppression."
        ),
        "firmware_delta": (
            "Exact V64 except system.img and recovery.img. The system image changes "
            "only /app/Rockbox.apk; all 42 native APK/system libraries are exact V54/"
            "V64. Recovery changes only the three diagnostic script identities."
        ),
        "android": {
            "apk": str(V65_APK.relative_to(ROOT)),
            "apk_sha256": V65_APK_SHA256,
            "system_sha256": V65_SYSTEM_SHA256,
            "reassert_delays_ms": [0, 50, 150, 350],
            "native_libraries_exact_v64": 42,
        },
        "debug_namespace": {
            "internal": "/data/local/tmp/Y2_V65_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V65_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V65_DEBUG/<session>/",
            ],
            "root_latest": "y2_v65_<route>_latest.txt",
            "early_capture_seconds": 1200,
        },
        "next_physical_gate": [
            "Flash official stock and pass the complete stock baseline first.",
            "Flash complete V65 ZIP with Download Only; never use Format All.",
            "Pass no-key stock boot, then cold Volume Down Rockbox boot.",
            "Confirm playback, both volume directions, short sleep/wake, and power menu.",
            "Connect USB, enable storage, wait ten seconds, safely eject, and disable storage.",
            "Wait ten seconds after Rockbox returns, then physically unplug the cable.",
            "Require no visible stock root UI after unplug and verify Rockbox remains responsive.",
            "Repeat by unplugging directly from the USB screen before enabling storage.",
            "Power off and preserve Y2_V65_DEBUG plus current V65 root marker files.",
        ],
        "known_non_gates": [
            "The deliberate boot-completion stock bridge may still be visible at cold boot.",
            "Stock media-scan and storage-change dialogs remain separate route-quiescence work.",
            "Centre-button wake remains delayed and is not changed by V65.",
        ],
        "recovery_image": recovery_patch,
        "files": files,
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V65 Android Unplug Reassert",
                "",
                "V65 moves physical-USB-unplug recovery into the live Rockbox process.",
                "It uses four bounded, route-checked task reasserts over 350 ms and keeps",
                "the V64 shell guard as fallback. Stock is never killed or disabled.",
                "",
                "Use only the complete ZIP with Download Only. Never use Format All.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted((*FILES, REPORT_JSON, REPORT_MD)):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (OUT / name).read_bytes())


def main() -> None:
    compose_from_v64()
    recovery_patch = patch_recovery()
    manifest = write_reports(recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash} *{ZIP.name}\n", encoding="ascii")
    print(
        json.dumps(
            {
                "zip": str(ZIP.relative_to(ROOT)),
                "size": ZIP.stat().st_size,
                "sha256": zip_hash,
                "changed_firmware_members": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_v64"]
                ],
                "recovery": recovery_patch,
                "system_sha256": sha256(OUT / "system.img"),
                "apk_sha256": sha256(V65_APK),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
