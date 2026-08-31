#!/usr/bin/env python3
"""Package the no-runtime-delta P15 final cross-route regression candidate."""

from __future__ import annotations

import hashlib
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-p14-boot-presentation-v8-p12-base-test.zip"
BASE_MANIFEST = "beta2-p14-boot-presentation-v8-p12-base-test.json"
ACCEPTED_MANIFEST = (
    ROOT / "config/y2-beta2-p14-boot-presentation-v8-guarded-writer-package-manifest.json"
)
STEM = "beta2-p15-stock-overlay-regression-v1-p14-base"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
BRANCH = "beta2/04-rockbox-stock-overlay-suppression"
P14_ACCEPTED_SHA = "3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689"
INTEGRITY_V3_SHA = "0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C"
SUBMODULE = "11_rockbox_android/rockbox-y1"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
ZIP_TIMESTAMP = (2026, 8, 29, 12, 0, 0)
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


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
        raise RuntimeError(f"P15 package failed CRC at {bad}")


def main() -> None:
    if git("rev-parse", "--abbrev-ref", "HEAD") != BRANCH:
        raise RuntimeError(f"P15 must build on {BRANCH}")
    subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"],
        check=True,
    )
    head = git("rev-parse", "HEAD")
    main_commit = git("rev-parse", "main")
    submodule = git("rev-parse", "HEAD", cwd=ROOT / SUBMODULE)
    if submodule != EXPECTED_SUBMODULE:
        raise RuntimeError(f"P15 Rockbox submodule drifted: {submodule}")
    if not BASE.is_file():
        raise RuntimeError("fresh current-main P14 V8 package is missing")

    accepted = json.loads(ACCEPTED_MANIFEST.read_text(encoding="utf-8"))
    accepted_members = {
        item["name"]: item["sha256"].upper() for item in accepted["members"]
    }
    with zipfile.ZipFile(BASE) as archive:
        bad = archive.testzip()
        if bad is not None:
            raise RuntimeError(f"fresh P14 package failed CRC at {bad}")
        members = {name: archive.read(name) for name in archive.namelist()}
    p14 = json.loads(members[BASE_MANIFEST])
    if p14.get("build_parent_commit") != head:
        raise RuntimeError("fresh P14 package does not bind the current P15 head")
    if p14.get("accepted_main") != main_commit:
        raise RuntimeError("fresh P14 package does not bind current local main")

    drift = {}
    for name, expected in accepted_members.items():
        if name == BASE_MANIFEST:
            continue
        actual = digest(members[name]) if name in members else "MISSING"
        if actual != expected:
            drift[name] = {"expected": expected, "actual": actual}
    if drift:
        raise RuntimeError(f"P14 accepted payload drift: {drift}")

    image_sha = {name: digest(members[name]) for name in FIRMWARE_FILES}
    manifest = {
        "package": STEM,
        "release": "Beta v1.2.0",
        "priority": "P15",
        "original_gate": 4,
        "branch": BRANCH,
        "iteration": "v1-final-cross-route-regression",
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": head,
        "accepted_main": main_commit,
        "rockbox_submodule_commit": submodule,
        "accepted_integrity_v3_sha256": INTEGRITY_V3_SHA,
        "accepted_p14_physical_package_sha256": P14_ACCEPTED_SHA,
        "fresh_p14_current_main_package": {
            "name": BASE.name,
            "sha256": file_digest(BASE),
        },
        "runtime_delta_from_accepted_p14": [],
        "image_sha256": image_sha,
        "writer": p14["writer"],
        "physical_gate": [
            "no-button Rockbox clean fullscreen boot and responsive root",
            "Rockbox USB enable/eject/disable/unplug/reconnect lifecycle",
            "Volume-Up Stock clean boot, media scan and USB lifecycle",
            "Volume-Down Boot Settings selection and saved-route dispatch",
            "sleep/wake and basic input after every route handoff",
            "no Stock overlay, upper-right artifact, black stranding or Y1 crash popup",
        ],
        "installed_runtime": (
            "accepted P14 V8 payload is already installed; no reflash is required "
            "for this no-runtime-delta regression"
        ),
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }
    readme = (
        "Y2 Beta v1.2.0 P15 V1 final Stock-overlay/cross-route regression\n"
        "Runtime payload is byte-identical to physically accepted P14 V8.\n"
        "No reflash is required when that exact P14 V8 runtime remains installed.\n"
        "This is a focused physical-test candidate, not a Beta release.\n"
    ).encode("utf-8")
    members["BETA2-P15-STOCK-OVERLAY-REGRESSION-V1-READ-ME-FIRST.txt"] = readme
    members[f"{STEM}-test.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    deterministic_zip(OUT, members)
    output_sha = file_digest(OUT)
    OUT_SHA.write_text(f"{output_sha}  {OUT.name}\n", encoding="ascii")
    report = {
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": output_sha,
        "base_sha256": file_digest(BASE),
        "runtime_delta_from_accepted_p14": [],
        "main": main_commit,
        "head": head,
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
