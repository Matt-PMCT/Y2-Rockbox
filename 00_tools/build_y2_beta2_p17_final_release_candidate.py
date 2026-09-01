#!/usr/bin/env python3
"""Reconstruct the exact physically accepted Beta V2 runtime package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
WORKSPACE = ROOT.parents[1]
P15_WORKTREE = WORKSPACE / "agent-worktrees/P15-stock-overlay-final"
BASE = Path(os.environ.get(
    "Y2_P17_P15_V2_BASE",
    str(P15_WORKTREE / "build-intermediates"
        / "beta2-p15-stock-overlay-regression-v2-p14-base-test.zip"),
)).expanduser().resolve()
BASE_SHA256 = "abcc0fe6bd61bd7ccfa805e76718cacf852d867f8d85c69afa493b405e36bad5"
ACCEPTED = Path(os.environ.get(
    "Y2_P17_ACCEPTED_PACKAGE",
    str(P15_WORKTREE / "build-intermediates"
        / "beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip"),
)).expanduser().resolve()
ACCEPTED_SHA256 = "d6c9319550b681db007ca0bd86f0ae4fa998b8b54e57db0d66796deb87983ba5"
OUT = WORK / "beta2-p17-final-release-candidate.zip"
OUT_SHA = WORK / "beta2-p17-final-release-candidate.zip.sha256.txt"
REPORT = WORK / "beta2-p17-final-release-candidate-build.json"
IMAGE_WORK = WORK / "beta2-p17-final-release-candidate-images"
BRANCH = "beta2/16-final-release-evidence"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
LOCKED_P15_BUILD_PARENT = "38945ce096aa701137eb80d8d3a36c507a2a28ec"
LOCKED_P15_ACCEPTED_MAIN = "2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33"


def load_p15():
    WORK.mkdir(parents=True, exist_ok=True)
    path = ROOT / "00_tools/build_y2_beta2_p15_stock_overlay_regression_v3.py"
    spec = importlib.util.spec_from_file_location("p17_p15_builder", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


P15 = load_p15()


def sha256_file(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def require_file(path: Path, expected: str, label: str) -> None:
    if not path.is_file():
        raise RuntimeError(f"missing {label}: {path}")
    actual = sha256_file(path)
    if actual != expected:
        raise RuntimeError(f"{label} hash mismatch: {actual}")


def exact_manifest(image_reports: dict[str, object], members: dict[str, bytes]) -> dict[str, object]:
    return {
        "package": P15.STEM,
        "release": "Beta V2",
        "priority": "P15",
        "branch": "beta2/04-rockbox-stock-overlay-suppression",
        "iteration": "v3-active-rockbox-usb-hidden-stock-suppression",
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": LOCKED_P15_BUILD_PARENT,
        "accepted_main": LOCKED_P15_ACCEPTED_MAIN,
        "rockbox_submodule_commit": EXPECTED_SUBMODULE,
        "base": {
            "name": "beta2-p15-stock-overlay-regression-v2-p14-base-test.zip",
            "sha256": P15.BASE_SHA256,
            "physical_result": "V2 clean return/unplug; active USB overlay failed",
        },
        "root_cause": (
            "The Overlay V7 guard force-stopped hidden Stock only on the first "
            "USB disconnect edge. Later media broadcasts could restart "
            "Y1Application/StateBarService while the Rockbox cable-session latch "
            "remained active."
        ),
        "changes": [
            "check for the vendor process before the SystemUI USB activity is exposed",
            "force-stop it whenever it reappears throughout the latched Rockbox USB session",
            "retain suppression through the five-poll physical-disconnect rearm window",
            "leave Stock-route USB behavior and the accepted V2 return broker untouched",
        ],
        "changed_partitions_from_v2": ["boot.img", "recovery.img"],
        "changed_ramdisk_members_from_v2": [P15.USB_GUARD],
        "preserved_from_v2": [
            P15.PRESENTATION_GUARD, "system.img", "cache.img", "userdata.img",
            "lk.bin", "logo.bin",
        ],
        "image_reports": image_reports,
        "image_sha256": {
            name: P15.digest(members[name]) for name in P15.FIRMWARE_FILES
        },
        "physical_gate": [
            "active Rockbox USB Storage shows no upper-right artifacts",
            "USB disable, attached wait, unplug and reconnect retain V2 clean behavior",
            "Stock USB remains clean and unchanged",
            "three consecutive cold Volume-Down Boot Settings entries complete without a loop",
            "saved Stock/Rockbox dispatch, P14 presentation and sleep/wake remain clean",
        ],
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }


def main() -> None:
    if git("rev-parse", "--abbrev-ref", "HEAD") != BRANCH:
        raise RuntimeError(f"P17 must build on {BRANCH}")
    subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"],
        check=True,
    )
    submodule = git("rev-parse", "HEAD", cwd=ROOT / P15.SUBMODULE)
    if submodule != EXPECTED_SUBMODULE:
        raise RuntimeError(f"Rockbox submodule drifted: {submodule}")
    require_file(BASE, BASE_SHA256, "locked P15 V2 base")
    require_file(ACCEPTED, ACCEPTED_SHA256, "physically accepted P15 V3 package")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("locked P15 V2 base failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
    base = dict(members)

    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    P15.PATCHER.OUT = IMAGE_WORK
    P15.PATCHER.CPIO_MTIME = P15.CPIO_MTIME
    image_reports: dict[str, object] = {}
    for image_name in ("boot.img", "recovery.img"):
        image_path = IMAGE_WORK / image_name
        image_path.write_bytes(members[image_name])
        entries, *_ = P15.PATCHER.ramdisk(image_path.read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        image_reports[image_name] = P15.PATCHER.patch_image(
            image_name,
            {P15.USB_GUARD: P15.patch_usb_guard(source[P15.USB_GUARD])},
        )
        members[image_name] = image_path.read_bytes()

    changed = [
        name for name in P15.FIRMWARE_FILES if members[name] != base[name]
    ]
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected final partition delta: {changed}")

    members["BETA2-P15-STOCK-OVERLAY-REGRESSION-V3-READ-ME-FIRST.txt"] = (
        "Y2 Beta V2 P15 V3 active Rockbox USB suppression\n"
        "Only the boot/recovery USB guard changes from rejected P15 V2.\n"
        "This is a focused physical-test candidate, not a Beta release.\n"
    ).encode("utf-8")
    manifest_name = f"{P15.STEM}-test.json"
    members[manifest_name] = (
        json.dumps(exact_manifest(image_reports, members), indent=2, sort_keys=True)
        + "\n"
    ).encode("utf-8")

    P15.deterministic_zip(OUT, members)
    output_sha = sha256_file(OUT)
    if output_sha != ACCEPTED_SHA256:
        raise RuntimeError(f"final reconstruction drifted: {output_sha}")
    if OUT.read_bytes() != ACCEPTED.read_bytes():
        raise RuntimeError("SHA-256 matched but final bytes differ")

    OUT_SHA.write_text(f"{output_sha}  {OUT.name}\n", encoding="ascii")
    report = {
        "status": "pass-byte-identical-physically-accepted-candidate",
        "output": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": output_sha,
        "accepted_input": str(ACCEPTED),
        "accepted_sha256": ACCEPTED_SHA256,
        "base": str(BASE),
        "base_sha256": BASE_SHA256,
        "branch_head": git("rev-parse", "HEAD"),
        "accepted_main": git("rev-parse", "main"),
        "rockbox_submodule": submodule,
        "device_accessed": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
