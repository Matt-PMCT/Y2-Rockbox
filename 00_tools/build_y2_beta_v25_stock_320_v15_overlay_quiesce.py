#!/usr/bin/env python3
"""Build V15 from frozen V14 with pre-reveal Stock overlay quiescence."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V14_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v14_candidate.py"
SPEC = importlib.util.spec_from_file_location("v14_frozen", V14_PATH)
V14 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V14)

BUILD_ID = "beta-v2.5-stock-3.2.0-v15-overlay-quiesce"
V14_PACKAGE = V14.OUT
V14_PACKAGE_SHA256 = "7008f885d6ee28b2b23f9a413532dd94d78e893bcc02c6e67f13ecd0703030a4"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
GUARD_AUDIT = WORK / "y2v40routeguard.v15.sh"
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


def v15_guard() -> bytes:
    text = V14.v14_guard().decode("ascii")
    text = replace_once(
        text,
        "# Beta V2.5 V14: retain V13's proven post-boot route, then hold the native\n"
        "# animation for a bounded 750 ms compositor settle after the authenticated\n"
        "# final-title record. Revalidate all current-boot authority before release.\n"
        'BUILD="y2-beta-v2.5-v14-authenticated-title-settle"',
        "# Beta V2.5 V15: keep the animation above Rockbox until hidden Stock 3.2's\n"
        "# route-inappropriate StateBarService owner is quiescent for two checks.\n"
        "# Never disable components and never touch the Stock or Settings routes.\n"
        'BUILD="y2-beta-v2.5-v15-pre-reveal-overlay-quiesce"',
        "guard identity",
    )
    text = replace_once(
        text,
        'ROCKBOX_PACKAGE="org.rockbox"\n',
        'ROCKBOX_PACKAGE="org.rockbox"\n'
        'STOCK_PACKAGE="com.innioasis.y2"\n'
        'STOCK_SUPPRESSED_PROPERTY="y2.v25.stock_suppressed"\n',
        "Stock overlay constants",
    )
    helper = r'''
suppression_authority_valid() {
    [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ] &&
        [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" = "rockbox" ] &&
        [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" = "$BOOT_ID" ] &&
        read_title_ready
}

stock_process_running() {
    STOCK_PS="$DATA_ROOT/.v15-stock-ps-$BOOT_ID-$$"
    ps > "$STOCK_PS" 2>/dev/null
    while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                rm -f "$STOCK_PS"
                return 0
                ;;
        esac
    done < "$STOCK_PS"
    rm -f "$STOCK_PS"
    return 1
}

kill_exact_stock_processes() {
    STOCK_PS="$DATA_ROOT/.v15-stock-kill-$BOOT_ID-$$"
    ps > "$STOCK_PS" 2>/dev/null
    while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                case "$PID" in ''|*[!0-9]*) continue ;; esac
                if suppression_authority_valid; then
                    echo "event=stock-overlay-kill process=$NAME pid=$PID action=exact-pid-kill uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
                    kill -9 "$PID" >> "$LOG" 2>&1
                    echo "event=stock-overlay-kill-result process=$NAME pid=$PID result=$? uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
                else
                    echo "event=stock-overlay-kill-refused process=$NAME pid=$PID reason=authority-changed uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
                fi
                ;;
        esac
    done < "$STOCK_PS"
    rm -f "$STOCK_PS"
}

suppress_hidden_stock_before_reveal() {
    [ "$SUPPRESS_EXHAUSTED" -eq 0 ] || return 1
    while [ "$SUPPRESS_ATTEMPT" -lt 8 ]; do
        if ! suppression_authority_valid; then
            SUPPRESS_EXHAUSTED=1
            echo "event=stock-overlay-quiesce-refused attempt=$SUPPRESS_ATTEMPT reason=authority-changed uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
            return 1
        fi
        SUPPRESS_ACTION="observe-absent"
        if stock_process_running; then
            SUPPRESS_ACTION="exact-pid-kill"
            kill_exact_stock_processes
            SUPPRESS_STABLE=0
        else
            SUPPRESS_STABLE=$((SUPPRESS_STABLE + 1))
        fi
        echo "event=stock-overlay-quiesce attempt=$SUPPRESS_ATTEMPT action=$SUPPRESS_ACTION stable=$SUPPRESS_STABLE uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        SUPPRESS_ATTEMPT=$((SUPPRESS_ATTEMPT + 1))
        if [ "$SUPPRESS_STABLE" -ge 2 ]; then
            setprop "$STOCK_SUPPRESSED_PROPERTY" "$BOOT_ID"
            echo "event=stock-overlay-quiescent boot_id=$BOOT_ID attempts=$SUPPRESS_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
            return 0
        fi
        [ "$SUPPRESS_ATTEMPT" -lt 8 ] && pause_one_second
    done
    SUPPRESS_EXHAUSTED=1
    echo "event=stock-overlay-quiesce-timeout attempts=$SUPPRESS_ATTEMPT uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
    return 1
}

'''
    text = replace_once(
        text,
        "run_system_broker() {\n",
        helper + "run_system_broker() {\n",
        "overlay quiescence helper",
    )
    text = replace_once(
        text,
        'setprop "$TITLE_PROPERTY" 0\n',
        'setprop "$TITLE_PROPERTY" 0\n'
        'setprop "$STOCK_SUPPRESSED_PROPERTY" ""\n'
        'SUPPRESS_ATTEMPT=0\nSUPPRESS_STABLE=0\nSUPPRESS_EXHAUSTED=0\n',
        "suppression property reset",
    )
    before = '''        # V13 physically exposed a transient upper-edge artifact when the
        # animation was released in the same scheduler window as the final
        # title publication. Give SurfaceFlinger one bounded beat, then
        # revalidate every item of current-boot route authority.
        echo "event=title-settle-begin milliseconds=750 uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        chmod 0644 "$LOG"
        "$TOOLBOX" usleep 750000
        if [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ] \\
                || [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" != "rockbox" ] \\
                || [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ] \\
                || ! read_title_ready; then
            RELEASE=""
            echo "event=title-settle-cancelled uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        else
            echo "event=title-settle-complete milliseconds=750 uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        fi
        chmod 0644 "$LOG"
'''
    after = '''        # Stock 3.2's Application starts StateBarService even when Rockbox is
        # the selected route. Its vendor window is not present in screencap but is
        # visible on the panel. Quiesce its owning process while bootanimation still
        # covers the display, then require two consecutive absent observations.
        if ! suppress_hidden_stock_before_reveal; then
            RELEASE=""
        fi
        if [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ] \\
                || [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" != "rockbox" ] \\
                || [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ] \\
                || [ "$(getprop "$STOCK_SUPPRESSED_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ] \\
                || stock_process_running \\
                || ! read_title_ready; then
            RELEASE=""
            echo "event=pre-reveal-revalidation-failed uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        else
            echo "event=pre-reveal-revalidation-passed uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"
        fi
        chmod 0644 "$LOG"
'''
    text = replace_once(text, before, after, "replace failed V14 settle")
    if 'usleep 750000' in text:
        raise RuntimeError("V15 must remove the ineffective V14 usleep")
    if 'am force-stop "$STOCK_PACKAGE"' in text:
        raise RuntimeError("V15 must never persistently force-stop Stock")
    if helper.count('kill -9 "$PID"') != 1:
        raise RuntimeError("V15 must use one exact-PID process-only kill site")
    if any(token in helper for token in ("pm disable", "pm enable", "set-stopped-state")):
        raise RuntimeError("V15 overlay helper must not mutate package/component state")
    return text.encode("ascii")


def patch_image(name: str, image: bytes, guard: bytes) -> tuple[bytes, dict[str, object]]:
    tools = V14.V13.V12.V7.V6.V5.V4.V3
    parts, mtk_header, entries = tools.ramdisk(image)
    entry_map = {entry["name"]: entry for entry in entries}
    path = "sbin/y2v40routeguard.sh"
    before = entry_map[path]["data"]
    if before != V14.v14_guard():
        raise RuntimeError(f"{name}: V14 guard preimage drifted")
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
    if file_hash(V14_PACKAGE) != V14_PACKAGE_SHA256:
        raise RuntimeError("frozen, physically rejected V14 package drifted")
    guard = v15_guard()
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    GUARD_AUDIT.write_bytes(guard)
    with zipfile.ZipFile(V14_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V14 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], reports[name] = patch_image(name, members[name], guard)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["publication_authorized"] = False
    manifest["physical_status"] = (
        "V14 reached responsive Rockbox in 25 seconds with working screen timeout "
        "and USB, but persistent upper-right vendor-overlay artifacts failed; V15 not tested"
    )
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "frozen_runtime_base_sha256": V14_PACKAGE_SHA256,
        "stage": "authenticated-title-with-pre-reveal-stock-overlay-quiescence",
    })
    manifest["v15_overlay_quiesce_correction"] = {
        "v14_boot_id": "8f1e0ca8-decb-423c-8c41-ebebf7a39017",
        "v14_failure": "upper-right artifacts start at Rockbox title and persist into root",
        "proof": [
            "physical panel showed artifacts while 480x360 Android screencap was clean",
            "logcat showed com.innioasis.y2 Y1Application starting StateBarService",
            "USB broker force-stop destroyed the vendor window",
            "Rockbox APK/native and display stack equal accepted Beta V2",
        ],
        "correction": (
            "on the Rockbox route only, keep bootanimation visible after authenticated title; "
            "kill only exact hidden Stock process PIDs when present without setting package "
            "stopped state; require two consecutive absent checks; "
            "then revalidate boot ID, physical/effective route, dispatch, suppression property "
            "and title record before presentation release"
        ),
        "component_state_mutation": False,
        "stock_route_mutation": False,
        "changed_entries": reports,
    }
    manifest["isolation_contract"]["changed_from_v14"] = [
        "boot.img:sbin/y2v40routeguard.sh",
        "recovery.img:sbin/y2v40routeguard.sh",
    ]
    manifest["isolation_contract"]["unchanged_from_v14"] = [
        "lk.bin", "logo.bin", "system.img", "Rockbox.apk",
        "native Rockbox core", "sbin/y2v36route.sh", "Stock 3.2.0 filesystem foundation",
    ]
    package_members = V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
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
        raise RuntimeError(f"unexpected V15 payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(
                V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                compress_type=zipfile.ZIP_DEFLATED, compresslevel=9,
            )
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V15 package CRC failed")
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
        "base_package_sha256": V14_PACKAGE_SHA256,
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
