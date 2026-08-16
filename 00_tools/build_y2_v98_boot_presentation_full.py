#!/usr/bin/env python3
"""Build the offline-only V98 focused boot-presentation firmware package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = (
    ROOT / "local-inputs" / "firmware" / "released-v88"
    / "Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip"
)
BASE_SHA256 = "40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE"
V98_SYSTEM = WORK / "y2-rockbox-system-prototype-v98-boot-presentation" / "system.img"
V98_SYSTEM_SHA256 = "27248737C177634C132B02E8ED46045D9A3CABA9459687379C184316F6FF171E"
V98_APK = (
    WORK / "rockbox-android-y2-v98-boot-presentation"
    / "rockbox-y2-v98-boot-presentation.apk"
)
V98_APK_SHA256 = "ADCE6DC18BFF0B288BE76012D6E5823111971A0D8DE8458C7C68D175DEE761C7"
V98_LOGO = WORK / "y2-v97-integrated-fixes-branding" / "logo.bin"
V98_LOGO_SHA256 = "59F0B0B7C85EF2C1FC40AF58501CCD6195611F579EA1349A4E39316F29018E0E"
IMAGE_WORK = WORK / "y2-v98-boot-presentation-images"
OUT = WORK / "y2-v98-boot-presentation-innioasis-full.zip"
OUT_SHA = WORK / "y2-v98-boot-presentation-innioasis-full.zip.sha256.txt"
ZIP_TIMESTAMP = (2026, 8, 10, 14, 0, 0)
CPIO_MTIME = 1786350600

LK_PATCHES = (
    {
        "offset": 0x7A2,
        "original": bytes.fromhex("09f0b5fe"),
        "patched": bytes.fromhex("00bf00bf"),
        "owner": "early LK backlight enable",
    },
    {
        "offset": 0x84E,
        "original": bytes.fromhex("10f0cfff"),
        "patched": bytes.fromhex("00bf00bf"),
        "owner": "pre-logo LK backlight enable",
    },
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v90 = load("v90_v98_base", ROOT / "00_tools" / "build_y2_v90_innioasis_updater_full.py")
FIRMWARE_FILES = v90.FIRMWARE_FILES
EXPECTED_SELECTED = v90.EXPECTED_SELECTED
PATCHER = v90.v88.v87.v86.v84.v81.v80.v79.v78.v77.v76
ROUTE_SCRIPT = v90.v88.v87.v86.v84.v81.ROUTE_SCRIPT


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
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
    if bad is not None:
        raise RuntimeError(f"ZIP CRC failed at {bad}")


def patch_lk(data: bytes) -> tuple[bytes, list[dict[str, object]]]:
    result = bytearray(data)
    report = []
    for item in LK_PATCHES:
        offset = int(item["offset"])
        original = bytes(item["original"])
        patched = bytes(item["patched"])
        actual = bytes(result[offset:offset + len(original)])
        if actual != original:
            raise RuntimeError(
                f"LK preimage mismatch at 0x{offset:x}: "
                f"expected {original.hex()}, got {actual.hex()}"
            )
        result[offset:offset + len(original)] = patched
        report.append({
            "offset": f"0x{offset:x}",
            "original_hex": original.hex(),
            "patched_hex": patched.hex(),
            "owner": item["owner"],
        })
    return bytes(result), report


def patch_route_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    old = r'''            rockbox)
                if [ "$BOOT_COMPLETE" -eq 1 ] && \
                   [ "$ROUTE_STORAGE_READY" -eq 1 ]; then
                    ROUTE_READINESS=1
                fi
                ;;
'''
    new = r'''            rockbox)
                if [ "$ROUTE_STORAGE_READY" -eq 1 ]; then
                    ROUTE_READINESS=1
                fi
                ;;
'''
    if text.count(old) != 1:
        raise RuntimeError("V98 Rockbox early animation readiness anchor drifted")
    text = text.replace(old, new, 1)
    text = text.replace(
        "Rockbox also requires writable primary storage",
        "Rockbox starts its animation owner at writable-storage readiness",
    )
    text = text.replace(
        "Stock and Rockbox retain their stronger readiness gates",
        "Stock retains boot completion; Rockbox preloads before boot completion",
    )
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"Unsafe V98 image work path: {IMAGE_WORK}")
    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    for name in ("boot.img", "recovery.img"):
        (IMAGE_WORK / name).write_bytes(members[name])

    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    reports = {}
    for name in ("boot.img", "recovery.img"):
        entries, *_ = PATCHER.ramdisk((IMAGE_WORK / name).read_bytes())
        source = next(entry["data"] for entry in entries
                      if entry["name"] == ROUTE_SCRIPT)
        payload = patch_route_script(source)
        reports[name] = PATCHER.patch_image(name, {ROUTE_SCRIPT: payload})
        members[name] = (IMAGE_WORK / name).read_bytes()
    return reports


def main() -> None:
    pinned = (
        (BASE, BASE_SHA256, "accepted V88 package"),
        (V98_SYSTEM, V98_SYSTEM_SHA256, "validated V98 system"),
        (V98_APK, V98_APK_SHA256, "validated V98 APK"),
        (V98_LOGO, V98_LOGO_SHA256, "validated black-slot logo"),
    )
    for path, expected, label in pinned:
        if not path.is_file() or sha256(path) != expected:
            raise RuntimeError(f"{label} is missing or drifted: {path}")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Accepted V88 package failed CRC")
        members = {name: archive.read(name) for name in FIRMWARE_FILES}
    base_hashes = {name: sha256_bytes(data) for name, data in members.items()}

    members["lk.bin"], lk_report = patch_lk(members["lk.bin"])
    image_reports = patch_boot_images(members)
    members["logo.bin"] = V98_LOGO.read_bytes()
    members["system.img"] = V98_SYSTEM.read_bytes()

    changed = [
        name for name in FIRMWARE_FILES
        if sha256_bytes(members[name]) != base_hashes[name]
    ]
    expected_changed = ["lk.bin", "boot.img", "recovery.img", "logo.bin", "system.img"]
    if changed != expected_changed:
        raise RuntimeError(f"Unexpected V98 partition delta: {changed}")

    selected = v90.v88.v87.v86.v85.parse_selected(
        members["MT6582_Android_scatter.txt"])
    if selected != EXPECTED_SELECTED or any(
            name not in members for name in selected.values()):
        raise RuntimeError("Unexpected V98 full-package partition selection")

    manifest = {
        "package": "y2-v98-boot-presentation-innioasis-full",
        "firmware_build": "y2-v98-boot-presentation",
        "status": "offline-only; not authorized for device use",
        "base": {"file": BASE.name, "sha256": BASE_SHA256,
                 "physical_status": "V88 accepted"},
        "repair": {
            "lk": "both LK backlight enables suppressed; panel stays dark",
            "android": "39 animation frames preload before the overlay appears",
            "handoff": "overlay releases only after the Rockbox root menu draw",
            "rockbox": "native boot/title logo suppressed on Android",
            "route_timing": "Rockbox animation owner starts before boot completion",
        },
        "lk_patches": lk_report,
        "boot_image_patches": image_reports,
        "deferred": [
            "power-button hold/lock and full-wheel unlock",
            "Wi-Fi",
            "public update-safe installer",
        ],
        "physical_write_policy": {
            "ordinary_innioasis_updater": "forbidden",
            "required_writer": "guarded single-process writer",
            "authorization": "separate explicit approval required",
        },
        "full_package_selected_partitions": selected,
        "selected_partition_count": len(selected),
        "changed_from_v88": changed,
        "component_sha256": {
            "apk": V98_APK_SHA256,
            "logo.bin": V98_LOGO_SHA256,
            "system.img": V98_SYSTEM_SHA256,
        },
        "image_sha256": {
            name: sha256_bytes(data) for name, data in sorted(members.items())
            if name != "MT6582_Android_scatter.txt"
        },
        "physical_status": "not physically tested or accepted",
    }
    readme = (
        "Y2 V98 - FOCUSED BOOT PRESENTATION REPAIR\n\n"
        "LOCAL TEST ARTIFACT. NOT AUTHORIZED FOR DEVICE USE.\n\n"
        "V98 addresses the failed V97 no-button visual gate: LK keeps the "
        "backlight off, Android preloads and continues the SPYCE animation, "
        "and Rockbox releases that overlay only after its root menu is drawn. "
        "The native Rockbox title frame is suppressed on Android.\n\n"
        "The ordinary InnioasisUpdater path is forbidden. A physical write "
        "requires the separately validated guarded writer and explicit "
        "operator approval.\n"
    ).encode("utf-8")
    members["V98-READ-ME-FIRST.txt"] = readme
    members["y2-v98-boot-presentation-innioasis-full.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "changed_from_v88": changed,
        "image_sha256": manifest["image_sha256"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
