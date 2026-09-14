#!/usr/bin/env python3
"""Build the reset RC0: accepted Beta V2 runtime on Stock 3.2.0.

The frozen Stage-1 V7 image is the smallest existing base which already keeps
the route and presentation services alive across Stock 3.2 first-boot class
resets.  RC0 changes only the two init-owned scripts in boot and recovery:

* route dispatch waits for real Android boot completion;
* Rockbox/Boot Settings startup never mutates the running Rockbox package;
* post-title code does not disable or force-stop the Stock package; and
* presentation has an unconditional 75-second fail-open for every route.

No V9-V21 supervisor, USB overlay guard, window probe, service stop, or vendor
process kill is inherited.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
V2_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v2.py"
SPEC = importlib.util.spec_from_file_location("reset_rc0_v2_tools", V2_PATH)
V2 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V2)

BUILD_ID = "beta-v2.5-stock-3.2.0-reset-rc0"
BASE_PACKAGE = (
    WORKSPACE / "agent-worktrees/P20-beta-v2-5-fm/build-intermediates/"
    "Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v7-TEST.zip"
)
BASE_PACKAGE_SHA256 = "70b58cebee84c0c93badfad2a1be1e7ae7d7cfc3fe4d873a936d45503e4d2e34"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
ROUTE_SCRIPT = "sbin/y2v36route.sh"
GUARD_SCRIPT = "sbin/y2v40routeguard.sh"
PATCHER = V2.BASE.BOOT_TOOLS
CPIO_MTIME = 1789372800


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        raise RuntimeError(f"{label} anchor drifted: expected one occurrence")
    return text.replace(old, new, 1)


def reset_route_script(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta2-p14-boot-presentation-v8-state-preserving-async-route"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc0"',
        "route build identity",
    )
    boot_wait = r'''# Stock 3.2 may reset framework service classes and reconcile system packages
# during its first boot.  Do not dispatch into that moving lifecycle.  This
# wait is bounded; the independent presentation guard owns the visible global
# fail-open if Android never publishes real boot completion.
BOOT_COMPLETE_TICKS=0
while [ "$(getprop sys.boot_completed 2>/dev/null)" != "1" ] \
        && [ "$BOOT_COMPLETE_TICKS" -lt 75 ]; do
    pause_one_second
    BOOT_COMPLETE_TICKS=$((BOOT_COMPLETE_TICKS + 1))
done
echo "boot_complete=$(getprop sys.boot_completed 2>/dev/null) wait_ticks=$BOOT_COMPLETE_TICKS uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"

'''
    anchor = 'case "$ROUTE" in\n    stock) REQUIRED_PACKAGE="$STOCK_PACKAGE" ;;\n'
    text = replace_once(text, anchor, boot_wait + anchor, "real boot-completion wait")

    policy_start = text.index(
        "# Component state is applied exactly once after Package Manager accepts a real\n"
    )
    policy_end = text.index(
        "# Do not use am -W: KitKat waits for a drawn window", policy_start
    )
    policy = r'''# Never mutate the Rockbox package while Android may already have launched it
# as HOME. Android 4.4 force-stops a package on component-state changes.
if [ "$ROUTE" = "stock" ]; then
    POLICY_OK=1
    {
        echo "pre_dispatch_stock_policy=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm enable "$STOCK_BOOT" || POLICY_OK=0
        pm enable "$STOCK_SD" || POLICY_OK=0
        pm enable "$STOCK_PLAY" || POLICY_OK=0
        pm enable "$STOCK_HOME" || POLICY_OK=0
        pm enable "$STOCK_MAIN" || POLICY_OK=0
        echo "pre_dispatch_stock_policy=end ok=$POLICY_OK uptime=$(cat /proc/uptime 2>/dev/null)"
    } >> "$LOG" 2>&1
    if [ "$POLICY_OK" -ne 1 ]; then
        echo "result=stock-component-policy-failed uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
        exit 0
    fi
else
    echo "pre_dispatch_rockbox_policy=unchanged reason=no-running-package-mutation uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
fi

'''
    text = text[:policy_start] + policy + text[policy_end:]

    deferred_start = text.index(
        "# Isolation and evidence are deliberately outside the launch-critical path.\n"
    )
    deferred_end = text.index("exit 0\n", deferred_start) + len("exit 0\n")
    deferred = r'''# Keep Stock 3.2's vendor process and services intact.  They own useful
# wake, sleep, USB and boot-completion behavior.  Cosmetic overlay suppression
# is deliberately outside this reset candidate.
echo "post_dispatch_stock_process=preserved uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log
exit 0
'''
    text = text[:deferred_start] + deferred + text[deferred_end:]

    forbidden = (
        'pm enable "$ROCKBOX_ROUTE"',
        'pm enable "$ROCKBOX_STORAGE"',
        'pm enable "$ROCKBOX_MEDIA"',
        'pm disable "$STOCK_BOOT"',
        'am force-stop "$STOCK_PACKAGE"',
    )
    for token in forbidden:
        if token in text:
            raise RuntimeError(f"forbidden RC0 route mutation survived: {token}")
    return text.encode("ascii")


def reset_guard_script(source: bytes) -> bytes:
    text = source.decode("ascii")
    for old in (
        'BUILD="y2-beta-v2.5-stock-3.2.0-stage1-v4-broker-classpath"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-stage1-v3-direct-title-ready"',
    ):
        if old in text:
            text = replace_once(
                text, old, 'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc0"',
                "guard build identity",
            )
            break
    else:
        raise RuntimeError("guard build identity anchor drifted")

    text = replace_once(
        text,
        'FAIL_OPEN_SECONDS="${Y2_TEST_FAIL_OPEN_SECONDS:-45}"\n',
        'FAIL_OPEN_SECONDS="${Y2_TEST_FAIL_OPEN_SECONDS:-45}"\n'
        'GLOBAL_FAIL_OPEN_SECONDS="${Y2_TEST_GLOBAL_FAIL_OPEN_SECONDS:-75}"\n',
        "global fail-open setting",
    )
    hard_bound = r'''    if [ -z "$RELEASE" ] && [ "$ROUTE" = "rockbox" ] \
            && [ "$DISPATCHED" = "$BOOT_ID" ] \
            && [ "$ELAPSED_SECONDS" -ge "$FAIL_OPEN_SECONDS" ]; then
        RELEASE="rockbox-current-boot-dispatch-hard-bound"
    fi
'''
    replacement = hard_bound + r'''
    # This is the final safety boundary.  Route state, package state, focus,
    # title records and vendor-service behavior may affect what is behind the
    # animation, but none may keep the animation above the device forever.
    if [ -z "$RELEASE" ] \
            && [ "$ELAPSED_SECONDS" -ge "$GLOBAL_FAIL_OPEN_SECONDS" ]; then
        RELEASE="global-monotonic-hard-bound"
    fi
'''
    text = replace_once(text, hard_bound, replacement, "global fail-open logic")
    for token in ("StateBarService", "kill -9", "settings-overlay", "mCurrentFocus"):
        if token in text:
            raise RuntimeError(f"later-generation suppression leaked into RC0: {token}")
    return text.encode("ascii")


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = V2.BASE.parse_ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    before = {}
    after = {}
    for path, transform in (
        (ROUTE_SCRIPT, reset_route_script),
        (GUARD_SCRIPT, reset_guard_script),
    ):
        if path not in entry_map:
            raise RuntimeError(f"{name} lacks {path}")
        before[path] = digest(entry_map[path]["data"])
        entry_map[path]["data"] = transform(entry_map[path]["data"])
        entry_map[path]["mtime"] = CPIO_MTIME
        after[path] = digest(entry_map[path]["data"])
    cpio = PATCHER.build_cpio_newc(entries)
    ramdisk = PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_header, final_entries = V2.BASE.parse_ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in (ROUTE_SCRIPT, GUARD_SCRIPT):
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name}:{path} reconstruction mismatch")
    if (
        final_parts["kernel"] != parts["kernel"]
        or final_parts["second"] != parts["second"]
        or final_parts["dt"] != parts["dt"]
        or final_header[:4] != mtk_header[:4]
        or final_header[8:] != mtk_header[8:]
    ):
        raise RuntimeError(f"{name}: non-ramdisk boot fields drifted")
    return result, {
        "before_sha256": digest(image),
        "after_sha256": digest(result),
        "changed_ramdisk_payloads": [ROUTE_SCRIPT, GUARD_SCRIPT],
        "before_scripts": before,
        "after_scripts": after,
        "kernel_unchanged": True,
    }


def main() -> None:
    if not BASE_PACKAGE.is_file() or file_hash(BASE_PACKAGE) != BASE_PACKAGE_SHA256:
        raise RuntimeError("frozen Stage-1 V7 base is missing or drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BASE_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("frozen Stage-1 V7 ZIP CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name])

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "parent_commit": V2.git("rev-parse", "HEAD"),
        "main_commit": V2.git("rev-parse", "main"),
        "frozen_runtime_base_sha256": BASE_PACKAGE_SHA256,
        "stage": "reset-v2-runtime-stock-3.2.0-no-fm",
    })
    manifest["physical_status"] = "not tested"
    manifest["publication_authorized"] = False
    manifest["reset_rc0"] = {
        "scope": "accepted Beta V2 runtime on official Stock 3.2.0",
        "changed_from_frozen_stage1_v7": image_reports,
        "real_boot_completion_before_dispatch": True,
        "rockbox_package_mutation_during_startup": False,
        "stock_process_preserved_after_rockbox_title": True,
        "global_presentation_fail_open_seconds": 75,
        "excluded_lineage": "V9 through V21",
        "cosmetic_overlay_suppression": "deferred",
    }
    manifest["isolation_contract"]["changed_from_stage1_v7"] = [
        "boot.img:sbin/y2v36route.sh",
        "boot.img:sbin/y2v40routeguard.sh",
        "recovery.img:sbin/y2v36route.sh",
        "recovery.img:sbin/y2v40routeguard.sh",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(V2.PACKAGE_MEMBERS)
    ).encode("ascii")

    changed = sorted(
        name for name in V2.PACKAGE_MEMBERS if members[name] != original[name]
    )
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected reset RC0 payload delta: {changed}")
    ordered = V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(
                V2.BASE.zip_info(name), members[name],
                compress_type=zipfile.ZIP_DEFLATED, compresslevel=9,
            )
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("reset RC0 ZIP CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [
            {"name": info.filename, "size": info.file_size,
             "sha256": digest(archive.read(info))}
            for info in archive.infolist()
        ]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY",
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": file_hash(OUT),
        "base_package_sha256": BASE_PACKAGE_SHA256,
        "changed_payloads": changed,
        "image_reports": image_reports,
        "device_accessed": False,
        "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
