#!/usr/bin/env python3
"""Build the focused P17 Centre-context repair on the accepted P15 runtime."""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import stat
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
WORKSPACE = ROOT.parents[1]
BASE = WORKSPACE / (
    "agent-worktrees/P15-stock-overlay-final/build-intermediates/"
    "beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip"
)
BASE_SHA256 = "D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5"
BUILD_ID = "beta2-p17-centre-context-v1"
APK_DIR = WORK / f"rockbox-android-y2-{BUILD_ID}"
APK = APK_DIR / f"rockbox-y2-{BUILD_ID}.apk"
FULL = APK_DIR / f"rockbox-y2-{BUILD_ID}-full.zip"
FULL_SHA256 = "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"
SYSTEM_WORK = WORK / f"{BUILD_ID}-system"
OUT = WORK / f"{BUILD_ID}-test.zip"
OUT_SHA = WORK / f"{BUILD_ID}-test.zip.sha256.txt"
REPORT = WORK / f"{BUILD_ID}-build.json"
BRANCH = "beta2/16-final-release-evidence"
SUBMODULE = ROOT / "11_rockbox_android/rockbox-y1"
EXPECTED_SUBMODULE = "5073cc9d380f8d01016ace6dceea89e0684038c1"
ZIP_TIMESTAMP = (2026, 9, 1, 18, 0, 0)
FS_TIMESTAMP = "1788256800"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def command(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    if Path(fallback).is_file():
        return fallback
    raise RuntimeError(f"required command is unavailable: {name}")


def debugfs(tool: str, image: Path, request: str, cwd: Path) -> str:
    result = subprocess.run(
        [tool, "-R", request, str(image)], cwd=cwd, check=True,
        capture_output=True, text=True,
    )
    return result.stdout + result.stderr


def mutate(tool: str, image: Path, request: str, cwd: Path,
           environment: dict[str, str]) -> None:
    subprocess.run(
        [tool, "-w", "-R", request, str(image)], cwd=cwd, check=True,
        capture_output=True, text=True, env=environment,
    )


def tree_manifest(root: Path) -> dict[str, tuple[str, int, str]]:
    result: dict[str, tuple[str, int, str]] = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        base_path = Path(base)
        for name in sorted(dirs + files):
            path = base_path / name
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            mode = stat.S_IMODE(info.st_mode)
            if path.is_symlink():
                result[relative] = ("symlink", mode, os.readlink(path))
            elif path.is_file():
                result[relative] = ("file", mode, file_digest(path))
            elif path.is_dir():
                result[relative] = ("directory", mode, "")
            else:
                result[relative] = ("special", mode, str(stat.S_IFMT(info.st_mode)))
    return result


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
        raise RuntimeError(f"candidate ZIP failed CRC at {bad}")


def build_system(base_sparse: bytes) -> tuple[bytes, dict[str, object]]:
    if SYSTEM_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe system work path: {SYSTEM_WORK}")
    if SYSTEM_WORK.exists():
        shutil.rmtree(SYSTEM_WORK)
    SYSTEM_WORK.mkdir(parents=True)

    simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
    img2simg = command("img2simg", "/opt/homebrew/bin/img2simg")
    debugfs_tool = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")

    old_sparse = SYSTEM_WORK / "system.accepted.img"
    old_raw = SYSTEM_WORK / "system.accepted.raw.img"
    new_raw = SYSTEM_WORK / "system.p17.raw.img"
    fill_sparse = SYSTEM_WORK / "system.p17.fill.img"
    final_sparse = SYSTEM_WORK / "system.img"
    old_sparse.write_bytes(base_sparse)
    subprocess.run([simg2img, str(old_sparse), str(old_raw)], check=True)
    shutil.copyfile(old_raw, new_raw)

    with zipfile.ZipFile(APK) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("P17 APK failed CRC")
        native = archive.read("lib/armeabi/librockbox.so")
        dex = archive.read("classes.dex")
    apk_payload = SYSTEM_WORK / "Rockbox.p17.apk"
    apk_payload.write_bytes(APK.read_bytes())
    accepted_native = SYSTEM_WORK / "librockbox.accepted.so"
    debugfs(debugfs_tool, old_raw,
            "dump /lib/librockbox.so librockbox.accepted.so", SYSTEM_WORK)
    if accepted_native.read_bytes() != native:
        raise RuntimeError("rebuilt native core differs from accepted system library")
    system_context = SYSTEM_WORK / "system-file.selinux"
    system_context.write_bytes(b"u:object_r:system_file:s0\0")
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP)

    replacements = (("/app/Rockbox.apk", apk_payload),)
    for target, source in replacements:
        mutate(debugfs_tool, new_raw, f"rm {target}", SYSTEM_WORK, environment)
        mutate(debugfs_tool, new_raw, f"write {source.name} {target}",
               SYSTEM_WORK, environment)
        mutate(debugfs_tool, new_raw, f"sif {target} mode 0100644",
               SYSTEM_WORK, environment)
        mutate(debugfs_tool, new_raw,
               f"ea_set -f {system_context.name} {target} security.selinux",
               SYSTEM_WORK, environment)
        readback = SYSTEM_WORK / (target.strip("/").replace("/", "-") + ".dump")
        debugfs(debugfs_tool, new_raw, f"dump {target} {readback.name}", SYSTEM_WORK)
        if readback.read_bytes() != source.read_bytes():
            raise RuntimeError(f"system readback differs at {target}")

    fsck = subprocess.run(
        [e2fsck, "-fn", str(new_raw)], capture_output=True, text=True,
        env=environment,
    )
    fsck_text = fsck.stdout + fsck.stderr
    (SYSTEM_WORK / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("P17 system filesystem validation failed")

    with tempfile.TemporaryDirectory(prefix="y2-p17-system-") as temp_name:
        temp = Path(temp_name)
        old_tree = temp / "accepted"
        new_tree = temp / "p17"
        old_tree.mkdir()
        new_tree.mkdir()
        debugfs(debugfs_tool, old_raw, f"rdump / {old_tree.name}", temp)
        debugfs(debugfs_tool, new_raw, f"rdump / {new_tree.name}", temp)
        old_manifest = tree_manifest(old_tree)
        new_manifest = tree_manifest(new_tree)
        file_delta = sorted(
            name for name in set(old_manifest) | set(new_manifest)
            if old_manifest.get(name) != new_manifest.get(name)
        )
    expected_delta = ["app/Rockbox.apk"]
    if file_delta != expected_delta:
        raise RuntimeError(f"unexpected system filesystem delta: {file_delta}")

    subprocess.run([img2simg, str(new_raw), str(fill_sparse)], check=True)
    rewrite = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(fill_sparse), "--rewrite-no-fill", str(final_sparse),
    ], check=True, capture_output=True, text=True)
    (SYSTEM_WORK / "sparse-rewrite.txt").write_text(
        rewrite.stdout, encoding="utf-8")

    source = (
        SUBMODULE / "android/src/org/rockbox/RockboxFramebuffer.java"
    ).read_text(encoding="utf-8")
    if not all(token in source for token in (
            "buttonHandler(CENTER_KEYCODE, true);",
            "buttonHandlerRepeat(CENTER_KEYCODE);",
            "RockboxButton:center-long-press released")):
        raise RuntimeError("P17 Centre transport source contract is absent")
    if BUILD_ID.encode() not in dex:
        raise RuntimeError("P17 build identity is absent from classes.dex")

    return final_sparse.read_bytes(), {
        "accepted_system_sparse_sha256": digest(base_sparse),
        "system_sparse_sha256": file_digest(final_sparse),
        "system_raw_sha256": file_digest(new_raw),
        "apk_sha256": file_digest(APK),
        "native_sha256": digest(native),
        "native_matches_accepted_system": True,
        "resources_sha256": file_digest(FULL),
        "filesystem_delta": file_delta,
        "version_code": 127,
        "build_id": BUILD_ID,
        "fsck": "passes 1-5",
    }


def main() -> None:
    if git("branch", "--show-current") != BRANCH:
        raise RuntimeError(f"P17 must build on {BRANCH}")
    subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"],
        check=True,
    )
    if git("rev-parse", "HEAD", cwd=SUBMODULE) != EXPECTED_SUBMODULE:
        raise RuntimeError("P17 Rockbox submodule identity drifted")
    if not BASE.is_file() or file_digest(BASE) != BASE_SHA256:
        raise RuntimeError("accepted P15 package is missing or drifted")
    if not APK.is_file() or not FULL.is_file():
        raise RuntimeError("fresh P17 Android payload is missing")
    if file_digest(FULL) != FULL_SHA256:
        raise RuntimeError("accepted Rockbox resource archive drifted")

    manifest_source = (SUBMODULE / "android/AndroidManifest.xml").read_text()
    if ('android:versionCode="127"' not in manifest_source
            or f'android:versionName="1.0-{BUILD_ID}"' not in manifest_source):
        raise RuntimeError("P17 Android identity source is absent")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted P15 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
    base_members = dict(members)
    system, system_report = build_system(members["system.img"])
    members["system.img"] = system

    changed = [
        name for name in FIRMWARE_FILES if members[name] != base_members[name]
    ]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected firmware partition delta: {changed}")

    manifest = {
        "package": BUILD_ID,
        "release": "Beta V2",
        "priority": "P17",
        "branch": BRANCH,
        "iteration": "v1-complete-centre-hold-transport",
        "status": "focused physical-test candidate; not a Beta release",
        "build_parent_commit": git("rev-parse", "HEAD"),
        "accepted_main": git("rev-parse", "main"),
        "rockbox_submodule_commit": EXPECTED_SUBMODULE,
        "base": {
            "name": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": "P15/P16 accepted; P17 long-Centre failed",
        },
        "root_cause": (
            "Android emitted Centre repeat without the plain Centre-down event "
            "required by the Now Playing context mapping."
        ),
        "changes": [
            "emit Centre down then repeat at the deterministic one-second hold",
            "consume device-dependent Android Centre repeats",
            "emit Centre release without short-press play/pause select-through",
            "advance the system APK to version code 127 so Android reloads it",
        ],
        "changed_partitions_from_accepted_p15": changed,
        "preserved_partitions_from_accepted_p15": [
            name for name in FIRMWARE_FILES if name not in changed
        ],
        "system": system_report,
        "firmware_sha256": {
            name: digest(members[name]) for name in FIRMWARE_FILES
        },
        "physical_gate": [
            "short Centre still toggles play/pause exactly once",
            "long Centre opens the Now Playing context menu exactly once",
            "Bookmarks is present and the release does not select through",
            "Power sleep plus Centre wake retains uninterrupted playback",
            "short and long Back/Menu retain their accepted destinations",
            "cold boot remains clean and under 30 seconds",
        ],
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }
    manifest_name = f"{BUILD_ID}-test.json"
    members[manifest_name] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    members["BETA2-P17-CENTRE-CONTEXT-V1-READ-ME-FIRST.txt"] = (
        "Y2 Beta V2 P17 Centre-context repair\n"
        "Only ANDROID changes from the physically accepted P15/P16 runtime.\n"
        "This is a focused physical-test candidate, not a Beta release.\n"
    ).encode("utf-8")
    deterministic_zip(OUT, members)
    package_hash = file_digest(OUT)
    OUT_SHA.write_text(f"{package_hash}  {OUT.name}\n", encoding="ascii")
    report = {
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": package_hash,
        "base_sha256": BASE_SHA256,
        "changed_partitions": changed,
        "system": system_report,
        "head": git("rev-parse", "HEAD"),
        "submodule": EXPECTED_SUBMODULE,
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
