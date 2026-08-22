#!/usr/bin/env python3
"""Build the provisional Beta 2 P05 volume-long-press V1 test package."""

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
V99_PACKAGE = WORK / "y2-v99-runtime-completion-innioasis-full.zip"
V99_APK = (
    WORK / "rockbox-android-y2-v99-runtime-completion"
    / "rockbox-y2-v99-runtime-completion.apk"
)
V99_SYSTEM = (
    WORK / "y2-rockbox-system-prototype-v99-runtime-completion" / "system.img"
)
APK_DIR = WORK / "rockbox-android-y2-beta2-p05-volume-longpress-v1"
APK = APK_DIR / "rockbox-y2-beta2-p05-volume-longpress-v1.apk"
OUT = WORK / "y2-beta2-p05-volume-longpress-v1-innioasis-full.zip"
OUT_SHA = OUT.with_suffix(OUT.suffix + ".sha256.txt")
MANIFEST_NAME = "y2-beta2-p05-volume-longpress-v1-innioasis-full.json"
README_NAME = "P05-V1-READ-ME-FIRST.txt"
ZIP_TIMESTAMP = (2026, 8, 21, 13, 45, 0)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v99 = load("p05_v99_builder", ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py")
FIRMWARE_FILES = v99.FIRMWARE_FILES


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
        raise RuntimeError(f"P05 ZIP CRC failed at {bad}")


def main() -> None:
    for path, label in (
        (BASE, "accepted V88 package"),
        (V99_PACKAGE, "fresh P05-branch V99-derived package"),
        (V99_APK, "fresh P05-branch APK"),
        (V99_SYSTEM, "fresh P05-branch system image"),
    ):
        if not path.is_file():
            raise RuntimeError(f"Missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Accepted V88 package drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Accepted V88 package failed CRC")
        base = {name: archive.read(name) for name in FIRMWARE_FILES}
    with zipfile.ZipFile(V99_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Fresh P05-branch package failed CRC")
        members = {name: archive.read(name) for name in FIRMWARE_FILES}

    if members["system.img"] != V99_SYSTEM.read_bytes():
        raise RuntimeError("P05 system image differs from packaged system.img")
    changed = [name for name in FIRMWARE_FILES if members[name] != base[name]]
    expected_changed = ["boot.img", "recovery.img", "logo.bin", "system.img"]
    if changed != expected_changed or members["lk.bin"] != base["lk.bin"]:
        raise RuntimeError(f"Unexpected P05 partition delta: {changed}")

    selected = v99.v98.v90.v88.v87.v86.v85.parse_selected(
        members["MT6582_Android_scatter.txt"]
    )
    if selected != v99.EXPECTED_SELECTED:
        raise RuntimeError("P05 scatter selection drifted")

    APK_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(V99_APK, APK)

    manifest = {
        "package": "y2-beta2-p05-volume-longpress-v1-innioasis-full",
        "priority": "P05",
        "original_gate": 12,
        "status": "provisional focused physical-test candidate",
        "integration_status": "behind P01-P04; not eligible for final acceptance",
        "superproject_source_commit": "c056d695f69c05db69eeccf4cf138dc26cd59d70",
        "rockbox_source_commit": "a5a25dbee5ef4d0bbd6aecd5447cb8dafcf78ad4",
        "base": {
            "file": BASE.name,
            "sha256": BASE_SHA256,
            "physical_status": "V88 accepted historical base",
        },
        "inherited_runtime_identity": (
            "V99 snapshot application/marker identity; exact P05 package hash "
            "is authoritative for this focused test"
        ),
        "p05_contract": [
            "setting remains under Playback Settings and defaults off",
            "disabled short and long presses remain volume-only",
            "enabled short presses change volume once",
            "enabled Volume Up hold emits exactly one Next action",
            "enabled Volume Down hold emits exactly one Previous action",
            "later repeats and release cannot duplicate or stick input",
        ],
        "full_package_selected_partitions": selected,
        "selected_partition_count": len(selected),
        "changed_from_v88": changed,
        "component_sha256": {
            "apk": sha256(APK),
            "system.img": sha256(V99_SYSTEM),
        },
        "image_sha256": {
            name: sha256_bytes(data)
            for name, data in sorted(members.items())
            if name != "MT6582_Android_scatter.txt"
        },
        "device_action": "none",
        "physical_status": "not physically tested or accepted",
    }
    readme = (
        "Y2 BETA 2 P05 V1 - VOLUME LONG-PRESS TRACK SKIP\n\n"
        "PROVISIONAL FOCUSED TEST ARTIFACT. NOT A RELEASE CANDIDATE.\n\n"
        "This package is built from the P05 isolated branch and remains behind "
        "P01-P04. Use only after offline guarded-writer binding and separate "
        "explicit approval for the exact physical step.\n"
    ).encode("utf-8")
    members[README_NAME] = readme
    members[MANIFEST_NAME] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    deterministic_zip(OUT, members)
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "apk": str(APK),
        "apk_sha256": sha256(APK),
        "system_img": str(V99_SYSTEM),
        "system_sha256": sha256(V99_SYSTEM),
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "package_sha256": sha256(OUT),
        "changed_from_v88": changed,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
