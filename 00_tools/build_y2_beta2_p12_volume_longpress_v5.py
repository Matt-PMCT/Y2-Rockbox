#!/usr/bin/env python3
"""Build P12 V5 with explicit screen-off hold delivery on the P11 base."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V4_PATH = ROOT / "00_tools/build_y2_beta2_p12_volume_longpress_v4.py"
SPEC = importlib.util.spec_from_file_location("p12_v4_builder", V4_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load P12 V4 builder")
V4 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V4)
BASE = V4.BASE

WORK = ROOT / "build-intermediates"
VERSION = "beta2-p12-volume-longpress-v5"
STEM = f"{VERSION}-p11-base"
APK_DIR = WORK / f"rockbox-android-y2-{VERSION}"
MONITOR = APK_DIR / "y2_volume_hold"
OUT_DIR = WORK / f"{VERSION}-system"
OUT = WORK / f"{STEM}-test.zip"
REPORT = WORK / f"{STEM}-build.json"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
SUBMODULE_COMMIT = "52f6936ad2df2a99a385b960fed99be2ac455e51"

for module in (V4, V4.V3):
    module.VERSION = VERSION
    module.STEM = STEM
    module.APK_DIR = APK_DIR
    module.MONITOR = MONITOR
    module.OUT_DIR = OUT_DIR
    module.OUT = OUT
    module.REPORT = REPORT
    module.OUT_SHA = OUT_SHA
    module.SUBMODULE_COMMIT = SUBMODULE_COMMIT

BASE.APK_DIR = APK_DIR
BASE.APK = APK_DIR / f"rockbox-y2-{VERSION}.apk"
BASE.FULL = APK_DIR / f"rockbox-y2-{VERSION}-full.zip"
BASE.OUT_DIR = OUT_DIR
BASE.STEM = STEM
BASE.OUT = OUT
BASE.OUT_SHA = OUT_SHA
BASE.REPORT = REPORT
BASE.EXPECTED_SUBMODULE = SUBMODULE_COMMIT


def finalize_v5_metadata() -> None:
    manifest_name = f"{STEM}-test.json"
    readme = "BETA2-P12-VOLUME-LONGPRESS-V5-READ-ME-FIRST.txt"
    with zipfile.ZipFile(OUT) as archive:
        members = {name: archive.read(name) for name in archive.namelist()}
    manifest = json.loads(members[manifest_name])
    manifest["iteration"] = "v5-explicit-screen-off-hold-on-passed-p11"
    manifest["status"] = "physical-test candidate; not a Beta release"
    manifest["changes"] = [
        "accepted P11 runtime and resource archive retained",
        "awake P12 short and held behavior retained",
        "root monitor reads only mtk-kpd event0 without EVIOCGRAB",
        "650 ms raw hold targets the explicit Rockbox manifest receiver",
        "receiver holds a short partial wake lock during delivery",
        "current boot, Rockbox route, screen-off, playback and option gates retained",
        "initial Android volume step is restored before exactly one Previous/Next",
        "monitor transport diagnostics persist on removable storage",
        "Stock route does not start the monitor",
    ]
    manifest["physical_status"] = "not yet physically tested"
    for old_name in tuple(members):
        if old_name.startswith("BETA2-P12-VOLUME-LONGPRESS-V") \
                and old_name.endswith("-READ-ME-FIRST.txt"):
            members.pop(old_name)
    members[manifest_name] = (json.dumps(manifest, indent=2) + "\n").encode()
    members[readme] = (
        "Y2 BETA v1.2.0 P12 - VOLUME LONG-PRESS TRACK SKIP V5\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "V5 replaces V4's unproven implicit transport with an explicit "
        "manifest receiver, wake lock and persistent transport diagnostics.\n"
    ).encode()
    BASE.deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = BASE.sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{BASE.sha256(OUT)} *{OUT.name}\n", encoding="ascii")


if __name__ == "__main__":
    BASE.main()
    finalize_v5_metadata()
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": BASE.sha256(OUT),
        "apk_sha256": BASE.sha256(BASE.APK),
        "monitor_sha256": BASE.sha256(MONITOR),
        "device_action": "none",
    }, indent=2))
