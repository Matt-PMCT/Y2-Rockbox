#!/usr/bin/env python3
"""Build V13 from frozen V12 with the accepted post-boot dispatch invariant."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V12_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v12_candidate.py"
SPEC = importlib.util.spec_from_file_location("v12_frozen", V12_PATH)
V12 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V12)

BUILD_ID = "beta-v2.5-stock-3.2.0-v13-post-boot-dispatch"
V12_PACKAGE = V12.OUT
V12_PACKAGE_SHA256 = "230553ddff394e242a40ca0778428ed786d9c794d7cb0220bc2ee88f4e246e42"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
ROUTE_AUDIT = WORK / "y2v36route.v13.sh"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def replace_once(text: str, before: str, after: str, label: str) -> str:
    count = text.count(before)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}")
    return text.replace(before, after, 1)


def v13_route() -> bytes:
    text = V12.ROUTE_SOURCE.read_text(encoding="ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta-v2.5-v12-real-boot-completion-bridge"',
        'BUILD="y2-beta-v2.5-v13-post-boot-dispatch"',
        "build identity",
    )
    text = replace_once(
        text,
        "# Beta V2.5 V12: keep the accepted early Rockbox route, preserve Stock 3.2\n"
        "# until Android has genuinely completed boot, and repair the exact persistent\n"
        "# component state left by the rejected V11 test build.",
        "# Beta V2.5 V13: publish the route early, but never shell-launch the HOME\n"
        "# router until Android has genuinely completed boot. This restores the\n"
        "# physically accepted Beta V2 post-completion bring-to-front invariant.",
        "header",
    )
    text = replace_once(
        text,
        '    echo "policy=preserve-stock-until-real-boot-completion"\n',
        '    echo "policy=post-boot-router-dispatch-no-preboot-package-mutation"\n',
        "policy",
    )

    repair_start = text.index(
        "# V11 persisted these disabled-component overrides in userdata."
    )
    repair_end = text.index("\ndispatch_route() {", repair_start)
    repair = text[repair_start:repair_end]
    repair = replace_once(
        repair,
        '''    {
        echo "v11_component_repair=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm enable "$STOCK_BOOT"
        pm enable "$STOCK_SD"
        pm enable "$STOCK_PLAY"
        pm enable "$STOCK_HOME"
        pm enable "$STOCK_MAIN"
        rm -f "$STOCK_ISOLATION_MARKER"
        echo "v11_component_repair=end uptime=$(cat /proc/uptime 2>/dev/null)"
    } >> "$LOG" 2>&1
''',
        '''    REPAIR_OK=1
    echo "v11_component_repair=begin uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    pm enable "$STOCK_BOOT" >> "$LOG" 2>&1 || REPAIR_OK=0
    pm enable "$STOCK_SD" >> "$LOG" 2>&1 || REPAIR_OK=0
    pm enable "$STOCK_PLAY" >> "$LOG" 2>&1 || REPAIR_OK=0
    pm enable "$STOCK_HOME" >> "$LOG" 2>&1 || REPAIR_OK=0
    pm enable "$STOCK_MAIN" >> "$LOG" 2>&1 || REPAIR_OK=0
    if [ "$REPAIR_OK" -eq 1 ]; then
        rm -f "$STOCK_ISOLATION_MARKER"
        echo "v11_component_repair=end result=success uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    else
        echo "v11_component_repair=end result=failed marker=retained uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
        exit 0
    fi
''',
        "transactional V11 repair",
    )
    text = text[:repair_start] + text[repair_end + 1:]

    dispatch_anchor = "DISPATCH_ATTEMPT=0\n"
    readiness = r'''# Do not create the router HOME task on Binder-service readiness. Android must
# first complete its natural HOME-idle sequence. On the Rockbox route, retain
# the accepted writable-primary-storage gate as well.
READINESS_TICKS=0
READINESS_READY=0
while [ "$READINESS_TICKS" -lt 120 ]; do
    BOOT_COMPLETE=0
    PRIMARY_MOUNTED=0
    PRIMARY_WRITABLE=0
    ROUTE_STORAGE_READY=1
    ROUTE_RECEIVER_READY=0
    [ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ] && BOOT_COMPLETE=1
    if dumpsys package org.rockbox 2>/dev/null | \
            grep -F "Y2FirmwareRouteReceiver" >/dev/null 2>&1; then
        ROUTE_RECEIVER_READY=1
    fi
    if is_mounted /storage/sdcard0; then
        PRIMARY_MOUNTED=1
        PRIMARY_PROBE="/storage/sdcard0/.y2-v25-v13-ready-$BOOT_ID-$$"
        if : > "$PRIMARY_PROBE" 2>/dev/null; then
            PRIMARY_WRITABLE=1
            rm -f "$PRIMARY_PROBE"
        fi
    fi
    if [ "$ROUTE" = "rockbox" ] && \
            { [ "$PRIMARY_MOUNTED" -ne 1 ] || [ "$PRIMARY_WRITABLE" -ne 1 ]; }; then
        ROUTE_STORAGE_READY=0
    fi
    if [ "$BOOT_COMPLETE" -eq 1 ] && [ "$ROUTE_RECEIVER_READY" -eq 1 ] && \
            [ "$ROUTE_STORAGE_READY" -eq 1 ]; then
        READINESS_READY=1
        echo "readiness=accepted boot_complete=$BOOT_COMPLETE route_receiver=$ROUTE_RECEIVER_READY primary_mounted=$PRIMARY_MOUNTED primary_writable=$PRIMARY_WRITABLE route_storage_ready=$ROUTE_STORAGE_READY ticks=$READINESS_TICKS uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        break
    fi
    if [ $((READINESS_TICKS % 5)) -eq 0 ]; then
        echo "readiness=waiting boot_complete=$BOOT_COMPLETE route_receiver=$ROUTE_RECEIVER_READY primary_mounted=$PRIMARY_MOUNTED primary_writable=$PRIMARY_WRITABLE route_storage_ready=$ROUTE_STORAGE_READY ticks=$READINESS_TICKS uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        export_log
    fi
    READINESS_TICKS=$((READINESS_TICKS + 1))
    pause_one_second
done
if [ "$READINESS_READY" -ne 1 ]; then
    echo "result=post-boot-readiness-timeout ticks=$READINESS_TICKS titlegate=$(getprop "$TITLE_PROPERTY" 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi

# The rejected V11 marker is test-only upgrade residue. If present, repair it
# only after real boot completion so PackageManager churn cannot interrupt the
# natural HOME-idle transition.
'''
    readiness += repair
    readiness += "\nDISPATCH_ATTEMPT=0\n"
    text = replace_once(text, dispatch_anchor, readiness, "post-boot gate")

    text = replace_once(
        text,
        "# Title readiness controls presentation only. Keep this supervisor alive until\n"
        "# Android proves real boot completion. After five stable seconds, reassert the\n"
        "# authenticated route only if the selected destination lost foreground.",
        "# Boot completion was proven before dispatch. Retain the bounded supervisor\n"
        "# solely for one authenticated foreground repair if the destination is lost.",
        "supervisor comment",
    )
    if text.index("READINESS_TICKS=0") > text.index("DISPATCH_ATTEMPT=0"):
        raise RuntimeError("V13 boot-completion gate is not before the first dispatch call")
    if text.index("v11_component_repair=begin") < text.index("READINESS_READY"):
        raise RuntimeError("V13 V11 repair remains before boot readiness")
    return text.encode("ascii")


def patch_image(name: str, image: bytes, route: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = V12.V7.V6.V5.V4.V3.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    path = "sbin/y2v36route.sh"
    before = entry_map[path]["data"]
    if before != V12.ROUTE_SOURCE.read_bytes():
        raise RuntimeError(f"{name}: V12 route preimage drifted")
    entry_map[path]["data"] = route
    entry_map[path]["mode"] = 0o100750
    cpio = V12.V7.V6.V5.V4.V3.PATCHER.build_cpio_newc(entries)
    ramdisk = V12.V7.V6.V5.V4.V3.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = V12.V7.V6.V5.V4.V3.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_mtk, final_entries = V12.V7.V6.V5.V4.V3.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    if final_map[path]["data"] != route:
        raise RuntimeError(f"{name}: route reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"]
            or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"]
            or final_mtk[:4] != mtk_header[:4]
            or final_mtk[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {
        "before_sha256": digest(image),
        "after_sha256": digest(result),
        "route_before_sha256": digest(before),
        "route_after_sha256": digest(route),
    }


def main() -> None:
    if file_hash(V12_PACKAGE) != V12_PACKAGE_SHA256:
        raise RuntimeError("frozen, fully read-back V12 package drifted")
    route = v13_route()
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    ROUTE_AUDIT.write_bytes(route)
    with zipfile.ZipFile(V12_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V12 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], reports[name] = patch_image(name, members[name], route)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["publication_authorized"] = False
    manifest["physical_status"] = (
        "V12 reached Rockbox in 24 seconds but failed artifacts, screen sleep and "
        "USB because its pre-boot HOME dispatch left User 0 BOOTING; V13 not tested"
    )
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": V12_PACKAGE_SHA256,
        "stage": "accepted-post-boot-home-dispatch-with-stock-3.2.0",
    })
    manifest["v13_post_boot_dispatch_correction"] = {
        "v12_boot_id": "91a05ba9-2e17-4980-b6b1-95b1ba49a32f",
        "v12_evidence": (
            "shell created RouterHome immediately after Binder readiness; Rockbox "
            "appeared in 24 seconds but User 0 remained BOOTING, mBootCompleted=false, "
            "screen sleep failed and the USB mass-storage LUN remained empty"
        ),
        "accepted_v2_invariant": (
            "observe real sys.boot_completed=1 and writable primary storage before "
            "the root HOME assertion; accepted assertion is a bring-to-front, not "
            "creation of the HOME task"
        ),
        "correction": (
            "publish route identity early, wait up to 120 seconds for real boot "
            "completion and Rockbox storage readiness, then dispatch exactly once"
        ),
        "v11_repair": "relocated after real boot completion",
        "presentation": "byte-identical V12 authenticated presentation guard",
        "changed_entries": reports,
    }
    manifest["isolation_contract"]["changed_from_v12"] = [
        "boot.img:sbin/y2v36route.sh",
        "recovery.img:sbin/y2v36route.sh",
    ]
    package_members = V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    ).encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(package_members)
    ).encode("ascii")
    changed = sorted(name for name in package_members if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V13 payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(
                V12.V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                compress_type=zipfile.ZIP_DEFLATED, compresslevel=9,
            )
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("V13 package CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [{
            "name": info.filename,
            "size": info.file_size,
            "sha256": digest(archive.read(info)),
        } for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "TEST_ONLY_NOT_FOR_PUBLICATION",
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": file_hash(OUT),
        "base_package_sha256": V12_PACKAGE_SHA256,
        "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
        "changed_payloads": changed,
        "route_sha256": digest(route),
        "image_reports": reports,
        "device_accessed": False,
        "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
