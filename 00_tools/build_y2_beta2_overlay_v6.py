#!/usr/bin/env python3
"""Build Beta v1.2.0 item 4 Overlay V6 from the physical V5 package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-04-overlay-v5-test.zip"
BASE_SHA256 = "F9426CCBEB69CAA776228D341EC7F4D529ACDF38EF9CD1A03BF2BA4CC1BB25F8"
SYSTEM = WORK / "y2-rockbox-system-prototype-v99-runtime-completion" / "system.img"
APK = (WORK / "rockbox-android-y2-v99-runtime-completion"
       / "rockbox-y2-v99-runtime-completion.apk")
OUT = WORK / "beta2-04-overlay-v6-test.zip"
OUT_SHA = WORK / "beta2-04-overlay-v6-test.zip.sha256.txt"
REPORT = WORK / "beta2-04-overlay-v6-validation.json"
ZIP_TIMESTAMP = (2026, 8, 14, 23, 0, 0)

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


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("item 4 Overlay V6 package failed CRC")


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("physical V5 package is missing or drifted")
    if not SYSTEM.is_file() or not APK.is_file():
        raise RuntimeError("item 4 Overlay V6 Android/system build is incomplete")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V5 base failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    members["system.img"] = SYSTEM.read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected item 4 Overlay V6 delta: {changed}")

    manifest = {
        "package": "beta2-04-overlay-v6-test",
        "release_gate": "Beta v1.2.0 item 4",
        "branch": "beta2/04-rockbox-stock-overlay-suppression",
        "iteration": "v6",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "USB restoration passed; artifacts and Y1 popup failed"},
        "source": {
            "top_level_base_commit": "adc254ae942cd502ce437ca728c510068d6ec22d",
            "android_commit": "d8d95d0de1792e05ebc0f8e09bebfb5f70ca9dae",
        },
        "changes": [
            "preserve the physically passing V5 USB storage restore path",
            "submit a boot-bound USB cleanup request through the existing Binder provider",
            "force-stop only the hidden com.innioasis.y2 process from the root system broker",
            "retain the black Rockbox shield until root acknowledges hidden Stock cleanup",
            "suppress redundant unplug relaunch when Rockbox is already foreground",
        ],
        "physical_pass_gate": [
            "Rockbox root returns after USB storage is turned off",
            "no upper-right Stock status artifacts at any point after return",
            "no Unfortunately, Y1 has stopped popup on cable disconnect",
        ],
        "preserved": [
            "V5 boot.img and recovery.img byte-for-byte",
            "Stock route and Stock USB lifecycle",
            "Bluetooth and FM vendor activities remain enabled",
            "preloader, LK, logo, cache, userdata and partition layout",
        ],
        "changed_from_v5": changed,
        "apk_sha256": sha256(APK),
        "system_sha256": sha256(SYSTEM),
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    members["BETA2-04-OVERLAY-V6-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 04 - ROCKBOX STOCK-OVERLAY SUPPRESSION V6\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only system.img changes from the physical V5 test package.\n"
    ).encode("utf-8")
    members["beta2-04-overlay-v6-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    deterministic_zip(OUT, members)
    manifest["package_sha256"] = sha256(OUT)
    manifest["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({"zip": str(OUT), "bytes": OUT.stat().st_size,
                      "sha256": sha256(OUT), "changed_from_v5": changed,
                      "device_action": "none"}, indent=2))


if __name__ == "__main__":
    main()
