#!/usr/bin/env python3
"""Build RC1: RC0 plus the accepted Beta V2 hidden-Stock cleanup."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RC0_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc0.py"
SPEC = importlib.util.spec_from_file_location("reset_rc0_frozen", RC0_PATH)
RC0 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(RC0)

BUILD_ID = "beta-v2.5-stock-3.2.0-reset-rc1"
BASE_PACKAGE = RC0.OUT
BASE_PACKAGE_SHA256 = "4f7a04116ae33a5324e399b3268809a729b25dd958a2ce16ce2bc9c9c5f6e0d1"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
ROUTE_SCRIPT = RC0.ROUTE_SCRIPT
GUARD_SCRIPT = RC0.GUARD_SCRIPT
CPIO_MTIME = 1799712000


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def patch_route(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = RC0.replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc0"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc1"',
        "RC1 route build identity",
    )
    preserved = r'''# Keep Stock 3.2's vendor process and services intact.  They own useful
# wake, sleep, USB and boot-completion behavior.  Cosmetic overlay suppression
# is deliberately outside this reset candidate.
echo "post_dispatch_stock_process=preserved uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
chmod 0644 "$LOG"
export_log
exit 0
'''
    cleanup = r'''# Match the accepted Beta V2 Rockbox-route ownership boundary.  Wait for
# current-boot title authentication, then remove only the hidden Stock launcher
# before it can leave StateBarService residue on the Rockbox framebuffer.
deferred_finish() {
    DEFERRED_TICKS=0
    while [ "$(getprop "$TITLE_PROPERTY" 2>/dev/null)" != "1" ] \
            && [ "$DEFERRED_TICKS" -lt 60 ]; do
        pause_one_second
        DEFERRED_TICKS=$((DEFERRED_TICKS + 1))
    done
    pause_one_second
    pause_one_second
    if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then
        echo "deferred_stock_isolation=begin uptime=$(cat /proc/uptime 2>/dev/null)"
        pm disable "$STOCK_BOOT"
        am force-stop "$STOCK_PACKAGE"
        pm disable "$STOCK_SD"
        pm disable "$STOCK_PLAY"
        pm disable "$STOCK_HOME"
        pm disable "$STOCK_MAIN"
        echo "deferred_stock_isolation=end uptime=$(cat /proc/uptime 2>/dev/null)"
    fi
    chmod 0644 "$LOG"
    export_log
}
deferred_finish >> "$LOG" 2>&1 &

exit 0
'''
    text = RC0.replace_once(text, preserved, cleanup, "hidden-Stock cleanup")
    required = (
        'pm disable "$STOCK_BOOT"', 'am force-stop "$STOCK_PACKAGE"',
        'pm disable "$STOCK_SD"', 'pm disable "$STOCK_PLAY"',
        'pm disable "$STOCK_HOME"', 'pm disable "$STOCK_MAIN"',
        "pre_dispatch_rockbox_policy=unchanged", "sys.boot_completed",
    )
    if any(token not in text for token in required):
        raise RuntimeError("RC1 route cleanup contract is incomplete")
    if "post_dispatch_stock_process=preserved" in text:
        raise RuntimeError("RC0 Stock-process preservation survived RC1")
    return text.encode("ascii")


def patch_guard(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = RC0.replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc0"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc1"',
        "RC1 guard build identity",
    )
    return text.encode("ascii")


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = RC0.V2.BASE.parse_ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    before: dict[str, str] = {}
    after: dict[str, str] = {}
    for path, transform in ((ROUTE_SCRIPT, patch_route), (GUARD_SCRIPT, patch_guard)):
        if path not in entry_map:
            raise RuntimeError(f"{name} lacks {path}")
        before[path] = digest(entry_map[path]["data"])
        entry_map[path]["data"] = transform(entry_map[path]["data"])
        entry_map[path]["mtime"] = CPIO_MTIME
        after[path] = digest(entry_map[path]["data"])
    cpio = RC0.PATCHER.build_cpio_newc(entries)
    ramdisk = RC0.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = RC0.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_header, final_entries = RC0.V2.BASE.parse_ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    for path in (ROUTE_SCRIPT, GUARD_SCRIPT):
        if final_map[path]["data"] != entry_map[path]["data"]:
            raise RuntimeError(f"{name}:{path} reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"]
            or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"]
            or final_header[:4] != mtk_header[:4]
            or final_header[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, {
        "before_sha256": digest(image), "after_sha256": digest(result),
        "changed_ramdisk_payloads": [ROUTE_SCRIPT, GUARD_SCRIPT],
        "before_scripts": before, "after_scripts": after,
        "kernel_unchanged": True,
    }


def main() -> None:
    if not BASE_PACKAGE.is_file() or file_hash(BASE_PACKAGE) != BASE_PACKAGE_SHA256:
        raise RuntimeError("frozen, fully read-back RC0 package is missing or drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BASE_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("RC0 ZIP CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name])

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "parent_commit": RC0.V2.git("rev-parse", "HEAD"),
        "main_commit": RC0.V2.git("rev-parse", "main"),
        "frozen_runtime_base_sha256": BASE_PACKAGE_SHA256,
        "stage": "reset-v2-runtime-stock-3.2.0-hidden-stock-cleanup-no-fm",
    })
    manifest["physical_status"] = "RC0 visual gate failed; RC1 not tested"
    manifest["publication_authorized"] = False
    manifest.pop("reset_rc0", None)
    manifest["reset_rc1"] = {
        "scope": "RC0 plus accepted Beta V2 Rockbox-route hidden-Stock cleanup",
        "changed_from_readback_verified_rc0": image_reports,
        "real_boot_completion_before_dispatch": True,
        "rockbox_package_mutation_during_startup": False,
        "hidden_stock_cleanup_after_title": True,
        "stock_route_reenables_components_before_launch": True,
        "continuous_process_kill_loop": False,
        "global_presentation_fail_open_seconds": 75,
        "excluded_lineage": "V9 through V21",
    }
    manifest["isolation_contract"]["changed_from_reset_rc0"] = [
        "boot.img:sbin/y2v36route.sh:hidden-Stock cleanup",
        "boot.img:sbin/y2v40routeguard.sh:build identity only",
        "recovery.img:sbin/y2v36route.sh:hidden-Stock cleanup",
        "recovery.img:sbin/y2v40routeguard.sh:build identity only",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n" for name in sorted(RC0.V2.PACKAGE_MEMBERS)
    ).encode("ascii")
    changed = sorted(name for name in RC0.V2.PACKAGE_MEMBERS
                     if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected RC1 payload delta: {changed}")
    ordered = RC0.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(RC0.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("RC1 ZIP CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [{"name": info.filename, "size": info.file_size,
                      "sha256": digest(archive.read(info))}
                     for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY", "package": str(OUT),
        "bytes": OUT.stat().st_size, "sha256": file_hash(OUT),
        "base_package_sha256": BASE_PACKAGE_SHA256,
        "changed_payloads": changed, "image_reports": image_reports,
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
