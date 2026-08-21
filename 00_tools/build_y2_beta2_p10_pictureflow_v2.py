#!/usr/bin/env python3
"""Package the latest-main integrated P10 PictureFlow V2 test build."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
SOURCE = WORK / "y2-v99-runtime-completion-innioasis-full.zip"
SOURCE_SHA256 = "98A1677F25D8DEC55F2F68D82E3D86E00D896B06EB0DCEE277FD1AED4A29E883"
ACCEPTED_MANIFEST = ROOT / "config/y2-v99-guarded-writer-package-manifest.json"
ACCEPTED_P09_SHA256 = "C292903FE4DA480E956062927BF5DC45AE7F84EF617ED8A1A55F909742B97E0E"
EXPECTED_SYSTEM_SHA256 = "517E357F4D028BBDF458BC7DD858811F407F05F53838DD2A6E716901BD1274D8"
EXPECTED_APK_SHA256 = "84D9D5014A826F92F8AD85373AF963C13106D98441DBC7D883B6A097E9D6556E"
STEM = "beta2-p10-pictureflow-v2-integrated"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
ZIP_TIMESTAMP = (2026, 8, 21, 8, 0, 0)
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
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
        bad = archive.testzip()
    if bad is not None:
        raise RuntimeError(f"P10 candidate ZIP CRC failed at {bad}")


def main() -> None:
    if not SOURCE.is_file() or sha256_file(SOURCE) != SOURCE_SHA256:
        raise RuntimeError("fresh integrated P10 source package is missing or drifted")
    accepted = json.loads(ACCEPTED_MANIFEST.read_text(encoding="utf-8"))
    if accepted["output"]["sha256"].upper() != ACCEPTED_P09_SHA256:
        raise RuntimeError("accepted P09 manifest package identity drifted")
    accepted_members = {
        item["name"]: item["sha256"].upper() for item in accepted["members"]
    }

    with zipfile.ZipFile(SOURCE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("fresh integrated source package failed CRC")
        members = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_hashes = {name: sha256_bytes(data) for name, data in members.items()}
    if image_hashes["system.img"] != EXPECTED_SYSTEM_SHA256:
        raise RuntimeError("integrated P10 system image drifted")
    changed = [
        name for name in FIRMWARE_FILES
        if image_hashes[name] != accepted_members.get(name, "")
    ]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected delta from accepted P09: {changed}")

    manifest = {
        "package": f"{STEM}-test",
        "release": "Beta v1.2.0",
        "priority": "P10",
        "original_gate": 8,
        "branch": "beta2/08-pictureflow-cache-artwork",
        "iteration": "v2-integrated",
        "status": "physical-test candidate; not a Beta release",
        "accepted_main_baseline": "3c1c0ba2454f09303642b81b4d39c8db2ef2522f",
        "integration_setup_commit": "7e527063e6c25c76248f10361a4de8e8a1b1e3df",
        "pictureflow_source_commit": "7148c7c4cec5988d4aa3d2edac6c62a844631ea4",
        "accepted_p09": {
            "package_sha256": ACCEPTED_P09_SHA256,
            "physical_result": "passed and merged",
        },
        "fresh_source_package_sha256": SOURCE_SHA256,
        "changed_from_accepted_p09": changed,
        "changes": [
            "PFRAW v6 magic, exact payload length and CRC32 validation",
            "real-cover on-demand recovery without caching transient placeholders",
            "complete visible-window residency and retention while scrolling",
            "full-frame serialization against background buflib eviction",
            "bounded PictureFlow cache diagnostics and corrupt-cache recovery",
        ],
        "component_sha256": {
            "apk": EXPECTED_APK_SHA256,
            "system.img": EXPECTED_SYSTEM_SHA256,
        },
        "image_sha256": image_hashes,
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }
    members[f"{STEM}-test.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")
    members["BETA2-P10-PICTUREFLOW-V2-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 P10 - PICTUREFLOW CACHE/ARTWORK V2 INTEGRATED TEST\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Built from accepted P01-P09 main. Only system.img differs from the "
        "physically accepted P09 package. Allow the first PictureFlow cache-v6 "
        "rebuild to finish, then test slow/fast scrolling, revisit stability, "
        "manual cache rebuild, reopen and cold restart.\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256_file(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(
        f"{report['package_sha256']} *{OUT.name}\n", encoding="ascii"
    )
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": report["package_sha256"],
        "changed_from_accepted_p09": changed,
        "system_sha256": image_hashes["system.img"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
