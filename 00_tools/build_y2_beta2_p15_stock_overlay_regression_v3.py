#!/usr/bin/env python3
"""Build P15 V3 with active Rockbox-USB hidden-Stock suppression."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-p15-stock-overlay-regression-v2-p14-base-test.zip"
BASE_SHA256 = "ABCC0FE6BD61BD7CCFA805E76718CACF852D867F8D85C69AFA493B405E36BAD5"
STEM = "beta2-p15-stock-overlay-regression-v3-active-usb-suppression"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
IMAGE_WORK = WORK / f"{STEM}-images"
BRANCH = "beta2/04-rockbox-stock-overlay-suppression"
SUBMODULE = "11_rockbox_android/rockbox-y1"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
USB_GUARD = "sbin/y2v39usbguard.sh"
PRESENTATION_GUARD = "sbin/y2v40routeguard.sh"
ZIP_TIMESTAMP = (2026, 8, 30, 21, 30, 0)
CPIO_MTIME = 1788103800
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load_patcher():
    path = ROOT / "00_tools/build_y2_beta2_integrity_v3.py"
    spec = importlib.util.spec_from_file_location("p15_v3_integrity_tools", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PATCHER


PATCHER = load_patcher()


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


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise RuntimeError(f"P15 V3 {label} anchor drifted")
    return text.replace(old, new, 1)


def patch_usb_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-overlay-v7-usb-session-latch"',
        'BUILD="y2-beta2-p15-v3-active-rockbox-usb-stock-suppression"',
        "USB guard identity",
    )
    text = replace_once(
        text,
        'USB_ACTIVITY="com.android.systemui/.usb.UsbStorageActivity"\n',
        'USB_ACTIVITY="com.android.systemui/.usb.UsbStorageActivity"\n'
        'STOCK_PACKAGE="com.innioasis.y2"\n'
        'STOCK_PROCESS_PATTERN="[c]om.innioasis.y2"\n'
        'SUPPRESSION_COUNT=0\n',
        "hidden Stock constants",
    )
    suppression_function = r'''
suppress_hidden_stock() {
    SUPPRESSION_REASON="$1"
    if ps | grep "$STOCK_PROCESS_PATTERN" >/dev/null 2>&1; then
        SUPPRESSION_OUTPUT=$(am force-stop "$STOCK_PACKAGE" 2>&1)
        SUPPRESSION_RESULT=$?
        SUPPRESSION_COUNT=$((SUPPRESSION_COUNT + 1))
        log_event "usb=$STATE action=suppress-hidden-stock-active-rockbox-session reason=$SUPPRESSION_REASON result=$SUPPRESSION_RESULT count=$SUPPRESSION_COUNT output=$SUPPRESSION_OUTPUT"
    fi
}

'''
    text = replace_once(
        text,
        'LAST_STATE="unknown"\nPROMPTED=0\n',
        suppression_function + 'LAST_STATE="unknown"\nPROMPTED=0\n',
        "suppression helper",
    )
    text = replace_once(
        text,
        '            DISCONNECT_CYCLES=0\n'
        '        fi\n'
        '        if [ "$PROMPTED" -eq 0 ]; then\n',
        '            DISCONNECT_CYCLES=0\n'
        '            suppress_hidden_stock "connected-session"\n'
        '        fi\n'
        '        if [ "$PROMPTED" -eq 0 ]; then\n',
        "connected-session suppression",
    )
    text = replace_once(
        text,
        '            if [ "$ROUTE" = "rockbox" ]; then\n'
        '                am force-stop com.innioasis.y2 >> "$LOG" 2>&1\n'
        '                log_event "usb=$STATE action=stop-hidden-stock-after-rockbox-return"\n'
        '            fi\n',
        '            if [ "$ROUTE" = "rockbox" ]; then\n'
        '                log_event "usb=$STATE action=hidden-stock-suppression-remains-armed"\n'
        '            fi\n',
        "replace one-shot disconnect cleanup",
    )
    text = replace_once(
        text,
        '        if [ "$ROUTE" = "rockbox" ] && [ "$USB_SESSION_LATCHED" -eq 1 ]; then\n'
        '            DISCONNECT_CYCLES=$((DISCONNECT_CYCLES + 1))\n',
        '        if [ "$ROUTE" = "rockbox" ] && [ "$USB_SESSION_LATCHED" -eq 1 ]; then\n'
        '            suppress_hidden_stock "disconnected-session"\n'
        '            DISCONNECT_CYCLES=$((DISCONNECT_CYCLES + 1))\n',
        "disconnected-session suppression",
    )
    return text.encode("ascii")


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
        raise RuntimeError(f"P15 V3 package failed CRC at {bad}")


def main() -> None:
    if git("rev-parse", "--abbrev-ref", "HEAD") != BRANCH:
        raise RuntimeError(f"P15 V3 must build on {BRANCH}")
    subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"],
        check=True,
    )
    if git("rev-parse", "HEAD", cwd=ROOT / SUBMODULE) != EXPECTED_SUBMODULE:
        raise RuntimeError("P15 V3 Rockbox submodule drifted")
    if not BASE.is_file() or file_digest(BASE) != BASE_SHA256:
        raise RuntimeError("locked P15 V2 base is missing or drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("P15 V2 base failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
    base = dict(members)

    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    image_reports: dict[str, object] = {}
    for image_name in ("boot.img", "recovery.img"):
        image_path = IMAGE_WORK / image_name
        image_path.write_bytes(members[image_name])
        entries, *_ = PATCHER.ramdisk(image_path.read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        image_reports[image_name] = PATCHER.patch_image(
            image_name, {USB_GUARD: patch_usb_guard(source[USB_GUARD])})
        members[image_name] = image_path.read_bytes()

    changed_from_v2 = [
        name for name in FIRMWARE_FILES if members[name] != base[name]
    ]
    if changed_from_v2 != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected P15 V3 partition delta: {changed_from_v2}")

    manifest = {
        "package": STEM,
        "release": "Beta V2",
        "priority": "P15",
        "branch": BRANCH,
        "iteration": "v3-active-rockbox-usb-hidden-stock-suppression",
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": git("rev-parse", "HEAD"),
        "accepted_main": git("rev-parse", "main"),
        "rockbox_submodule_commit": EXPECTED_SUBMODULE,
        "base": {"name": BASE.name, "sha256": BASE_SHA256,
                 "physical_result": "V2 clean return/unplug; active USB overlay failed"},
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
        "changed_partitions_from_v2": changed_from_v2,
        "changed_ramdisk_members_from_v2": [USB_GUARD],
        "preserved_from_v2": [PRESENTATION_GUARD, "system.img", "cache.img",
                              "userdata.img", "lk.bin", "logo.bin"],
        "image_reports": image_reports,
        "image_sha256": {name: digest(members[name]) for name in FIRMWARE_FILES},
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
    members["BETA2-P15-STOCK-OVERLAY-REGRESSION-V3-READ-ME-FIRST.txt"] = (
        "Y2 Beta V2 P15 V3 active Rockbox USB suppression\n"
        "Only the boot/recovery USB guard changes from rejected P15 V2.\n"
        "This is a focused physical-test candidate, not a Beta release.\n"
    ).encode("utf-8")
    members[f"{STEM}-test.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")
    deterministic_zip(OUT, members)
    output_sha = file_digest(OUT)
    OUT_SHA.write_text(f"{output_sha}  {OUT.name}\n", encoding="ascii")
    report = {
        "package": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": output_sha, "base_sha256": BASE_SHA256,
        "changed_partitions_from_v2": changed_from_v2,
        "head": git("rev-parse", "HEAD"), "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
