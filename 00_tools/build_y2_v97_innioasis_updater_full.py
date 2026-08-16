#!/usr/bin/env python3
"""Build the offline-only V97 integrated physical-test firmware package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = (
    ROOT / "local-inputs" / "firmware" / "released-v88"
    / "Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip"
)
BASE_SHA256 = "40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE"
V97_SYSTEM = WORK / "y2-rockbox-system-prototype-v97-integrated-fixes" / "system.img"
V97_SYSTEM_SHA256 = "F9E374E029F9C226628152EC8F67AB1C25162D3FA2F328D72C7D32525BBF915E"
V97_APK = (
    WORK / "rockbox-android-y2-v97-integrated-fixes"
    / "rockbox-y2-v97-integrated-fixes.apk"
)
V97_APK_SHA256 = "C3075ABC3DD1706CC507860E4DD8B75B0D47BC75A17108AA5ACB1452DCDC14A5"
V97_LOGO = WORK / "y2-v97-integrated-fixes-branding" / "logo.bin"
V97_LOGO_SHA256 = "59F0B0B7C85EF2C1FC40AF58501CCD6195611F579EA1349A4E39316F29018E0E"
V97_BROKER = ROOT / "00_tools" / "y2_v96_boot_save_broker.sh"
V97_BROKER_SHA256 = "AB757062D1C79F00A3E5B8ABA33CE09ED954971E508BDD9A24D62C46CA736A17"
OUT = WORK / "y2-v97-integrated-fixes-innioasis-full.zip"
OUT_SHA = WORK / "y2-v97-integrated-fixes-innioasis-full.zip.sha256.txt"
ZIP_TIMESTAMP = (2026, 8, 7, 7, 0, 0)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v90 = load("v90_full_builder", ROOT / "00_tools" / "build_y2_v90_innioasis_updater_full.py")
FIRMWARE_FILES = v90.FIRMWARE_FILES
EXPECTED_SELECTED = v90.EXPECTED_SELECTED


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


def main() -> None:
    pinned = (
        (BASE, BASE_SHA256, "accepted V88 package"),
        (V97_SYSTEM, V97_SYSTEM_SHA256, "validated V97 system"),
        (V97_APK, V97_APK_SHA256, "validated V97 APK"),
        (V97_LOGO, V97_LOGO_SHA256, "validated V97 logo"),
        (V97_BROKER, V97_BROKER_SHA256, "retained V96 broker"),
    )
    for path, expected, label in pinned:
        if not path.is_file() or sha256(path) != expected:
            raise RuntimeError(f"{label} is missing or drifted: {path}")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Accepted V88 package failed CRC")
        members = {name: archive.read(name) for name in FIRMWARE_FILES}
    base_hashes = {name: sha256_bytes(data) for name, data in members.items()}
    members["system.img"] = V97_SYSTEM.read_bytes()
    members["logo.bin"] = V97_LOGO.read_bytes()
    changed = [
        name for name in FIRMWARE_FILES
        if sha256_bytes(members[name]) != base_hashes[name]
    ]
    if changed != ["logo.bin", "system.img"]:
        raise RuntimeError(f"Unexpected V97 partition delta: {changed}")

    selected = v90.v88.v87.v86.v85.parse_selected(
        members["MT6582_Android_scatter.txt"])
    if selected != EXPECTED_SELECTED or any(
            name not in members for name in selected.values()):
        raise RuntimeError("Unexpected V97 full-package partition selection")

    manifest = {
        "package": "y2-v97-integrated-fixes-innioasis-full",
        "firmware_build": "y2-v97-integrated-fixes",
        "status": "offline-only; not authorized for device use",
        "base": {"file": BASE.name, "sha256": BASE_SHA256,
                 "physical_status": "V88 accepted"},
        "changes": {
            "boot_presentation": (
                "normal MTK logo slots are black; Android animation continues "
                "in the route shield until the destination is visible"
            ),
            "usb": "Stock first-connect directly requests UsbStorageActivity",
            "runtime": [
                "retained time/date and wheel haptic repairs",
                "Bluetooth/A2DP and PictureFlow qualification",
                "direct Now Playing root navigation",
                "optional volume long-press track skip",
                "FM component-probing launcher",
            ],
            "deferred": [
                "power-button hold/lock and full-wheel unlock",
                "Wi-Fi",
                "public update-safe installer",
            ],
        },
        "physical_write_policy": {
            "ordinary_innioasis_updater": "forbidden",
            "required_writer": "guarded single-process writer",
            "authorization": "separate explicit approval required",
        },
        "full_package_selected_partitions": selected,
        "selected_partition_count": len(selected),
        "changed_from_v88": changed,
        "component_sha256": {
            "apk": V97_APK_SHA256, "broker": V97_BROKER_SHA256,
            "logo.bin": V97_LOGO_SHA256, "system.img": V97_SYSTEM_SHA256,
        },
        "image_sha256": {
            name: sha256_bytes(data) for name, data in sorted(members.items())
            if name != "MT6582_Android_scatter.txt"
        },
        "physical_status": "not physically tested or accepted",
    }
    readme = (
        "Y2 V97 - INTEGRATED FIXES - OFFLINE FULL FIRMWARE PAYLOAD\n\n"
        "LOCAL TEST ARTIFACT. NOT AUTHORIZED FOR DEVICE USE.\n\n"
        "Relative to the physically accepted V88 firmware, this candidate changes "
        "only logo.bin and system.img. The normal pre-animation logo slots are "
        "black; charging and error logo assets remain exact. The Android app is "
        "V97 with the integrated boot-handoff, first-connect USB, navigation, "
        "optional volume long-press, FM and retained runtime feature work.\n\n"
        "The ordinary InnioasisUpdater path is forbidden. A future physical write "
        "requires the separately validated guarded single-process writer and "
        "separate explicit operator approval. Building this archive does not "
        "authorize opening an updater, connecting the Y2, or writing a partition.\n"
    ).encode("utf-8")
    members["V97-READ-ME-FIRST.txt"] = readme
    members["y2-v97-integrated-fixes-innioasis-full.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT), "changed_from_v88": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
