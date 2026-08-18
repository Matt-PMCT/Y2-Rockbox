#!/usr/bin/env python3
"""Build the isolated Beta v1.2.0 time/date persistence V1 candidate."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-04-overlay-v7-test.zip"
BASE_SHA256 = "2ECCD463BECF733B2D222A23B6250DBF37403F0B8EF0B2FFF903845975CEE2EF"
BASE_RAW = (
    WORK / "y2-rockbox-system-prototype-v99-runtime-completion" / "system.raw.img"
)
SOURCE = ROOT / "00_tools" / "y2_beta2_time_date_v1_clock_setter.c"
BROKER = ROOT / "00_tools" / "y2_v99_system_broker.sh"
OUT_DIR = WORK / "beta2-05-time-date-v1-system"
OUT = WORK / "beta2-05-time-date-v1-test.zip"
OUT_SHA = WORK / "beta2-05-time-date-v1-test.zip.sha256.txt"
REPORT = WORK / "beta2-05-time-date-v1-build.json"
ZIP_TIMESTAMP = (2026, 8, 18, 12, 0, 0)
FS_TIMESTAMP = "1787025600"
DOCKER_IMAGE = "y2-legacy-android:20260804"

FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def command_path(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidate = Path(fallback)
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError(f"required command is unavailable: {name}")


def run(command: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, text=True, **kwargs)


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
            raise RuntimeError("time/date V1 package failed CRC")


def compile_clock_setter(output: Path) -> None:
    relative_output = output.relative_to(ROOT)
    relative_source = SOURCE.relative_to(ROOT)
    script = (
        "set -e; "
        'TC="$ANDROID_NDK_PATH/toolchains/arm-linux-androideabi-4.9/'
        'prebuilt/linux-x86_64"; '
        'SYSROOT="$ANDROID_NDK_PATH/platforms/android-19/arch-arm"; '
        f'"$TC/bin/arm-linux-androideabi-gcc" --sysroot="$SYSROOT" '
        "-march=armv7-a -mfloat-abi=softfp -fPIE -pie -Os "
        "-Wall -Wextra -Werror -Wl,--build-id=none "
        f"-o '{relative_output}' '{relative_source}'; "
        f'"$TC/bin/arm-linux-androideabi-strip" \'{relative_output}\''
    )
    run([
        "docker", "run", "--rm", "--platform", "linux/amd64",
        "-v", f"{ROOT}:/workspace/y2-rbox",
        "-w", "/workspace/y2-rbox", DOCKER_IMAGE,
        "bash", "-lc", script,
    ])


def debugfs(debugfs_path: str, raw: Path, request: str,
            *, writable: bool = False, cwd: Path | None = None) -> str:
    command = [debugfs_path]
    if writable:
        command.append("-w")
    command.extend(["-R", request, str(raw)])
    result = run(command, capture_output=True, cwd=cwd)
    return result.stdout + result.stderr


def build_system() -> dict[str, object]:
    if OUT_DIR.exists():
        if OUT_DIR.parent.resolve() != WORK.resolve():
            raise RuntimeError(f"unsafe time/date V1 output path: {OUT_DIR}")
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)

    raw = OUT_DIR / "system.raw.img"
    sparse_fill = OUT_DIR / "system.fill.img"
    sparse = OUT_DIR / "system.img"
    clock_setter = OUT_DIR / "y2_clock_set"
    broker_copy = OUT_DIR / "y2_boot_route_broker.sh"
    system_context = OUT_DIR / "system-file.selinux"
    toolbox_context = OUT_DIR / "toolbox-exec.selinux"
    shutil.copyfile(BASE_RAW, raw)
    shutil.copyfile(BROKER, broker_copy)
    system_context.write_bytes(b"u:object_r:system_file:s0\0")
    toolbox_context.write_bytes(b"u:object_r:toolbox_exec:s0\0")
    compile_clock_setter(clock_setter)

    debugfs_path = command_path(
        "debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck_path = command_path(
        "e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    img2simg_path = command_path("img2simg", "/opt/homebrew/bin/img2simg")
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP)

    def mutate(request: str) -> None:
        subprocess.run(
            [debugfs_path, "-w", "-R", request, str(raw)],
            check=True, text=True, capture_output=True, env=environment,
            cwd=OUT_DIR)

    mutate("rm /etc/y2_boot_route_broker.sh")
    mutate(f"write {broker_copy.name} /etc/y2_boot_route_broker.sh")
    mutate("sif /etc/y2_boot_route_broker.sh mode 0100644")
    mutate(
        f"ea_set -f {system_context.name} /etc/y2_boot_route_broker.sh security.selinux"
    )
    mutate(f"write {clock_setter.name} /bin/y2_clock_set")
    mutate("sif /bin/y2_clock_set mode 0100755")
    mutate(f"ea_set -f {toolbox_context.name} /bin/y2_clock_set security.selinux")

    dumped_broker = OUT_DIR / "broker.dump.sh"
    dumped_setter = OUT_DIR / "y2_clock_set.dump"
    debugfs(debugfs_path, raw,
            f"dump /etc/y2_boot_route_broker.sh {dumped_broker.name}",
            cwd=OUT_DIR)
    debugfs(debugfs_path, raw,
            f"dump /bin/y2_clock_set {dumped_setter.name}", cwd=OUT_DIR)
    if dumped_broker.read_bytes() != broker_copy.read_bytes():
        raise RuntimeError("embedded time/date V1 broker differs from source")
    if dumped_setter.read_bytes() != clock_setter.read_bytes():
        raise RuntimeError("embedded verified clock writer differs from build")

    broker_stat = debugfs(
        debugfs_path, raw, "stat /etc/y2_boot_route_broker.sh")
    setter_stat = debugfs(debugfs_path, raw, "stat /bin/y2_clock_set")
    broker_xattr = debugfs(
        debugfs_path, raw, "ea_list /etc/y2_boot_route_broker.sh")
    setter_xattr = debugfs(debugfs_path, raw, "ea_list /bin/y2_clock_set")
    if "Mode:  0644" not in broker_stat or "system_file:s0" not in broker_xattr:
        raise RuntimeError("embedded broker mode or SELinux context is wrong")
    if "Mode:  0755" not in setter_stat or "toolbox_exec:s0" not in setter_xattr:
        raise RuntimeError("embedded clock writer mode or SELinux context is wrong")

    fsck = subprocess.run(
        [e2fsck_path, "-fn", str(raw)], text=True,
        capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (OUT_DIR / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("time/date V1 system filesystem validation failed")

    run([img2simg_path, str(raw), str(sparse_fill)])
    sparse_report = run([
        "python3", str(ROOT / "00_tools" / "y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], capture_output=True)
    (OUT_DIR / "sparse-rewrite.txt").write_text(
        sparse_report.stdout, encoding="utf-8")

    return {
        "system_img": sparse,
        "system_raw_sha256": sha256(raw),
        "system_sparse_sha256": sha256(sparse),
        "clock_setter_sha256": sha256(clock_setter),
        "broker_sha256": sha256(broker_copy),
        "fsck": "passes 1-5",
    }


def main() -> None:
    for path, label in ((BASE, "accepted Overlay V7 package"),
                        (BASE_RAW, "accepted V99/Overlay V7 raw system"),
                        (SOURCE, "verified clock writer source"),
                        (BROKER, "time/date V1 broker")):
        if not path.is_file():
            raise RuntimeError(f"missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256:
        raise RuntimeError("accepted Overlay V7 package drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Overlay V7 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}
    if sha256_bytes(base_firmware["system.img"]) != sha256(
            WORK / "y2-rockbox-system-prototype-v99-runtime-completion"
            / "system.img"):
        raise RuntimeError("Overlay V7 system does not match the V99 raw baseline")

    system_report = build_system()
    members["system.img"] = Path(system_report["system_img"]).read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["system.img"]:
        raise RuntimeError(f"unexpected time/date V1 partition delta: {changed}")

    manifest = {
        "package": "beta2-05-time-date-v1-test",
        "release_gate": "Beta v1.2.0 item 5",
        "branch": "beta2/05-time-date-persistence",
        "iteration": "v1",
        "status": "focused physical-test candidate; not a Beta release",
        "base": {
            "package": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": "Beta item 4 accepted",
        },
        "persistent_fault": (
            "V98 proved Android denied app SET_TIME; V99's root fallback used "
            "toolbox date -s, whose KitKat implementation discards the RTC "
            "ioctl result, and the broker acknowledged success without readback"
        ),
        "changes": [
            "add a root-only ARM clock writer with strict calendar validation",
            "write through ANDROID_ALARM_SET_RTC with an rtc0 fallback",
            "verify live time within four seconds before returning success",
            "return an explicit save error when write or readback fails",
        ],
        "physical_pass_gate": [
            "save a deliberately changed time/date with no error popup",
            "confirm the displayed clock advances",
            "confirm the value after screen sleep and wake",
            "confirm the value after Rockbox restart",
            "confirm the value after full power-off and Rockbox boot",
            "confirm Stock UI sees the same value",
            "confirm no reversion to January 2022",
        ],
        "preserved": [
            "Overlay V7 boot.img and recovery.img byte-for-byte",
            "Overlay V7 Rockbox APK and native libraries byte-for-byte",
            "all non-system partitions byte-for-byte",
            "all parked boot-feedback behavior",
        ],
        "changed_from_overlay_v7": changed,
        "system": system_report,
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "device_action": "none",
    }
    system_report["system_img"] = str(system_report["system_img"])
    members["BETA2-05-TIME-DATE-V1-READ-ME-FIRST.txt"] = (
        "BETA v1.2.0 ITEM 05 - TIME/DATE PERSISTENCE V1\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only system.img changes from the physically accepted Overlay V7.\n"
        "V1 replaces the false-positive clock fallback with a verified, "
        "RTC-aware root writer.\n"
    ).encode("utf-8")
    members["beta2-05-time-date-v1-test.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "changed_from_overlay_v7": changed,
        "clock_setter_sha256": system_report["clock_setter_sha256"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
