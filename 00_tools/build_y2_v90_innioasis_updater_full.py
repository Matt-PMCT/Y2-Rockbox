#!/usr/bin/env python3
"""Build the local-only V90 feature test package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "y2-v88-route-readback-repair-innioasis-full.zip"
BASE_SHA256 = (
    "40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE"
)
V90_SYSTEM = (
    WORK / "y2-rockbox-system-prototype-v90-time-seek-controls"
    / "system.img"
)
OUT = WORK / "y2-v90-time-seek-controls-innioasis-full.zip"
OUT_SHA = WORK / "y2-v90-time-seek-controls-innioasis-full.zip.sha256.txt"
ZIP_TIMESTAMP = (2026, 7, 30, 3, 0, 0)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v88 = load(
    "v88_full_builder",
    ROOT / "00_tools" / "build_y2_v88_innioasis_updater_full.py",
)
FIRMWARE_FILES = v88.FIRMWARE_FILES
EXPECTED_SELECTED = v88.EXPECTED_SELECTED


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
        return {
            name: archive.read(name)
            for name in FIRMWARE_FILES
        }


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
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Physically accepted V88 full base is missing or drifted")
    if not V90_SYSTEM.is_file():
        raise RuntimeError(f"V90 system image is missing: {V90_SYSTEM}")

    members = base_members()
    base_hashes = {
        name: sha256_bytes(data)
        for name, data in members.items()
    }
    members["system.img"] = V90_SYSTEM.read_bytes()
    changed = [
        name for name in FIRMWARE_FILES
        if sha256_bytes(members[name]) != base_hashes[name]
    ]
    if changed != ["system.img"]:
        raise RuntimeError(f"Unexpected V90 partition delta: {changed}")

    selected = v88.v87.v86.v85.parse_selected(
        members["MT6582_Android_scatter.txt"])
    if selected != EXPECTED_SELECTED:
        raise RuntimeError(f"Unexpected full-restore selection: {selected}")
    if any(name not in members for name in selected.values()):
        raise RuntimeError("A selected full-restore image is absent")

    manifest = {
        "package": "y2-v90-time-seek-controls-innioasis-full",
        "firmware_build": "y2-v90-time-seek-controls",
        "status": "local-only physical-test candidate",
        "base": {
            "file": BASE.name,
            "sha256": BASE_SHA256,
            "physical_status": "V88 accepted",
        },
        "changes": {
            "time_date": (
                "Android SET_TIME plus AlarmManager, strict validation, "
                "on-device result, and microSD diagnostics"
            ),
            "seek": (
                "pure held-DPAD repeat events plus stop-seek mappings for "
                "DPAD and media previous/next"
            ),
            "pictureflow": (
                "Y2 centre hold opens PictureFlow Main Menu while centre "
                "short press retains normal selection"
            ),
            "bluetooth_settings": (
                "resolved Android intent with Y2 vendor component fallbacks, "
                "truthful failure UI, and microSD launch diagnostics"
            ),
            "manual_theme_install": (
                "physical gate for merging a complete .rockbox theme tree "
                "over USB storage and proving load plus reboot persistence"
            ),
            "controls": {
                "center": "Rockbox main menu",
                "wheel": "Now Playing volume",
                "previous_next_short": "track skip",
                "previous_next_hold": "backward/forward seek",
            },
        },
        "mode_required_by_installed_updater": "format-download",
        "full_restore_selected_partitions": selected,
        "selected_partition_count": len(selected),
        "changed_from_v88": changed,
        "image_sha256": {
            name: sha256_bytes(data)
            for name, data in sorted(members.items())
            if name != "MT6582_Android_scatter.txt"
        },
        "physical_gate": [
            "SET_TIME permission granted",
            "time and date change succeeds",
            "time and date persist across full power-off",
            "short previous and next still skip exactly once",
            "held previous and next seek and stop on release",
            "MacClassic and SNAZZ3 controls match",
            "centre hold opens PictureFlow Main Menu",
            "Bluetooth Settings opens and records the resolved route",
            "Bluetooth pairing, A2DP, reconnect and wired fallback recorded",
            "complete theme tree installs over USB and persists after reboot",
            "sleep, wake, playback and USB regression pass",
        ],
    }
    readme = (
        "Y2 V90 - LOCAL FEATURE TEST - FULL FLASH PACKAGE\n\n"
        "LOCAL PHYSICAL-TEST CANDIDATE. NOT A PUBLIC BETA.\n\n"
        "This package uses the physically accepted V88 firmware as its exact "
        "base and changes only system.img. V90 replaces V88's disabled time "
        "setter with Android's restricted system clock API, repairs held "
        "previous/next seek events, maps centre-hold to PictureFlow's own "
        "menu, and replaces the silent Bluetooth shell launch with a "
        "resolved Android intent plus Y2 fallbacks and diagnostics.\n\n"
        "Expected Now Playing controls: centre opens the Rockbox main menu; "
        "the wheel changes volume; short previous/next skips; held previous/"
        "next seeks; release stops seeking.\n\n"
        "The physical gate also covers Bluetooth pairing/audio/reconnect and "
        "manual installation of a complete .rockbox theme tree through USB "
        "storage. These remain unproved until the test is completed.\n\n"
        "This is a complete 12-partition package because InnioasisUpdater "
        "1.1.2 invokes SP Flash Tool in format-download mode. Back up all "
        "internal files before flashing. Follow "
        "00_project_docs/Y2_V90_TIME_DATE_AND_SEEK_CONTROLS_TEST.md and "
        "recover the V90 microSD marker after testing.\n"
    ).encode("utf-8")
    members["V90-READ-ME-FIRST.txt"] = readme
    members["y2-v90-time-seek-controls-innioasis-full.json"] = (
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
    }, indent=2))


if __name__ == "__main__":
    main()
