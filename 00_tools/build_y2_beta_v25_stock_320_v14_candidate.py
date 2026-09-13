#!/usr/bin/env python3
"""Build V14 from frozen V13 with a 750 ms authenticated-title settle."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V13_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v13_candidate.py"
SPEC = importlib.util.spec_from_file_location("v13_frozen", V13_PATH)
V13 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V13)

BUILD_ID = "beta-v2.5-stock-3.2.0-v14-title-settle"
V13_PACKAGE = V13.OUT
V13_PACKAGE_SHA256 = "118b349459176addd9430ab058b68a57be6857c7f280689cc48ac8e398d64f17"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
GUARD_AUDIT = WORK / "y2v40routeguard.v14.sh"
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


def v14_guard() -> bytes:
    text = V13.V12.GUARD_SOURCE.read_text(encoding="ascii")
    text = replace_once(
        text,
        "# Beta V2.5 V12: release the native animation immediately after the existing\n"
        "# boot-ID-authenticated complete-title record. The accepted native build owns\n"
        "# the title dwell; this guard must not consume it with an extra timer.\n"
        'BUILD="y2-beta-v2.5-v12-authenticated-immediate-presentation"',
        "# Beta V2.5 V14: retain V13's proven post-boot route, then hold the native\n"
        "# animation for a bounded 750 ms compositor settle after the authenticated\n"
        "# final-title record. Revalidate all current-boot authority before release.\n"
        'BUILD="y2-beta-v2.5-v14-authenticated-title-settle"',
        "guard identity",
    )
    text = replace_once(
        text,
        "        # Revalidate directly before release. There is intentionally no\n"
        "        # added sleep: native lcd_update already committed this frame.\n"
        '        read_title_ready || RELEASE=""\n',
        "        # V13 physically exposed a transient upper-edge artifact when the\n"
        "        # animation was released in the same scheduler window as the final\n"
        "        # title publication. Give SurfaceFlinger one bounded beat, then\n"
        "        # revalidate every item of current-boot route authority.\n"
        "        echo \"event=title-settle-begin milliseconds=750 uptime=$(cat /proc/uptime 2>/dev/null)\" >> \"$LOG\"\n"
        "        chmod 0644 \"$LOG\"\n"
        "        \"$TOOLBOX\" usleep 750000\n"
        "        if [ \"$(getprop \"$ROUTE_PROPERTY\" 2>/dev/null)\" != \"$PHYSICAL_ROUTE\" ] \\\n"
        "                || [ \"$(getprop \"$EFFECTIVE_ROUTE_PROPERTY\" 2>/dev/null)\" != \"rockbox\" ] \\\n"
        "                || [ \"$(getprop \"$DISPATCH_PROPERTY\" 2>/dev/null)\" != \"$BOOT_ID\" ] \\\n"
        "                || ! read_title_ready; then\n"
        '            RELEASE=""\n'
        "            echo \"event=title-settle-cancelled uptime=$(cat /proc/uptime 2>/dev/null)\" >> \"$LOG\"\n"
        "        else\n"
        "            echo \"event=title-settle-complete milliseconds=750 uptime=$(cat /proc/uptime 2>/dev/null)\" >> \"$LOG\"\n"
        "        fi\n"
        "        chmod 0644 \"$LOG\"\n",
        "bounded title settle",
    )
    original = V13.V12.GUARD_SOURCE.read_text(encoding="ascii")
    if text.count('\"$TOOLBOX\" usleep 750000') != original.count('\"$TOOLBOX\" usleep 750000') + 1:
        raise RuntimeError("V14 must add exactly one 750 ms presentation settle call")
    return text.encode("ascii")


def patch_image(name: str, image: bytes, guard: bytes) -> tuple[bytes, dict[str, object]]:
    tools = V13.V12.V7.V6.V5.V4.V3
    parts, mtk_header, entries = tools.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    path = "sbin/y2v40routeguard.sh"
    before = entry_map[path]["data"]
    if before != V13.V12.GUARD_SOURCE.read_bytes():
        raise RuntimeError(f"{name}: V13 guard preimage drifted")
    entry_map[path]["data"] = guard
    entry_map[path]["mode"] = 0o100750
    cpio = tools.PATCHER.build_cpio_newc(entries)
    ramdisk = tools.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = tools.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_header, final_entries = tools.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    if final_map[path]["data"] != guard:
        raise RuntimeError(f"{name}: guard reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"]
            or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"]
            or final_header[:4] != mtk_header[:4]
            or final_header[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {
        "before_sha256": digest(image),
        "after_sha256": digest(result),
        "guard_before_sha256": digest(before),
        "guard_after_sha256": digest(guard),
    }


def main() -> None:
    if file_hash(V13_PACKAGE) != V13_PACKAGE_SHA256:
        raise RuntimeError("frozen, fully read-back V13 package drifted")
    guard = v14_guard()
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    GUARD_AUDIT.write_bytes(guard)
    with zipfile.ZipFile(V13_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V13 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], reports[name] = patch_image(name, members[name], guard)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["publication_authorized"] = False
    manifest["physical_status"] = (
        "V13 proved real Android boot completion, responsive Rockbox, screen sleep "
        "and USB on/off, but transient upper artifacts failed the presentation gate; "
        "V14 not tested"
    )
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": V13_PACKAGE_SHA256,
        "stage": "post-boot-route-with-authenticated-title-compositor-settle",
    })
    manifest["v14_title_settle_correction"] = {
        "v13_boot_id": "2fb06665-9cd0-46f0-bcd2-5419e30884e2",
        "v13_proven": [
            "sys.boot_completed=1",
            "mBootCompleted=true",
            "User 0 RUNNING",
            "route readiness before HOME dispatch",
            "responsive Rockbox root",
            "screen timeout and power sleep",
            "USB mass-storage LUN attached and clean return",
        ],
        "v13_failure": "transient upper artifacts during animation-to-Rockbox handoff",
        "correction": (
            "after the protocol-v3 current-boot final-title record, wait exactly "
            "750 ms for compositor settle and revalidate physical route, effective "
            "route, dispatch boot ID and title record before release"
        ),
        "changed_entries": reports,
    }
    manifest["isolation_contract"]["changed_from_v13"] = [
        "boot.img:sbin/y2v40routeguard.sh",
        "recovery.img:sbin/y2v40routeguard.sh",
    ]
    manifest["isolation_contract"]["unchanged_from_v13"] = [
        "lk.bin",
        "logo.bin",
        "system.img",
        "Rockbox.apk",
        "native Rockbox core",
        "sbin/y2v36route.sh",
        "Stock 3.2.0 filesystem foundation",
    ]
    package_members = V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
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
        raise RuntimeError(f"unexpected V14 payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(
                V13.V12.V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                compress_type=zipfile.ZIP_DEFLATED, compresslevel=9,
            )
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V14 package CRC failed")
        inventory = [{
            "name": info.filename,
            "size": info.file_size,
            "sha256": digest(archive.read(info)),
        } for info in archive.infolist()]

    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "TEST_ONLY_NOT_FOR_PUBLICATION",
        "package": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": file_hash(OUT),
        "base_package_sha256": V13_PACKAGE_SHA256,
        "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
        "changed_payloads": changed,
        "guard_sha256": digest(guard),
        "image_reports": reports,
        "device_accessed": False,
        "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
