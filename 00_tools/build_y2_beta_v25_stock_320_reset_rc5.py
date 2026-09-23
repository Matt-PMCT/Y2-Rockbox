#!/usr/bin/env python3
"""Build RC5: preserve RC4 and repair durable route handoff."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RC4_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc4.py"
SPEC = importlib.util.spec_from_file_location("reset_rc4_frozen", RC4_PATH)
RC4 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(RC4)
RC3 = RC4.RC3
RC2 = RC4.RC2
RC1 = RC2.RC1

BUILD_ID = "beta-v2.5-stock-3.2.0-reset-rc5"
BASE_PACKAGE = RC4.OUT
BASE_PACKAGE_SHA256 = "3c154a219b4e44da909ef29446b8aa64e91a12282a29d47dc21c6e65ac9c66a8"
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
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc4"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc5"',
        "RC5 route build identity",
    )
    record_anchor = r'''} > "$ROUTE_TMP" && chmod 0644 "$ROUTE_TMP" && mv "$ROUTE_TMP" "$ROUTE_FILE"
setprop "$EFFECTIVE_ROUTE_PROPERTY" "$ROUTE"
setprop "$DISPATCH_PROPERTY" ""
'''
    durable_record = r'''} > "$ROUTE_TMP" && chmod 0644 "$ROUTE_TMP" && mv "$ROUTE_TMP" "$ROUTE_FILE"

resolve_current_route() {
    FILE_PHYSICAL=$(read_kv "$ROUTE_FILE" physical_route)
    FILE_ROUTE=$(read_kv "$ROUTE_FILE" route)
    FILE_BOOT_ID=$(read_kv "$ROUTE_FILE" boot_id)
    if [ "$FILE_PHYSICAL" != "$PHYSICAL_ROUTE" ] \
            || [ "$FILE_ROUTE" != "$ROUTE" ] \
            || [ "$FILE_BOOT_ID" != "$BOOT_ID" ]; then
        return 1
    fi
    case "$FILE_ROUTE" in rockbox|stock|settings) ;; *) return 1 ;; esac
    OBSERVED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    if [ "$OBSERVED_ROUTE" != "$FILE_ROUTE" ]; then
        setprop "$EFFECTIVE_ROUTE_PROPERTY" "$FILE_ROUTE"
        HEALED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
        echo "effective_route_file_authority route=$FILE_ROUTE previous=$OBSERVED_ROUTE healed=$HEALED_ROUTE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    fi
    [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" = "$FILE_ROUTE" ]
}

if ! resolve_current_route; then
    echo "result=effective-route-record-or-publication-failed uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi
setprop "$DISPATCH_PROPERTY" ""
'''
    text = RC1.RC0.replace_once(text, record_anchor, durable_record,
                                "RC5 durable route authority")
    old_revalidation = r'''    if [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ] \
            || [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" != "$ROUTE" ] \
            || [ "$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ]; then
'''
    new_revalidation = r'''    if [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ] \
            || ! resolve_current_route \
            || [ "$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ]; then
'''
    text = RC1.RC0.replace_once(text, old_revalidation, new_revalidation,
                                "RC5 cleanup durable-route revalidation")
    if (text.count('bounded_cleanup_command "$CLEANUP_RESULT" pm disable') != 1
            or text.count('bounded_cleanup_command "$CLEANUP_RESULT" am force-stop') != 1
            or text.count('setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"') != 1):
        raise RuntimeError("RC5 parallel cleanup worker contract is incomplete")
    return text.encode("ascii")


def patch_guard(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = RC1.RC0.replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc4"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc5"',
        "RC5 guard build identity",
    )
    text = RC1.RC0.replace_once(
        text,
        'LOG="$DATA_ROOT/p14-v8-presentation-$BOOT_ID.txt"\n',
        'LOG="$DATA_ROOT/p14-v8-presentation-$BOOT_ID.txt"\n'
        'ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"\n',
        "RC5 guard current-boot route file",
    )
    resolver = r'''read_kv() {
    FILE="$1"
    KEY="$2"
    [ -r "$FILE" ] || return 1
    while IFS= read LINE || [ -n "$LINE" ]; do
        case "$LINE" in "$KEY="*) echo "${LINE#*=}"; return 0 ;; esac
    done < "$FILE"
    return 1
}

resolve_effective_route() {
    FILE_PHYSICAL=$(read_kv "$ROUTE_FILE" physical_route)
    FILE_ROUTE=$(read_kv "$ROUTE_FILE" route)
    FILE_BOOT_ID=$(read_kv "$ROUTE_FILE" boot_id)
    if [ "$FILE_PHYSICAL" != "$PHYSICAL_ROUTE" ] \
            || [ "$FILE_BOOT_ID" != "$BOOT_ID" ]; then
        RESOLVED_ROUTE=""
        return 1
    fi
    case "$FILE_ROUTE" in rockbox|stock|settings) ;; *) RESOLVED_ROUTE=""; return 1 ;; esac
    RESOLVED_ROUTE="$FILE_ROUTE"
    OBSERVED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    if [ "$OBSERVED_ROUTE" != "$RESOLVED_ROUTE" ]; then
        setprop "$EFFECTIVE_ROUTE_PROPERTY" "$RESOLVED_ROUTE"
        HEALED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
        log_event "event=effective-route-file-authority route=$RESOLVED_ROUTE previous=$OBSERVED_ROUTE healed=$HEALED_ROUTE"
    fi
    [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" = "$RESOLVED_ROUTE" ]
}

'''
    text = RC1.RC0.replace_once(
        text,
        'ROUTE=""\nPRESENTATION_RELEASED=0\n',
        resolver + 'ROUTE=""\nPRESENTATION_RELEASED=0\n',
        "RC5 guard durable route resolver",
    )
    old_resolution = r'''    CANDIDATE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
'''
    new_resolution = r'''    ROUTE=""
    CANDIDATE=""
    if resolve_effective_route; then CANDIDATE="$RESOLVED_ROUTE"; fi
    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac
'''
    text = RC1.RC0.replace_once(text, old_resolution, new_resolution,
                                "RC5 non-sticky durable route resolution")
    begin = text.index('if [ -n "$RELEASE" ]; then')
    gate = text.index('setprop "$TITLE_PROPERTY" 1', begin)
    request = text.index('setprop "$CLEANUP_REQUEST_PROPERTY" "$BOOT_ID"')
    ack = text.index('event=pre-reveal-stock-isolation-ack')
    if not request < ack < begin < gate:
        raise RuntimeError("RC5 request/ack does not precede title gate")
    if ('am force-stop "$STOCK_PACKAGE"' in text
            or 'pm disable "$STOCK_' in text):
        raise RuntimeError("blocking Stock cleanup leaked into presentation guard")
    if any(token in text for token in ("kill -9", "StateBarService", "mCurrentFocus")):
        raise RuntimeError("unbounded/later-generation suppression leaked into RC5")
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
        raise RuntimeError("frozen, fully read-back RC4 package is missing or drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BASE_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("RC4 ZIP CRC failed")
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
    manifest["physical_status"] = "RC4 passed Rockbox and Stock 3.2 individually; Stock-to-Rockbox round-trip fell through the 75-second global bound after volatile effective route disappeared; RC5 not tested"
    manifest["publication_authorized"] = False
    manifest.pop("reset_rc4", None)
    manifest["reset_rc5"] = {
        "scope": "RC4 with current-boot root-owned route record authoritative and volatile-property healing",
        "changed_from_fully_readback_rc4": image_reports,
        "failed_rc4_roundtrip_boot_id": "ab4b77fe-2b84-4fd5-8e6a-2cd928ab8199",
        "failed_rc4_observation": "valid route record and Rockbox launch at uptime 17.82; effective property blank; cleanup refused; global release at 79.70",
        "route_record_requires_current_boot_id": True,
        "route_record_requires_physical_route_match": True,
        "volatile_effective_route_healed_from_record": True,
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
    manifest["isolation_contract"]["changed_from_reset_rc4"] = [
        "boot.img:sbin/y2v36route.sh:validate current-boot route record and heal effective route before dispatch/cleanup",
        "boot.img:sbin/y2v40routeguard.sh:resolve current route from authenticated record and heal volatile property",
        "recovery.img:sbin/y2v36route.sh:validate current-boot route record and heal effective route before dispatch/cleanup",
        "recovery.img:sbin/y2v40routeguard.sh:resolve current route from authenticated record and heal volatile property",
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
        raise RuntimeError(f"unexpected RC5 payload delta: {changed}")
    ordered = RC1.RC0.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(RC1.RC0.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("RC5 ZIP CRC failed")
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
