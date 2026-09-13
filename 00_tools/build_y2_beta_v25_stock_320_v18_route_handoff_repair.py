#!/usr/bin/env python3
"""Build V18: repair the authenticated route handoff without changing system."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V17_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v17_bounded_overlay_guard.py"
SPEC = importlib.util.spec_from_file_location("v17_rejected_physical", V17_PATH)
V17 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V17)

BUILD_ID = "beta-v2.5-stock-3.2.0-v18-route-handoff-repair"
V17_PACKAGE = V17.OUT
V17_PACKAGE_SHA256 = "b09addf481b2f4adc1f576b31e6fae627d33b9f05b7efa4ee3498b8c1c642531"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
ROUTE_AUDIT = WORK / "y2v36route.v18.sh"
GUARD_AUDIT = WORK / "y2v40routeguard.v18.sh"
USB_GUARD_AUDIT = WORK / "y2v39usbguard.v18.sh"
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


def v18_route(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = replace_once(
        text,
        "# Beta V2.5 V13: publish the route early, but never shell-launch the HOME\n"
        "# router until Android has genuinely completed boot. This restores the\n"
        "# physically accepted Beta V2 post-completion bring-to-front invariant.\n"
        'BUILD="y2-beta-v2.5-v13-post-boot-dispatch"',
        "# Beta V2.5 V18: retain the accepted early Rockbox route and verify the\n"
        "# volatile property handoff before dispatch. Keep the root-owned current-boot\n"
        "# route record as the durable authority used by the presentation guard.\n"
        'BUILD="y2-beta-v2.5-v18-route-handoff-repair"',
        "route identity",
    )
    before = '''setprop "$EFFECTIVE_ROUTE_PROPERTY" "$ROUTE"
setprop "$DISPATCH_PROPERTY" ""
'''
    after = r'''ROUTE_FILE_DURABLE=0
FILE_PHYSICAL=$(read_kv "$ROUTE_FILE" physical_route)
FILE_ROUTE=$(read_kv "$ROUTE_FILE" route)
FILE_BOOT_ID=$(read_kv "$ROUTE_FILE" boot_id)
if [ "$FILE_PHYSICAL" = "$PHYSICAL_ROUTE" ] &&
   [ "$FILE_ROUTE" = "$ROUTE" ] &&
   [ "$FILE_BOOT_ID" = "$BOOT_ID" ]; then
    ROUTE_FILE_DURABLE=1
fi
if [ "$ROUTE_FILE_DURABLE" -ne 1 ]; then
    rm -f "$ROUTE_TMP" 2>/dev/null
    echo "result=effective-route-file-verification-failed physical=$FILE_PHYSICAL route=$FILE_ROUTE boot_id=$FILE_BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi
EFFECTIVE_ROUTE_PUBLISHED=0
EFFECTIVE_ROUTE_ATTEMPT=0
while [ "$EFFECTIVE_ROUTE_ATTEMPT" -lt 30 ]; do
    setprop "$EFFECTIVE_ROUTE_PROPERTY" "$ROUTE"
    OBSERVED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    echo "effective_route_publish attempt=$EFFECTIVE_ROUTE_ATTEMPT wanted=$ROUTE observed=$OBSERVED_ROUTE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    if [ "$OBSERVED_ROUTE" = "$ROUTE" ]; then
        EFFECTIVE_ROUTE_PUBLISHED=1
        break
    fi
    EFFECTIVE_ROUTE_ATTEMPT=$((EFFECTIVE_ROUTE_ATTEMPT + 1))
    sleep 0.1
done
if [ "$EFFECTIVE_ROUTE_PUBLISHED" -ne 1 ]; then
    echo "result=effective-route-publication-timeout attempts=$EFFECTIVE_ROUTE_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    chmod 0644 "$LOG"
    export_log
    exit 0
fi
setprop "$DISPATCH_PROPERTY" ""
'''
    text = replace_once(text, before, after, "verified route publication")
    return text.encode("ascii")


def v18_guard() -> bytes:
    text = V17.v17_route_guard().decode("ascii")
    text = replace_once(
        text,
        "# Beta V2.5 V17: retain two proven 500 ms pre-reveal absence checks and\n"
        "# bind later USB cleanup to exact current-boot process identity only.\n"
        "# Never disable components and never touch the Stock or Settings routes.\n"
        'BUILD="y2-beta-v2.5-v17-bounded-overlay-guard"',
        "# Beta V2.5 V18: preserve V17's bounded overlay handling and repair only\n"
        "# the authenticated route handoff. A root-owned record must match the current\n"
        "# boot ID and physical route before it can heal a missing volatile property.\n"
        'BUILD="y2-beta-v2.5-v18-route-handoff-repair"',
        "guard identity",
    )
    text = replace_once(
        text,
        'TITLE_PREF_PATHS="/data/data/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml /data/user/0/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml"\n',
        'TITLE_PREF_PATHS="/data/data/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml /data/user/0/org.rockbox/shared_prefs/y2_boot_title_ready_ipc.xml"\n'
        'ROUTE_FILE=""\n',
        "route file state",
    )
    helper = r'''
read_kv() {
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
    if [ "$FILE_PHYSICAL" != "$PHYSICAL_ROUTE" ] ||
       [ "$FILE_BOOT_ID" != "$BOOT_ID" ]; then
        RESOLVED_ROUTE=""
        return 1
    fi
    case "$FILE_ROUTE" in rockbox|stock|settings) ;; *) RESOLVED_ROUTE=""; return 1 ;; esac
    RESOLVED_ROUTE="$FILE_ROUTE"
    OBSERVED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
    if [ "$OBSERVED_ROUTE" != "$RESOLVED_ROUTE" ]; then
        setprop "$EFFECTIVE_ROUTE_PROPERTY" "$RESOLVED_ROUTE"
        HEALED_ROUTE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)
        echo "event=effective-route-file-authority route=$RESOLVED_ROUTE previous=$OBSERVED_ROUTE healed=$HEALED_ROUTE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    fi
    return 0
}

'''
    text = replace_once(text, "pause_one_second() { \"$TOOLBOX\" sleep 1; }\n\n", "pause_one_second() { \"$TOOLBOX\" sleep 1; }\n" + helper, "route resolver")
    text = replace_once(
        text,
        '    [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ] &&\n'
        '        [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" = "rockbox" ] &&\n',
        '    [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ] &&\n'
        '        resolve_effective_route && [ "$RESOLVED_ROUTE" = "rockbox" ] &&\n',
        "suppression authority fallback",
    )
    text = replace_once(
        text,
        'LOG="$DATA_ROOT/v25-v12-presentation-$BOOT_ID.txt"\n',
        'LOG="$DATA_ROOT/v25-v12-presentation-$BOOT_ID.txt"\n'
        'ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"\n',
        "current boot route file",
    )
    text = replace_once(
        text,
        '    CANDIDATE=$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)\n'
        '    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac\n',
        '    ROUTE=""\n'
        '    CANDIDATE=""\n'
        '    if resolve_effective_route; then CANDIDATE="$RESOLVED_ROUTE"; fi\n'
        '    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac\n',
        "non-sticky main route resolution",
    )
    text = replace_once(
        text,
        '                || [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" != "rockbox" ] \\\n',
        '                || ! resolve_effective_route || [ "$RESOLVED_ROUTE" != "rockbox" ] \\\n',
        "pre-reveal route revalidation",
    )
    text = replace_once(
        text,
        '# Preserve the accepted post-title broker used by Boot Settings and USB.\n'
        'while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do\n'
        '    if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then\n'
        '        run_system_broker\n'
        '    fi\n'
        '    pause_one_second\n'
        'done\n',
        '# Preserve the accepted post-title broker used by Boot Settings and USB.\n'
        '# Revalidate the current-boot durable route and heal the volatile property\n'
        '# on every session tick; never retain an earlier route after resolution fails.\n'
        'while [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ]; do\n'
        '    ROUTE=""\n'
        '    if resolve_effective_route; then ROUTE="$RESOLVED_ROUTE"; fi\n'
        '    if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then\n'
        '        run_system_broker\n'
        '    fi\n'
        '    pause_one_second\n'
        'done\n',
        "session-long route revalidation",
    )
    return text.encode("ascii")


def v18_usb_guard() -> bytes:
    text = V17.v17_usb_guard().decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta-v2.5-v17-bounded-exact-pid-usb-overlay-guard"',
        'BUILD="y2-beta-v2.5-v18-current-boot-route-usb-overlay-guard"',
        "USB guard identity",
    )
    text = replace_once(
        text,
        'LOG="$DATA_ROOT/usb-root-broker-$BOOT_ID.txt"\n'
        'PHYSICAL_ROUTE=$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)\n',
        'LOG="$DATA_ROOT/usb-root-broker-$BOOT_ID.txt"\n'
        'PHYSICAL_ROUTE=$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)\n'
        'ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"\n',
        "USB current-boot route file",
    )
    helper = r'''
read_kv() {
    FILE="$1"
    KEY="$2"
    [ -r "$FILE" ] || return 1
    while IFS= read LINE || [ -n "$LINE" ]; do
        case "$LINE" in "$KEY="*) echo "${LINE#*=}"; return 0 ;; esac
    done < "$FILE"
    return 1
}

resolve_current_route() {
    USB_FILE_PHYSICAL=$(read_kv "$ROUTE_FILE" physical_route)
    USB_FILE_ROUTE=$(read_kv "$ROUTE_FILE" route)
    USB_FILE_BOOT_ID=$(read_kv "$ROUTE_FILE" boot_id)
    if [ "$USB_FILE_PHYSICAL" != "$PHYSICAL_ROUTE" ] ||
       [ "$USB_FILE_BOOT_ID" != "$BOOT_ID" ]; then
        USB_RESOLVED_ROUTE=""
        return 1
    fi
    case "$USB_FILE_ROUTE" in rockbox|stock|settings) ;; *) USB_RESOLVED_ROUTE=""; return 1 ;; esac
    USB_RESOLVED_ROUTE="$USB_FILE_ROUTE"
    USB_OBSERVED_ROUTE=$(getprop "$ROUTE_PROPERTY" 2>/dev/null)
    if [ "$USB_OBSERVED_ROUTE" != "$USB_RESOLVED_ROUTE" ]; then
        setprop "$ROUTE_PROPERTY" "$USB_RESOLVED_ROUTE"
    fi
    return 0
}

'''
    text = replace_once(text, "log_event() {\n", helper + "log_event() {\n", "USB route resolver")
    text = replace_once(
        text,
        '        [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "rockbox" ] &&\n',
        '        resolve_current_route && [ "$USB_RESOLVED_ROUTE" = "rockbox" ] &&\n',
        "USB durable route authority",
    )
    return text.encode("ascii")


def patch_image(name: str, image: bytes, route: bytes, guard: bytes, usb_guard: bytes):
    tools = V17.V15.V14.V13.V12.V7.V6.V5.V4.V3
    parts, mtk_header, entries = tools.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    changes = {}
    for path, data in (("sbin/y2v36route.sh", route), ("sbin/y2v40routeguard.sh", guard),
                       ("sbin/y2v39usbguard.sh", usb_guard)):
        before = entry_map[path]["data"]
        entry_map[path]["data"] = data
        entry_map[path]["mode"] = 0o100750
        changes[path] = {"before_sha256": digest(before), "after_sha256": digest(data)}
    cpio = tools.PATCHER.build_cpio_newc(entries)
    ramdisk = tools.PATCHER.build_mtk_ramdisk(mtk_header, cpio)
    result = tools.PATCHER.build_boot_image(parts, ramdisk)
    final_parts, final_header, final_entries = tools.ramdisk(result)
    final_map = {entry["name"]: entry for entry in final_entries}
    if (final_map["sbin/y2v36route.sh"]["data"] != route
            or final_map["sbin/y2v40routeguard.sh"]["data"] != guard
            or final_map["sbin/y2v39usbguard.sh"]["data"] != usb_guard):
        raise RuntimeError(f"{name}: route handoff reconstruction mismatch")
    if (final_parts["kernel"] != parts["kernel"] or final_parts["second"] != parts["second"]
            or final_parts["dt"] != parts["dt"] or final_header[:4] != mtk_header[:4]
            or final_header[8:] != mtk_header[8:]):
        raise RuntimeError(f"{name}: non-ramdisk fields drifted")
    return result, changes


def main() -> None:
    if file_hash(V17_PACKAGE) != V17_PACKAGE_SHA256:
        raise RuntimeError("frozen, physically rejected V17 package drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(V17_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V17 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    tools = V17.V15.V14.V13.V12.V7.V6.V5.V4.V3
    _, _, source_entries = tools.ramdisk(original["boot.img"])
    source_map = {entry["name"]: entry for entry in source_entries}
    route = v18_route(source_map["sbin/y2v36route.sh"]["data"])
    guard = v18_guard()
    usb_guard = v18_usb_guard()
    ROUTE_AUDIT.write_bytes(route)
    GUARD_AUDIT.write_bytes(guard)
    USB_GUARD_AUDIT.write_bytes(usb_guard)
    reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], reports[name] = patch_image(name, members[name], route, guard, usb_guard)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["physical_status"] = "V17 failed: valid Rockbox title/root existed behind animation while effective route property was blank; V18 not tested"
    manifest["build_identity"].update({"build_id": BUILD_ID, "frozen_runtime_base_sha256": V17_PACKAGE_SHA256,
                                         "stage": "verified-and-durable-authenticated-route-handoff"})
    manifest["v18_route_handoff_correction"] = {
        "v17_boot_id": "cfe393c6-51f2-4f0d-969a-0ee13fbe7fef",
        "observed": "Rockbox resumed and published a current-boot protocol-v3 title record, but y2.firmware.effective_route was blank and bootanimation remained running",
        "dispatcher": "verified atomic current-boot route record plus bounded property set/get verification before dispatch",
        "guard": "root-owned current-boot route record is authoritative for all route values, with non-sticky session-long volatile-property healing",
        "usb_guard": "the same exact current-boot route record remains authoritative throughout USB monitoring",
        "system_partition_changed": False,
        "component_state_mutation": False,
        "userdata_or_media_mutation": False,
        "changed_entries": reports,
    }
    manifest["image_contract"] = {
        "system_decoded_sha256": manifest["system"]["raw_sha256"],
        "system_decoded_size": manifest["system"]["raw_bytes"],
        "system_format": "Android sparse without FILL chunks",
        "system_sparse_sha256": manifest["system"]["sparse_sha256"],
    }
    manifest["isolation_contract"]["changed_from_v17"] = [
        "boot.img:sbin/y2v36route.sh", "boot.img:sbin/y2v40routeguard.sh",
        "boot.img:sbin/y2v39usbguard.sh", "recovery.img:sbin/y2v36route.sh",
        "recovery.img:sbin/y2v40routeguard.sh", "recovery.img:sbin/y2v39usbguard.sh",
    ]
    package_members = V17.V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(f"{digest(members[name])}  {name}\n" for name in sorted(package_members)).encode("ascii")
    changed = sorted(name for name in package_members if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V18 payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V17.V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V18 package CRC failed")
        inventory = [{"name": info.filename, "size": info.file_size, "sha256": digest(archive.read(info))}
                     for info in archive.infolist()]
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    WRITER_MANIFEST.write_text(json.dumps({"output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
                                           "members": inventory}, indent=2, sort_keys=True) + "\n")
    report = {"status": "TEST_ONLY_NOT_FOR_PUBLICATION", "package": str(OUT), "bytes": OUT.stat().st_size,
              "sha256": file_hash(OUT), "base_package_sha256": V17_PACKAGE_SHA256,
              "writer_manifest": str(WRITER_MANIFEST), "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
              "changed_payloads": changed, "route_sha256": digest(route), "guard_sha256": digest(guard),
              "usb_guard_sha256": digest(usb_guard),
              "system_img_unchanged": members["system.img"] == original["system.img"], "image_reports": reports,
              "device_accessed": False, "physical_tested": False, "publication_authorized": False}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
