#!/usr/bin/env python3
"""Build RC4: preserve RC3 while parallelizing independent Stock disables."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RC3_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc3.py"
SPEC = importlib.util.spec_from_file_location("reset_rc3_frozen", RC3_PATH)
RC3 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(RC3)
RC2 = RC3.RC2
RC1 = RC2.RC1

BUILD_ID = "beta-v2.5-stock-3.2.0-reset-rc4"
BASE_PACKAGE = RC3.OUT
BASE_PACKAGE_SHA256 = "e2e9203c08893d5ec7c0131e174e1ad3ed7247e77a4f9838dd4880269a1a647a"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
ROUTE_SCRIPT = RC1.ROUTE_SCRIPT
GUARD_SCRIPT = RC1.GUARD_SCRIPT
CPIO_MTIME = 1799798400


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
    text = RC1.RC0.replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc3"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc4"',
        "RC4 route build identity",
    )
    sequential = r'''    CLEANUP_OK=1
    CLEANUP_STEP=0
    echo "pre_reveal_stock_isolation=begin route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)"
    for CLEANUP_COMPONENT in "$STOCK_BOOT" "$STOCK_SD" "$STOCK_PLAY" "$STOCK_HOME" "$STOCK_MAIN"; do
        CLEANUP_STEP=$((CLEANUP_STEP + 1))
        CLEANUP_RESULT="$DATA_ROOT/.rc2-cleanup-$BOOT_ID-$CLEANUP_STEP-$$.txt"
        bounded_cleanup_command "$CLEANUP_RESULT" pm disable "$CLEANUP_COMPONENT"
        CLEANUP_EXIT=$?
        echo "pre_reveal_stock_isolation=disable step=$CLEANUP_STEP component=$CLEANUP_COMPONENT exit=$CLEANUP_EXIT"
        cat "$CLEANUP_RESULT"
        rm -f "$CLEANUP_RESULT"
        [ "$CLEANUP_EXIT" -eq 0 ] || CLEANUP_OK=0
    done
    CLEANUP_RESULT="$DATA_ROOT/.rc2-cleanup-$BOOT_ID-force-stop-$$.txt"
'''
    parallel = r'''    CLEANUP_OK=1
    echo "pre_reveal_stock_isolation=begin-parallel route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)"
    disable_cleanup_component() {
        CLEANUP_STEP="$1"
        CLEANUP_COMPONENT="$2"
        CLEANUP_RESULT="$DATA_ROOT/.rc4-cleanup-$BOOT_ID-$CLEANUP_STEP-$$.txt"
        CLEANUP_STATUS="$DATA_ROOT/.rc4-cleanup-$BOOT_ID-$CLEANUP_STEP-$$.status"
        bounded_cleanup_command "$CLEANUP_RESULT" pm disable "$CLEANUP_COMPONENT"
        echo "$?" > "$CLEANUP_STATUS"
    }
    disable_cleanup_component 1 "$STOCK_BOOT" & CLEANUP_PID_1=$!
    disable_cleanup_component 2 "$STOCK_SD" & CLEANUP_PID_2=$!
    disable_cleanup_component 3 "$STOCK_PLAY" & CLEANUP_PID_3=$!
    disable_cleanup_component 4 "$STOCK_HOME" & CLEANUP_PID_4=$!
    disable_cleanup_component 5 "$STOCK_MAIN" & CLEANUP_PID_5=$!
    wait "$CLEANUP_PID_1" 2>/dev/null
    wait "$CLEANUP_PID_2" 2>/dev/null
    wait "$CLEANUP_PID_3" 2>/dev/null
    wait "$CLEANUP_PID_4" 2>/dev/null
    wait "$CLEANUP_PID_5" 2>/dev/null
    for CLEANUP_STEP in 1 2 3 4 5; do
        CLEANUP_RESULT="$DATA_ROOT/.rc4-cleanup-$BOOT_ID-$CLEANUP_STEP-$$.txt"
        CLEANUP_STATUS="$DATA_ROOT/.rc4-cleanup-$BOOT_ID-$CLEANUP_STEP-$$.status"
        CLEANUP_EXIT="$(cat "$CLEANUP_STATUS" 2>/dev/null)"
        echo "pre_reveal_stock_isolation=disable-parallel step=$CLEANUP_STEP exit=$CLEANUP_EXIT"
        cat "$CLEANUP_RESULT"
        rm -f "$CLEANUP_RESULT" "$CLEANUP_STATUS"
        [ "$CLEANUP_EXIT" = "0" ] || CLEANUP_OK=0
    done
    echo "pre_reveal_stock_isolation=parallel-disables-complete uptime=$(cat /proc/uptime 2>/dev/null)"
    CLEANUP_RESULT="$DATA_ROOT/.rc4-cleanup-$BOOT_ID-force-stop-$$.txt"
'''
    text = RC1.RC0.replace_once(text, sequential, parallel,
                                "RC4 parallel independent component disables")
    text = text.replace("pre_reveal_stock_isolation=result-success",
                        "pre_reveal_stock_isolation=result-success-parallel", 1)
    if (text.count('bounded_cleanup_command "$CLEANUP_RESULT" pm disable') != 1
            or text.count('bounded_cleanup_command "$CLEANUP_RESULT" am force-stop') != 1
            or text.count('setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"') != 1):
        raise RuntimeError("RC4 parallel cleanup worker contract is incomplete")
    return text.encode("ascii")


def patch_guard(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = RC1.RC0.replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc3"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc4"',
        "RC4 guard build identity",
    )
    begin = text.index('if [ -n "$RELEASE" ]; then')
    gate = text.index('setprop "$TITLE_PROPERTY" 1', begin)
    request = text.index('setprop "$CLEANUP_REQUEST_PROPERTY" "$BOOT_ID"')
    ack = text.index('event=pre-reveal-stock-isolation-ack')
    if not request < ack < begin < gate:
        raise RuntimeError("RC4 request/ack does not precede title gate")
    if ('am force-stop "$STOCK_PACKAGE"' in text
            or 'pm disable "$STOCK_' in text):
        raise RuntimeError("blocking Stock cleanup leaked into presentation guard")
    if any(token in text for token in ("kill -9", "StateBarService", "mCurrentFocus")):
        raise RuntimeError("unbounded/later-generation suppression leaked into RC4")
    return text.encode("ascii")


def patch_image(name: str, image: bytes) -> tuple[bytes, dict[str, object]]:
    parts, mtk_header, entries = RC1.RC0.V2.BASE.parse_ramdisk(image)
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
    cpio = RC1.RC0.PATCHER.build_cpio_newc(entries)
    ramdisk = RC1.RC0.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = RC1.RC0.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_header, final_entries = RC1.RC0.V2.BASE.parse_ramdisk(result)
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
        raise RuntimeError("frozen, fully read-back RC3 package is missing or drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BASE_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("RC3 ZIP CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = patch_image(name, members[name])

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "parent_commit": RC1.RC0.V2.git("rev-parse", "HEAD"),
        "main_commit": RC1.RC0.V2.git("rev-parse", "main"),
        "frozen_runtime_base_sha256": BASE_PACKAGE_SHA256,
        "stage": "reset-v2-runtime-stock-3.2.0-pre-reveal-hidden-stock-cleanup-no-fm",
    })
    manifest["physical_status"] = "RC3 artifact-free 29-second root and runtime gates passed; real sequential pm latency still consumed title dwell; RC4 not tested"
    manifest["publication_authorized"] = False
    manifest.pop("reset_rc3", None)
    manifest["reset_rc4"] = {
        "scope": "RC3 with five independent component disables executed concurrently before force-stop",
        "changed_from_fully_readback_rc3": image_reports,
        "real_boot_completion_before_dispatch": True,
        "rockbox_package_mutation_during_startup": False,
        "hidden_stock_cleanup_before_titlegate": True,
        "compositor_settle_seconds_before_titlegate": 0,
        "cleanup_request_after_dispatch": True,
        "cleanup_completion_wait_uses_direct_wait_with_3s_watchdog": True,
        "component_disables_parallel": True,
        "force_stop_after_all_disable_results": True,
        "stock_route_reenables_components_before_launch": True,
        "continuous_process_kill_loop": False,
        "global_presentation_fail_open_seconds": 75,
        "excluded_lineage": "V9 through V21",
    }
    manifest["isolation_contract"]["changed_from_reset_rc3"] = [
        "boot.img:sbin/y2v36route.sh:parallelize five independent disables; retain force-stop-last/ack-on-all-success",
        "boot.img:sbin/y2v40routeguard.sh:build identity only",
        "recovery.img:sbin/y2v36route.sh:parallelize five independent disables; retain force-stop-last/ack-on-all-success",
        "recovery.img:sbin/y2v40routeguard.sh:build identity only",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{digest(members[name])}  {name}\n"
        for name in sorted(RC1.RC0.V2.PACKAGE_MEMBERS)
    ).encode("ascii")
    changed = sorted(name for name in RC1.RC0.V2.PACKAGE_MEMBERS
                     if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected RC4 payload delta: {changed}")
    ordered = RC1.RC0.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(RC1.RC0.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("RC4 ZIP CRC failed")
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
