#!/usr/bin/env python3
"""Build Beta v1.2.0 item 4 Overlay V3 from the accepted v6 base."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-01-boot-feedback-v6-recovery-test.zip"
BASE_SHA256 = "B1872735240584535393BE1ADA8201213186347940EFE4F03A273AC51A3F2D4A"
SYSTEM = WORK / "y2-rockbox-system-prototype-v99-runtime-completion" / "system.img"
APK = (WORK / "rockbox-android-y2-v99-runtime-completion"
       / "rockbox-y2-v99-runtime-completion.apk")
OUT = WORK / "beta2-04-overlay-v3-test.zip"
OUT_SHA = WORK / "beta2-04-overlay-v3-test.zip.sha256.txt"
REPORT = WORK / "beta2-04-overlay-v3-validation.json"
ZIP_TIMESTAMP = (2026, 8, 14, 20, 0, 0)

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
            raise RuntimeError("item 4 Overlay V3 package failed CRC")


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("physically accepted v6 base is missing or drifted")
    if not SYSTEM.is_file() or not APK.is_file():
        raise RuntimeError("item 4 Overlay V3 Android/system build is incomplete")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("v6 base failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    members["system.img"] = SYSTEM.read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected item 4 Overlay V3 delta: {changed}")

    manifest = {
        "package": "beta2-04-overlay-v3-test",
        "release_gate": "Beta v1.2.0 item 4",
        "branch": "beta2/04-rockbox-stock-overlay-suppression",
        "iteration": "v3",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "items 2-3 accepted; boot function only"},
        "source": {
            "top_level_commit": "72d44f38ead210266520555bf80c67a6b2970868",
            "android_commit": "22c886c38d20f7d574201d9011255577ad7d8654",
        },
        "changes": [
            "preserve Overlay V1 black fullscreen and immersive ownership",
            "preserve Overlay V2 live-mounted storage authority",
            "serialize explicit Rockbox launch authorization through the existing Binder ContentProvider",
            "bind authorization to current boot ID, Rockbox route, and a 15-second freshness window",
            "adopt Binder authorization before the new main-process launch guard",
            "isolate Rockbox process-health bookkeeping from route and USB state",
            "leave USB-return completion with the route process after a real framebuffer",
        ],
        "preserved": [
            "accepted v6 boot.img and recovery.img byte-for-byte",
            "accepted USB broker and Stock media/storage behavior",
            "preloader, LK, logo, cache, userdata and partition layout",
        ],
        "changed_from_v6": changed,
        "apk_sha256": sha256(APK),
        "system_sha256": sha256(SYSTEM),
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    members["BETA2-04-OVERLAY-V3-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 04 - ROCKBOX STOCK-OVERLAY SUPPRESSION V3\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only system.img changes from the physically accepted v6 package.\n"
    ).encode("utf-8")
    members["beta2-04-overlay-v3-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    deterministic_zip(OUT, members)
    manifest["package_sha256"] = sha256(OUT)
    manifest["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({"zip": str(OUT), "bytes": OUT.stat().st_size,
                      "sha256": sha256(OUT), "changed_from_v6": changed,
                      "device_action": "none"}, indent=2))


if __name__ == "__main__":
    main()
