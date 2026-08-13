#!/usr/bin/env python3
"""Build the offline-only V96 full firmware package."""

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
BASE_SHA256 = (
    "40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE"
)
V96_SYSTEM = (
    WORK / "y2-rockbox-system-prototype-v96-save-readiness" / "system.img"
)
V96_SYSTEM_SHA256 = (
    "64988D9A18713D06E639DF6A68674F0827CBD82E4B242E9455A6BD87C82D5FF4"
)
V96_APK = (
    WORK / "rockbox-android-y2-v96-save-readiness"
    / "rockbox-y2-v96-save-readiness.apk"
)
V96_APK_SHA256 = (
    "1864BC54F679E2E85381BF7D027D1BA22DF854690A6A4518ABEC310626DB9FFB"
)
V96_BROKER = ROOT / "00_tools" / "y2_v96_boot_save_broker.sh"
V96_BROKER_SHA256 = (
    "AB757062D1C79F00A3E5B8ABA33CE09ED954971E508BDD9A24D62C46CA736A17"
)
OUT = WORK / "y2-v96-save-readiness-innioasis-full.zip"
OUT_SHA = WORK / "y2-v96-save-readiness-innioasis-full.zip.sha256.txt"
ZIP_TIMESTAMP = (2026, 8, 6, 18, 0, 0)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v90 = load(
    "v90_full_builder",
    ROOT / "00_tools" / "build_y2_v90_innioasis_updater_full.py",
)
FIRMWARE_FILES = v90.FIRMWARE_FILES
EXPECTED_SELECTED = v90.EXPECTED_SELECTED


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def base_members() -> dict[str, bytes]:
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Physically accepted V88 base failed CRC")
        return {name: archive.read(name) for name in FIRMWARE_FILES}


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(
            path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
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
    pinned_inputs = (
        (BASE, BASE_SHA256, "physically accepted V88 full base"),
        (V96_SYSTEM, V96_SYSTEM_SHA256, "validated V96 system image"),
        (V96_APK, V96_APK_SHA256, "validated V96 APK"),
        (V96_BROKER, V96_BROKER_SHA256, "validated V96 broker"),
    )
    for path, expected, label in pinned_inputs:
        if not path.is_file() or sha256(path) != expected:
            raise RuntimeError(f"{label} is missing or drifted: {path}")

    members = base_members()
    base_hashes = {
        name: sha256_bytes(data)
        for name, data in members.items()
    }
    members["system.img"] = V96_SYSTEM.read_bytes()
    changed = [
        name for name in FIRMWARE_FILES
        if sha256_bytes(members[name]) != base_hashes[name]
    ]
    if changed != ["system.img"]:
        raise RuntimeError(f"Unexpected V96 partition delta: {changed}")

    selected = v90.v88.v87.v86.v85.parse_selected(
        members["MT6582_Android_scatter.txt"])
    if selected != EXPECTED_SELECTED:
        raise RuntimeError(f"Unexpected full-package selection: {selected}")
    if any(name not in members for name in selected.values()):
        raise RuntimeError("A selected full-package image is absent")

    manifest = {
        "package": "y2-v96-save-readiness-innioasis-full",
        "firmware_build": "y2-v96-save-readiness",
        "status": "offline-only; not authorized for device use",
        "base": {
            "file": BASE.name,
            "sha256": BASE_SHA256,
            "physical_status": "V88 accepted",
        },
        "repair": {
            "save_readiness": (
                "Save remains disabled until the real provider health probe "
                "publishes the exact current Linux boot ID"
            ),
            "provider_failure": "readiness withheld",
            "stale_boot_id": "readiness rejected",
            "save_transaction": "exact accepted V87 write/readback/ack/reboot",
            "native_geometry": "480x360",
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
            "apk": V96_APK_SHA256,
            "broker": V96_BROKER_SHA256,
            "system.img": V96_SYSTEM_SHA256,
        },
        "image_sha256": {
            name: sha256_bytes(data)
            for name, data in sorted(members.items())
            if name != "MT6582_Android_scatter.txt"
        },
        "physical_status": (
            "not physically tested or accepted; package construction does "
            "not authorize a device write"
        ),
    }
    readme = (
        "Y2 V96 - SAVE READINESS - OFFLINE FULL FIRMWARE PAYLOAD\n\n"
        "LOCAL OFFLINE ARTIFACT. NOT A PUBLIC BETA. NOT AUTHORIZED FOR "
        "DEVICE USE.\n\n"
        "This package uses the physically accepted V88 firmware as its exact "
        "base and changes only system.img. Its Rockbox APK is version code 96 "
        "with native 480x360 geometry. Save & Restart stays unavailable until "
        "the system broker proves provider readiness for the current Linux "
        "boot ID.\n\n"
        "The ordinary InnioasisUpdater path is forbidden because earlier logs "
        "proved that it scheduled unsafe protected-range cleanup. Any future "
        "physical write requires the separately validated guarded "
        "single-process writer and separate explicit approval.\n\n"
        "This archive contains the complete 12-partition firmware payload for "
        "offline validation only. Building or inspecting it does not authorize "
        "opening an updater, connecting the Y2, or writing any partition.\n"
    ).encode("utf-8")
    members["V96-READ-ME-FIRST.txt"] = readme
    members["y2-v96-save-readiness-innioasis-full.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    OUT_SHA.write_text(
        f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "selected_partitions": selected,
        "changed_from_v88": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
