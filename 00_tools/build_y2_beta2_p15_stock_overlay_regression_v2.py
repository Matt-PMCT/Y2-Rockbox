#!/usr/bin/env python3
"""Build P15 V2 by restoring the persistent system-broker poller to P14 V8."""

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
BASE = WORK / "beta2-p14-boot-presentation-v8-p12-base-test.zip"
BASE_MANIFEST = "beta2-p14-boot-presentation-v8-p12-base-test.json"
ACCEPTED = (
    ROOT
    / "config/y2-beta2-p14-boot-presentation-v8-guarded-writer-package-manifest.json"
)
STEM = "beta2-p15-stock-overlay-regression-v2-p14-base"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
IMAGE_WORK = WORK / f"{STEM}-images"
BRANCH = "beta2/04-rockbox-stock-overlay-suppression"
SUBMODULE = "11_rockbox_android/rockbox-y1"
EXPECTED_SUBMODULE = "4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab"
P14_ACCEPTED_SHA = "3FEB37A830A10B9677145B4282415F46A5017F475D69A6629E7848D0BE91E689"
INTEGRITY_V3_SHA = "0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C"
ROUTE_SCRIPT = "sbin/y2v36route.sh"
USB_GUARD_SCRIPT = "sbin/y2v39usbguard.sh"
PRESENTATION_GUARD_SCRIPT = "sbin/y2v40routeguard.sh"
ZIP_TIMESTAMP = (2026, 8, 30, 16, 30, 0)
CPIO_MTIME = 1788088200
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load_patcher():
    path = ROOT / "00_tools/build_y2_beta2_integrity_v3.py"
    spec = importlib.util.spec_from_file_location("p15_v2_integrity_tools", path)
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
        raise RuntimeError(f"P15 V2 {label} anchor drifted")
    return text.replace(old, new, 1)


def patch_presentation_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-p14-boot-presentation-v8-authenticated-release"',
        'BUILD="y2-beta2-p15-v2-p14-presentation-plus-persistent-system-broker"',
        "guard identity",
    )
    text = replace_once(
        text,
        'CONTENT="/system/bin/content"\n'
        'TOOLBOX="/system/bin/toolbox"\n'
        'ROCKBOX_PACKAGE="org.rockbox"\n',
        'CONTENT="/system/bin/content"\n'
        'TOOLBOX="/system/bin/toolbox"\n'
        'BROKER_HELPER="/system/etc/y2_boot_route_broker.sh"\n'
        'SYSTEM_SHELL="/system/bin/sh"\n'
        'BROKER_READY=0\n'
        'BROKER_ERROR=""\n'
        'BROKER_POLL_ERROR=""\n'
        'ROCKBOX_PACKAGE="org.rockbox"\n',
        "broker constants",
    )
    text = replace_once(
        text,
        'chmod 0644 "$LOG"\n\nquery_title_ready() {',
        'chmod 0644 "$LOG"\n\n'
        'log_event() {\n'
        '    echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) $*" >> "$LOG"\n'
        '    chmod 0644 "$LOG"\n'
        '}\n\n'
        'query_title_ready() {',
        "guard logger",
    )
    broker_function = r'''run_system_broker() {
    if [ ! -r "$BROKER_HELPER" ]; then
        CURRENT_BROKER_ERROR="helper-missing path=$BROKER_HELPER"
        if [ "$CURRENT_BROKER_ERROR" != "$BROKER_ERROR" ]; then
            log_event "system_broker=unavailable $CURRENT_BROKER_ERROR"
            BROKER_ERROR="$CURRENT_BROKER_ERROR"
        fi
        BROKER_READY=0
        return
    fi

    if [ "$BROKER_READY" -ne 1 ]; then
        BROKER_OUTPUT=$("$SYSTEM_SHELL" "$BROKER_HELPER" ready \
            "$ROUTE" "$BOOT_ID" "$LOG" 2>&1)
        BROKER_EXIT=$?
        if [ "$BROKER_EXIT" -eq 0 ]; then
            BROKER_READY=1
            BROKER_ERROR=""
            log_event "system_broker=launcher-ready helper=$BROKER_HELPER boot_id=$BOOT_ID route=$ROUTE"
        else
            CURRENT_BROKER_ERROR="helper-ready-failed exit=$BROKER_EXIT output=$BROKER_OUTPUT"
            if [ "$CURRENT_BROKER_ERROR" != "$BROKER_ERROR" ]; then
                log_event "system_broker=unavailable $CURRENT_BROKER_ERROR"
                BROKER_ERROR="$CURRENT_BROKER_ERROR"
            fi
            return
        fi
    fi

    BROKER_OUTPUT=$("$SYSTEM_SHELL" "$BROKER_HELPER" poll \
        "$ROUTE" "$BOOT_ID" "$LOG" 2>&1)
    BROKER_EXIT=$?
    if [ "$BROKER_EXIT" -eq 0 ]; then
        BROKER_POLL_ERROR=""
        return
    fi
    CURRENT_POLL_ERROR="helper-poll-failed exit=$BROKER_EXIT output=$BROKER_OUTPUT"
    if [ "$CURRENT_POLL_ERROR" != "$BROKER_POLL_ERROR" ]; then
        log_event "system_broker=helper-error $CURRENT_POLL_ERROR"
        BROKER_POLL_ERROR="$CURRENT_POLL_ERROR"
    fi
}

'''
    text = replace_once(
        text,
        '    rm -f "$QUERY_FILE"\n}\n\nROUTE=""\nCYCLE=0\n',
        '    rm -f "$QUERY_FILE"\n}\n\n' + broker_function
        + 'ROUTE=""\nPRESENTATION_RELEASED=0\nCYCLE=0\n',
        "persistent broker function",
    )
    text = replace_once(
        text,
        '    DISPATCHED=$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)\n'
        '    RELEASE=""\n\n'
        '    if [ -n "$ROUTE" ] && [ "$DISPATCHED" = "$BOOT_ID" ]; then',
        '    DISPATCHED=$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)\n'
        '    RELEASE=""\n\n'
        '    if [ "$PRESENTATION_RELEASED" -eq 1 ]; then\n'
        '        if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then\n'
        '            run_system_broker\n'
        '        fi\n'
        '        pause_one_second\n'
        '        CYCLE=$((CYCLE + 1))\n'
        '        continue\n'
        '    fi\n\n'
        '    if [ -n "$ROUTE" ] && [ "$DISPATCHED" = "$BOOT_ID" ]; then',
        "post-presentation broker loop",
    )
    old_release_tail = r'''        if [ "$RELEASE" = "stock-foreground" ]; then
            pm disable "$ROCKBOX_ROUTE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_STORAGE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_MEDIA_RECEIVER" >> "$LOG" 2>&1
            am force-stop "$ROCKBOX_PACKAGE" >> "$LOG" 2>&1
            echo "event=stock-rockbox-isolation-complete uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
            chmod 0644 "$LOG"
            export_log
        fi
        exit 0
    fi
'''
    new_release_tail = r'''        if [ "$RELEASE" = "stock-foreground" ]; then
            pm disable "$ROCKBOX_ROUTE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_STORAGE_RECEIVER" >> "$LOG" 2>&1
            pm disable "$ROCKBOX_MEDIA_RECEIVER" >> "$LOG" 2>&1
            am force-stop "$ROCKBOX_PACKAGE" >> "$LOG" 2>&1
            echo "event=stock-rockbox-isolation-complete uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
            chmod 0644 "$LOG"
            export_log
            exit 0
        fi
        PRESENTATION_RELEASED=1
        log_event "guard=presentation-complete persistent_system_broker=armed route=$ROUTE"
        continue
    fi
'''
    text = replace_once(
        text, old_release_tail, new_release_tail,
        "presentation-to-broker handoff",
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
        raise RuntimeError(f"P15 V2 package failed CRC at {bad}")


def main() -> None:
    if git("rev-parse", "--abbrev-ref", "HEAD") != BRANCH:
        raise RuntimeError(f"P15 V2 must build on {BRANCH}")
    subprocess.run(
        ["git", "-C", str(ROOT), "merge-base", "--is-ancestor", "main", "HEAD"],
        check=True,
    )
    head = git("rev-parse", "HEAD")
    main_commit = git("rev-parse", "main")
    submodule = git("rev-parse", "HEAD", cwd=ROOT / SUBMODULE)
    if submodule != EXPECTED_SUBMODULE:
        raise RuntimeError(f"P15 V2 Rockbox submodule drifted: {submodule}")
    if not BASE.is_file():
        raise RuntimeError("fresh current-branch P14 V8 package is missing")

    accepted = json.loads(ACCEPTED.read_text(encoding="utf-8"))
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted P14 V8 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
    accepted_hashes = {
        item["name"]: item["sha256"].upper() for item in accepted["members"]
    }
    drift = {
        name: {"expected": expected, "actual": digest(members.get(name, b""))}
        for name, expected in accepted_hashes.items()
        if name != BASE_MANIFEST
        and (name not in members or digest(members[name]) != expected)
    }
    if drift:
        raise RuntimeError(f"accepted P14 package drifted: {drift}")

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
        patched_guard = patch_presentation_guard(
            source[PRESENTATION_GUARD_SCRIPT])
        image_reports[image_name] = PATCHER.patch_image(
            image_name, {PRESENTATION_GUARD_SCRIPT: patched_guard})
        members[image_name] = image_path.read_bytes()

    changed_partitions = [
        name for name in FIRMWARE_FILES
        if digest(members[name]) != accepted_hashes[name]
    ]
    if changed_partitions != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected P15 V2 partition delta: {changed_partitions}")

    image_sha = {name: digest(members[name]) for name in FIRMWARE_FILES}
    manifest = {
        "package": STEM,
        "release": "Beta V2",
        "priority": "P15",
        "original_gate": 4,
        "branch": BRANCH,
        "iteration": "v2-persistent-system-broker-restoration",
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": head,
        "accepted_main": main_commit,
        "rockbox_submodule_commit": submodule,
        "accepted_integrity_v3_sha256": INTEGRITY_V3_SHA,
        "accepted_p14_physical_package_sha256": P14_ACCEPTED_SHA,
        "fresh_current_branch_p14_package": {
            "name": BASE.name,
            "sha256": file_digest(BASE),
            "runtime_delta_from_accepted_p14": [],
        },
        "root_cause": (
            "P14 V8's presentation guard exited at title release and no longer "
            "polled the unchanged privileged system broker. USB cleanup requests "
            "therefore timed out, exposing the vendor status overlay and Y1 popup."
        ),
        "changes": [
            "retain the physically passed P14 V8 presentation path byte-for-byte until release",
            "keep the route guard alive after Rockbox or Boot Settings presentation completes",
            "restore current-boot-bound system-broker ready/poll calls after presentation release",
            "preserve Overlay V7 USB session latch and V6 hidden-Stock cleanup protocol",
        ],
        "changed_partitions_from_accepted_p14": changed_partitions,
        "changed_ramdisk_members": [PRESENTATION_GUARD_SCRIPT],
        "image_reports": image_reports,
        "image_sha256": image_sha,
        "physical_gate": [
            "accepted P14 no-button boot remains clean, responsive and under 30 seconds",
            "USB enable, Mac eject and device disable return to clean Rockbox with cable attached",
            "no upper-right artifact or Y1 crash popup appears before or after unplug",
            "USB screen remains suppressed for ten seconds and rearms after stable unplug",
            "Volume-Up Stock and Volume-Down Boot Settings remain isolated and functional",
        ],
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }
    members["BETA2-P15-STOCK-OVERLAY-REGRESSION-V2-READ-ME-FIRST.txt"] = (
        "Y2 Beta V2 P15 V2 Stock-overlay regression repair\n"
        "Restores the persistent privileged broker removed by P14's guard rewrite.\n"
        "Only the identical boot/recovery presentation-guard script changes.\n"
        "This is a focused physical-test candidate, not a Beta release.\n"
    ).encode("utf-8")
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
        "changed_partitions": changed_partitions,
        "main": main_commit,
        "head": head,
        "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
