#!/usr/bin/env python3
"""Build the light Integrity V3 repair on the accepted Integrity V2 payload."""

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
BASE = WORK / "beta2-07-bluetooth-stock-v8-test.zip"
BASE_SHA256 = "98C09F61598C1E4D39009D28F0B3CFEE7FEC80CE6928A4A84AF1E59774A9504F"
APK = (WORK / "rockbox-android-y2-integrity-v3"
       / "rockbox-y2-integrity-v3.apk")
IMAGE_WORK = WORK / "beta2-integrity-v3-images"
SYSTEM_WORK = WORK / "beta2-integrity-v3-system"
OUT = WORK / "beta2-integrity-v3-test.zip"
OUT_SHA = WORK / "beta2-integrity-v3-test.zip.sha256.txt"
REPORT = WORK / "beta2-integrity-v3-build.json"
ZIP_TIMESTAMP = (2026, 8, 21, 23, 0, 0)
CPIO_MTIME = 1787346000
FS_TIMESTAMP = "1787346000"

FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)
ROUTE_SCRIPT = "sbin/y2v36route.sh"
GUARD_SCRIPT = "sbin/y2v40routeguard.sh"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v8 = load(
    "integrity_v3_v8_tools",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v8.py",
)
PATCHER = v8.PATCHER


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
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


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise RuntimeError(f"Integrity V3 {label} anchor drifted")
    return text.replace(old, new, 1)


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
            raise RuntimeError("Integrity V3 package failed CRC")


def patch_route_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v8-native-stock-startup"',
        'BUILD="y2-beta2-integrity-v3-current-boot-route-proof"',
        "route identity",
    )
    text = replace_once(
        text,
        'echo "command=am start -W -n $BOOTSTRAP_COMPONENT --es physical_route $PHYSICAL_ROUTE --es route $ROUTE"',
        'echo "command=am start -W -n $BOOTSTRAP_COMPONENT --es physical_route $PHYSICAL_ROUTE --es route $ROUTE --es boot_id $BOOT_ID"',
        "logged boot ID",
    )
    text = replace_once(
        text,
        'am start -W -n "$BOOTSTRAP_COMPONENT" --es physical_route "$PHYSICAL_ROUTE" --es route "$ROUTE" > "$TEMP_RESULT" 2>&1',
        'am start -W -n "$BOOTSTRAP_COMPONENT" --es physical_route "$PHYSICAL_ROUTE" --es route "$ROUTE" --es boot_id "$BOOT_ID" > "$TEMP_RESULT" 2>&1',
        "current-boot route launch",
    )
    early_success = r'''{
    echo "dispatch=success"
    echo "successful_phase=$DISPATCH_PHASE"
    echo "successful_total_attempt=$TOTAL_DISPATCH_ATTEMPT"
    echo "success_date=$(date 2>/dev/null)"
    echo "success_uptime=$(cat /proc/uptime 2>/dev/null)"
} >> "$OUT/08-route-dispatch.txt"
DISPATCH_SIGNAL="$DATA_ROOT/route-dispatched-$BOOT_ID-$ROUTE.txt"
{
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "boot_id=$BOOT_ID"
    echo "dispatch_phase=$DISPATCH_PHASE"
    echo "broadcast_output_validated=no"
    echo "root_bootstrap_validated=yes"
    echo "created_date=$(date 2>/dev/null)"
    echo "created_uptime=$(cat /proc/uptime 2>/dev/null)"
} > "$DISPATCH_SIGNAL"
chmod 0644 "$DISPATCH_SIGNAL"
'''
    deferred_success = r'''{
    echo "dispatch=bootstrap-submitted"
    echo "bootstrap_phase=$DISPATCH_PHASE"
    echo "bootstrap_total_attempt=$TOTAL_DISPATCH_ATTEMPT"
    echo "bootstrap_date=$(date 2>/dev/null)"
    echo "bootstrap_uptime=$(cat /proc/uptime 2>/dev/null)"
    echo "success_gate=actual-target-foreground"
} >> "$OUT/08-route-dispatch.txt"
DISPATCH_SIGNAL="$DATA_ROOT/route-dispatched-$BOOT_ID-$ROUTE.txt"
rm -f "$DISPATCH_SIGNAL"
'''
    text = replace_once(
        text, early_success, deferred_success,
        "deferred target success proof",
    )
    target_anchor = r'''            {
                echo "event=target-first-foreground elapsed=$ELAPSED date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)"
                echo "target_package=$TARGET_PACKAGE target_class=$TARGET_CLASS target_component=$TARGET_COMPONENT"
            } >> "$OUT/09-route-outcome-timeline.txt"
'''
    target_proof = target_anchor + r'''            {
                echo "dispatch=success"
                echo "successful_phase=actual-target-foreground"
                echo "successful_total_attempt=$TOTAL_DISPATCH_ATTEMPT"
                echo "success_date=$(date 2>/dev/null)"
                echo "success_uptime=$(cat /proc/uptime 2>/dev/null)"
            } >> "$OUT/08-route-dispatch.txt"
            {
                echo "build=$BUILD"
                echo "route=$ROUTE"
                echo "session=$SESSION"
                echo "boot_id=$BOOT_ID"
                echo "dispatch_phase=actual-target-foreground"
                echo "root_bootstrap_validated=yes"
                echo "target_foreground_validated=yes"
                echo "target_component=$TARGET_COMPONENT"
                echo "created_date=$(date 2>/dev/null)"
                echo "created_uptime=$(cat /proc/uptime 2>/dev/null)"
            } > "$DISPATCH_SIGNAL"
            chmod 0644 "$DISPATCH_SIGNAL"
'''
    text = replace_once(
        text, target_anchor, target_proof,
        "actual target foreground signal",
    )
    return text.encode("ascii")


def patch_guard_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-bluetooth-stock-v8-native-stock-startup"',
        'BUILD="y2-beta2-integrity-v3-current-boot-route-proof"',
        "guard identity",
    )
    text = replace_once(
        text,
        'am start -W -n "$ROUTER_HOME" --es physical_route "$PHYSICAL_ROUTE" --es route "$ROUTE" >> "$LOG" 2>&1',
        'am start -W -n "$ROUTER_HOME" --es physical_route "$PHYSICAL_ROUTE" --es route "$ROUTE" --es boot_id "$BOOT_ID" >> "$LOG" 2>&1',
        "guard current-boot route reassert",
    )
    return text.encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Integrity V3 image path: {IMAGE_WORK}")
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
        reports[name] = PATCHER.patch_image(name, {
            ROUTE_SCRIPT: patch_route_script(source[ROUTE_SCRIPT]),
            GUARD_SCRIPT: patch_guard_script(source[GUARD_SCRIPT]),
        })
        members[name] = path.read_bytes()
    return reports


def build_system(base_sparse: bytes) -> dict[str, object]:
    if SYSTEM_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe Integrity V3 system path: {SYSTEM_WORK}")
    if SYSTEM_WORK.exists():
        shutil.rmtree(SYSTEM_WORK)
    SYSTEM_WORK.mkdir(parents=True)
    sparse_base = SYSTEM_WORK / "system.base.img"
    raw = SYSTEM_WORK / "system.raw.img"
    sparse_fill = SYSTEM_WORK / "system.fill.img"
    sparse = SYSTEM_WORK / "system.img"
    apk_copy = SYSTEM_WORK / "Rockbox.integrity-v3.apk"
    sparse_base.write_bytes(base_sparse)
    shutil.copyfile(APK, apk_copy)

    simg2img = command_path("simg2img", "/opt/homebrew/bin/simg2img")
    img2simg = command_path("img2simg", "/opt/homebrew/bin/img2simg")
    debugfs = command_path("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command_path("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    subprocess.run([simg2img, str(sparse_base), str(raw)], check=True,
                   text=True, capture_output=True)
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP)

    for request in (
            "rm /app/Rockbox.apk",
            f"write {apk_copy.name} /app/Rockbox.apk",
            "sif /app/Rockbox.apk mode 0100644"):
        subprocess.run([debugfs, "-w", "-R", request, str(raw)], check=True,
                       text=True, capture_output=True, cwd=SYSTEM_WORK,
                       env=environment)

    dumped = SYSTEM_WORK / "Rockbox.dump.apk"
    subprocess.run([debugfs, "-R", f"dump /app/Rockbox.apk {dumped.name}",
                    str(raw)], check=True, text=True, capture_output=True,
                   cwd=SYSTEM_WORK)
    if dumped.read_bytes() != APK.read_bytes():
        raise RuntimeError("embedded Integrity V3 APK differs")
    stat = subprocess.run([debugfs, "-R", "stat /app/Rockbox.apk", str(raw)],
                          check=True, text=True, capture_output=True)
    if "Mode:  0644" not in stat.stdout + stat.stderr:
        raise RuntimeError("embedded Integrity V3 APK mode is wrong")

    fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                          capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (SYSTEM_WORK / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("Integrity V3 system filesystem validation failed")

    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True,
                   text=True, capture_output=True)
    sparse_report = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], check=True, text=True, capture_output=True)
    (SYSTEM_WORK / "sparse-rewrite.txt").write_text(
        sparse_report.stdout, encoding="utf-8")
    return {
        "system_img": sparse,
        "system_raw_sha256": sha256(raw),
        "system_sparse_sha256": sha256(sparse),
        "apk_sha256": sha256(APK),
        "fsck": "passes 1-5",
    }


def main() -> None:
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("accepted Integrity V2 package is missing or drifted")
    if not APK.is_file():
        raise RuntimeError("Integrity V3 APK is missing")
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Integrity V2 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}

    image_reports = patch_boot_images(members)
    system_report = build_system(base_firmware["system.img"])
    members["system.img"] = Path(system_report["system_img"]).read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    if changed != ["boot.img", "recovery.img", "system.img"]:
        raise RuntimeError(f"unexpected Integrity V3 partition delta: {changed}")

    manifest = {
        "package": "beta2-integrity-v3-test",
        "status": "light integrated physical-test candidate; not a Beta release",
        "base": {"package": BASE.name, "sha256": BASE_SHA256},
        "physical_findings": {
            "route": "saved-Stock Volume-Up selected Rockbox but HOME rejected the reconstructed physical marker",
            "feedback": "Android-style key tones appeared only after the Rockbox USB lifecycle",
        },
        "changes": [
            "authenticate mapped HOME handoff with current Linux boot ID and root effective-route property",
            "require actual target foreground before publishing route dispatch success",
            "retain hidden Stock cleanup before Rockbox presentation release",
            "journal, suppress and restore Stock global key sounds alongside existing haptic isolation",
        ],
        "changed_from_integrity_v2": changed,
        "boot_image_patches": image_reports,
        "system": {key: (str(value) if isinstance(value, Path) else value)
                   for key, value in system_report.items()},
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "fastboot_beta_feature": False,
        "device_action": "none",
    }
    members["INTEGRITY-V3-READ-ME-FIRST.txt"] = (
        "Y2 BETA v1.2.0 - LIGHT INTEGRITY V3\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "V3 repairs the saved-Stock Volume-Up Rockbox handoff and isolates "
        "vendor key sounds after USB. Fastboot is not a Beta feature.\n"
    ).encode("utf-8")
    members["beta2-integrity-v3-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")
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
        "changed_from_integrity_v2": changed,
        "apk_sha256": system_report["apk_sha256"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
