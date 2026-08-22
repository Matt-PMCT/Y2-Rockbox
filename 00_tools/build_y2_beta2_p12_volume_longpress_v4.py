#!/usr/bin/env python3
"""Build P12 V4 with one JNI-complete native library on the P11 base."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V3_PATH = ROOT / "00_tools/build_y2_beta2_p12_volume_longpress_v3.py"
SPEC = importlib.util.spec_from_file_location("p12_v3_builder", V3_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load P12 V3 builder")
V3 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(V3)
BASE = V3.BASE

WORK = ROOT / "build-intermediates"
VERSION = "beta2-p12-volume-longpress-v4"
STEM = f"{VERSION}-p11-base"
APK_DIR = WORK / f"rockbox-android-y2-{VERSION}"
MONITOR = APK_DIR / "y2_volume_hold"
OUT_DIR = WORK / f"{VERSION}-system"
OUT = WORK / f"{STEM}-test.zip"
REPORT = WORK / f"{STEM}-build.json"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
SUBMODULE_COMMIT = "d2a12ce18bd81a6d321da02d5cf58cd694e5587d"
REQUIRED_JNI_SYMBOLS = (
    "Java_org_rockbox_RockboxFramebuffer_isVolumeLongPressSkipEnabled",
    "Java_org_rockbox_RockboxFramebuffer_dispatchSleepVolumeLongPress",
)

BASE.APK_DIR = APK_DIR
BASE.APK = APK_DIR / f"rockbox-y2-{VERSION}.apk"
BASE.FULL = APK_DIR / f"rockbox-y2-{VERSION}-full.zip"
BASE.OUT_DIR = OUT_DIR
BASE.STEM = STEM
BASE.OUT = OUT
BASE.OUT_SHA = OUT_SHA
BASE.REPORT = REPORT
BASE.EXPECTED_SUBMODULE = SUBMODULE_COMMIT
V3.VERSION = VERSION
V3.STEM = STEM
V3.APK_DIR = APK_DIR
V3.MONITOR = MONITOR
V3.OUT_DIR = OUT_DIR
V3.OUT = OUT
V3.REPORT = REPORT
V3.OUT_SHA = OUT_SHA
V3.SUBMODULE_COMMIT = SUBMODULE_COMMIT


def require_dynamic_jni_symbols(library: Path) -> None:
    result = subprocess.run(
        ["/usr/bin/objdump", "-T", str(library)], check=True,
        text=True, capture_output=True,
    )
    missing = [symbol for symbol in REQUIRED_JNI_SYMBOLS
               if symbol not in result.stdout]
    if missing:
        raise RuntimeError(f"P12 V4 native JNI exports missing: {missing}")


ORIGINAL_V3_BUILD_SYSTEM = V3.build_system


def build_system(base_sparse: bytes) -> dict[str, object]:
    report = ORIGINAL_V3_BUILD_SYSTEM(base_sparse)
    raw = OUT_DIR / "system.raw.img"
    sparse_fill = OUT_DIR / "system.fill.img"
    sparse = OUT_DIR / "system.img"
    native_copy = OUT_DIR / "librockbox.p12.so"
    native_dump = OUT_DIR / "librockbox.dump.so"
    system_context = OUT_DIR / "system-file.selinux"
    debugfs = BASE.command_path(
        "debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = BASE.command_path(
        "e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    img2simg = BASE.command_path("img2simg", "/opt/homebrew/bin/img2simg")
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=BASE.FS_TIMESTAMP)

    with zipfile.ZipFile(BASE.APK) as archive:
        native_copy.write_bytes(archive.read("lib/armeabi/librockbox.so"))
    require_dynamic_jni_symbols(native_copy)
    system_context.write_bytes(b"u:object_r:system_file:s0\0")

    for request in (
        "rm /lib/librockbox.so",
        f"write {native_copy.name} /lib/librockbox.so",
        "sif /lib/librockbox.so mode 0100644",
        f"ea_set -f {system_context.name} /lib/librockbox.so security.selinux",
    ):
        V3.mutate(debugfs, raw, request, environment)

    subprocess.run(
        [debugfs, "-R", f"dump /lib/librockbox.so {native_dump.name}",
         str(raw)], check=True, text=True, capture_output=True, cwd=OUT_DIR)
    if native_dump.read_bytes() != native_copy.read_bytes():
        raise RuntimeError("P12 V4 system librockbox readback differs from APK")
    require_dynamic_jni_symbols(native_dump)
    stat = subprocess.run(
        [debugfs, "-R", "stat /lib/librockbox.so", str(raw)], check=True,
        text=True, capture_output=True).stdout
    xattr = subprocess.run(
        [debugfs, "-R", "ea_list /lib/librockbox.so", str(raw)], check=True,
        text=True, capture_output=True).stdout
    if "Mode:  0644" not in stat or "system_file:s0" not in xattr:
        raise RuntimeError("P12 V4 system librockbox mode/context differs")

    fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                          capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (OUT_DIR / "e2fsck-v4.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("P12 V4 filesystem validation failed")
    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True,
                   text=True, capture_output=True)
    rewrite = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], check=True, text=True, capture_output=True)
    (OUT_DIR / "sparse-rewrite-v4.txt").write_text(
        rewrite.stdout, encoding="utf-8")
    report.update({
        "system_raw_sha256": BASE.sha256(raw),
        "system_sparse_sha256": BASE.sha256(sparse),
        "system_librockbox_sha256": BASE.sha256(native_dump),
        "apk_librockbox_sha256": BASE.sha256(native_copy),
        "jni_exports": list(REQUIRED_JNI_SYMBOLS),
    })
    return report


def finalize_v4_metadata() -> None:
    manifest_name = f"{STEM}-test.json"
    readme = "BETA2-P12-VOLUME-LONGPRESS-V4-READ-ME-FIRST.txt"
    with zipfile.ZipFile(OUT) as archive:
        members = {name: archive.read(name) for name in archive.namelist()}
    manifest = json.loads(members[manifest_name])
    manifest["iteration"] = "v4-jni-complete-screen-off-hold-on-passed-p11"
    manifest["status"] = "physical-test candidate; not a Beta release"
    manifest["changes"] = [
        "accepted P11 runtime and resource archive retained",
        "awake P12 short and held behavior retained",
        "root monitor reads only mtk-kpd event0 without EVIOCGRAB",
        "650 ms raw hold emits one current-boot Rockbox signal",
        "APK and /system/lib now contain the identical P12 native library",
        "both screen-off JNI entry points are verified dynamic exports",
        "initial Android volume step is restored before one Previous/Next",
        "Stock route does not start the monitor",
    ]
    manifest["physical_status"] = "not yet physically tested"
    for old_name in tuple(members):
        if old_name.startswith("BETA2-P12-VOLUME-LONGPRESS-V") \
                and old_name.endswith("-READ-ME-FIRST.txt"):
            members.pop(old_name)
    members[manifest_name] = (json.dumps(manifest, indent=2) + "\n").encode()
    members[readme] = (
        "Y2 BETA v1.2.0 P12 - VOLUME LONG-PRESS TRACK SKIP V4\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "V4 corrects the proven V3 APK/system native-library mismatch and "
        "retains the narrow screen-off raw-key monitor.\n"
    ).encode()
    BASE.deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = BASE.sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{BASE.sha256(OUT)} *{OUT.name}\n", encoding="ascii")


BASE.build_system = build_system


if __name__ == "__main__":
    BASE.main()
    finalize_v4_metadata()
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": BASE.sha256(OUT),
        "apk_sha256": BASE.sha256(BASE.APK),
        "monitor_sha256": BASE.sha256(MONITOR),
        "device_action": "none",
    }, indent=2))
