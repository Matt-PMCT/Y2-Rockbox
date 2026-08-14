#!/usr/bin/env python3
"""Build the Beta 2 issue-01 boot-feedback v3 focused-test package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-01-boot-feedback-v2-focused-test.zip"
BASE_SHA256 = "1129D68507E8B3947455FEC03683511632A7DF6DE242E460581F6AB7510D44BF"
SYSTEM = WORK / "y2-rockbox-system-prototype-beta2v3-beta2-boot-v3" / "system.img"
APK = WORK / "rockbox-android-y2-beta2-boot-v3" / "rockbox-y2-beta2-boot-v3.apk"
IMAGE_WORK = WORK / "beta2-01-boot-feedback-v3-images"
OUT = WORK / "beta2-01-boot-feedback-v3-focused-test.zip"
OUT_SHA = WORK / "beta2-01-boot-feedback-v3-focused-test.zip.sha256.txt"
REPORT = WORK / "beta2-01-boot-feedback-v3-validation.json"
ZIP_TIMESTAMP = (2026, 8, 14, 0, 0, 0)
CPIO_MTIME = 1786604400


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v99 = load("beta2_boot_v3_v99", ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py")
PATCHER = v99.PATCHER
ROUTE_SCRIPT = v99.ROUTE_SCRIPT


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
            raise RuntimeError("V3 focused-test ZIP failed CRC")


def patch_route(data: bytes) -> bytes:
    text = data.decode("ascii")
    old_build = 'BUILD="y2-v99-runtime-completion"'
    if text.count(old_build) != 1:
        raise RuntimeError("V3 route build anchor drifted")
    text = text.replace(old_build, 'BUILD="y2-beta2-boot-v3"', 1)
    old = r'''            rockbox)
                if [ "$ROUTE_STORAGE_READY" -eq 1 ]; then
                    ROUTE_READINESS=1
                fi
                ;;
'''
    new = r'''            rockbox)
                ROUTE_READINESS=1
                ;;
'''
    if text.count(old) != 1:
        raise RuntimeError("V3 early shield readiness anchor drifted")
    text = text.replace(old, new, 1)
    text = text.replace(
        "Rockbox also requires writable primary storage",
        "Rockbox starts its animation owner at Android service readiness",
        1,
    )
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    reports: dict[str, object] = {}
    for name in ("boot.img", "recovery.img"):
        path = IMAGE_WORK / name
        path.write_bytes(members[name])
        entries, *_ = PATCHER.ramdisk(path.read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        reports[name] = PATCHER.patch_image(
            name, {ROUTE_SCRIPT: patch_route(source[ROUTE_SCRIPT])})
        members[name] = path.read_bytes()
    return reports


def main() -> None:
    for path, label in ((BASE, "v2 package"), (SYSTEM, "v3 system"), (APK, "v3 APK")):
        if not path.is_file():
            raise RuntimeError(f"Missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Immutable v2 package drifted")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("v2 package failed CRC")
        ignored = {
            "BETA2-01-BOOT-V2-READ-ME-FIRST.txt",
            "beta2-01-boot-feedback-v2-focused-test.json",
        }
        names = [name for name in archive.namelist() if name not in ignored]
        members = {name: archive.read(name) for name in names}
    base_hashes = {name: sha256_bytes(data) for name, data in members.items()}
    boot_reports = patch_boot_images(members)
    members["system.img"] = SYSTEM.read_bytes()
    changed = [name for name in names if sha256_bytes(members[name]) != base_hashes[name]]
    if changed != ["boot.img", "recovery.img", "system.img"]:
        raise RuntimeError(f"Unexpected v3 delta from v2: {changed}")
    manifest = {
        "package": "beta2-01-boot-feedback-v3-focused-test",
        "branch": "beta2/01-boot-feedback-presentation",
        "iteration": "v3",
        "status": "offline focused-test candidate; not a Beta 2 release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "immediate feedback passed; presentation failed"},
        "changes": [
            "start the Rockbox animation shield at Android service readiness",
            "load all 117 SPYCE frames and continue by elapsed boot phase",
            "hold full brightness and keep the screen awake during the shield",
            "remove the six-second timeout relaunch and preserve one activity owner",
            "retain shield until the Rockbox root-ready signal and second haptic",
        ],
        "preserved": [
            "v2 LK immediate haptic and backlight patch",
            "v2 MTK first-frame logo slots",
            "Volume-Up, Volume-Down and both-volume route behavior",
            "preloader, LK, logo and partition layout",
        ],
        "known_limit": (
            "The pre-Android interval remains a static first frame because the repository "
            "contains no Y2 LK/kernel display source for a safe early frame animator."
        ),
        "boot_image_patches": boot_reports,
        "changed_from_v2": changed,
        "apk_sha256": sha256(APK),
        "system_sha256": sha256(SYSTEM),
        "image_sha256": {name: sha256_bytes(data) for name, data in sorted(members.items())
                         if name != "MT6582_Android_scatter.txt"},
        "device_action": "none",
    }
    members["BETA2-01-BOOT-V3-READ-ME-FIRST.txt"] = (
        "BETA 2 ISSUE 01 - BOOT FEEDBACK V3 FOCUSED TEST\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA 2 RELEASE.\n"
        "V3 targets the Android-to-Rockbox animation handoff while preserving "
        "the physically tested v2 LK feedback.\n"
    ).encode("utf-8")
    members["beta2-01-boot-feedback-v3-focused-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    deterministic_zip(OUT, members)
    manifest["package_sha256"] = sha256(OUT)
    manifest["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({"zip": str(OUT), "bytes": OUT.stat().st_size,
                      "sha256": sha256(OUT), "changed_from_v2": changed,
                      "device_action": "none"}, indent=2))


if __name__ == "__main__":
    main()
