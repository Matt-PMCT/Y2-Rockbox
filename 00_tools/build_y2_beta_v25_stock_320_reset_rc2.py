#!/usr/bin/env python3
"""Build RC2: move hidden-Stock isolation ahead of title reveal."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RC1_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc1.py"
SPEC = importlib.util.spec_from_file_location("reset_rc1_frozen", RC1_PATH)
RC1 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(RC1)

BUILD_ID = "beta-v2.5-stock-3.2.0-reset-rc2"
BASE_PACKAGE = RC1.OUT
BASE_PACKAGE_SHA256 = "580f10547b86aa0baa334c5b6e76a799c75eb41800c2dd4d4d7350f2df1d01e4"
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
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc1"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc2"',
        "RC2 route build identity",
    )
    text = RC1.RC0.replace_once(
        text,
        'TITLE_PROPERTY="y2.bootanim.titlegate"\n',
        'TITLE_PROPERTY="y2.bootanim.titlegate"\n'
        'PHYSICAL_ROUTE_PROPERTY="y2.firmware.route"\n'
        'CLEANUP_REQUEST_PROPERTY="y2.v25.stock_cleanup_request"\n'
        'CLEANUP_ACK_PROPERTY="y2.v25.stock_cleanup_ack"\n',
        "RC2 cleanup handshake properties",
    )
    text = RC1.RC0.replace_once(
        text,
        'setprop "$DISPATCH_PROPERTY" ""\n',
        'setprop "$DISPATCH_PROPERTY" ""\n'
        'setprop "$CLEANUP_REQUEST_PROPERTY" ""\n'
        'setprop "$CLEANUP_ACK_PROPERTY" ""\n',
        "RC2 clear stale cleanup handshake",
    )
    old = r'''# Match the accepted Beta V2 Rockbox-route ownership boundary.  Wait for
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
    new = r'''# Wait in a bounded background worker for the presentation guard's
# current-boot pre-reveal cleanup request.  Every Android command is itself
# bounded, so a wedged Package Manager cannot block the independent 45/75-second
# presentation fail-open.  A current-boot ack is written only after all six
# accepted Beta V2 isolation commands succeed.
pre_reveal_cleanup_worker() {
    CLEANUP_WAIT_TICKS=0
    while [ "$CLEANUP_WAIT_TICKS" -lt 75 ]; do
        if [ "$(getprop "$CLEANUP_REQUEST_PROPERTY" 2>/dev/null)" = "$BOOT_ID" ]; then
            break
        fi
        pause_one_second
        CLEANUP_WAIT_TICKS=$((CLEANUP_WAIT_TICKS + 1))
    done
    if [ "$(getprop "$CLEANUP_REQUEST_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ]; then
        echo "pre_reveal_stock_isolation=result-request-timeout uptime=$(cat /proc/uptime 2>/dev/null)"
        return
    fi
    if [ "$(getprop "$DISPATCH_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ] \
            || [ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" != "$ROUTE" ] \
            || [ "$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)" != "$PHYSICAL_ROUTE" ]; then
        echo "pre_reveal_stock_isolation=result-current-boot-revalidation-failed route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)"
        return
    fi
    if [ "$ROUTE" != "rockbox" ] && [ "$ROUTE" != "settings" ]; then
        echo "pre_reveal_stock_isolation=result-route-refused route=$ROUTE uptime=$(cat /proc/uptime 2>/dev/null)"
        return
    fi
    CLEANUP_OK=1
    CLEANUP_STEP=0
    echo "pre_reveal_stock_isolation=begin route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)"
    for CLEANUP_COMPONENT in "$STOCK_BOOT" "$STOCK_SD" "$STOCK_PLAY" "$STOCK_HOME" "$STOCK_MAIN"; do
        CLEANUP_STEP=$((CLEANUP_STEP + 1))
        CLEANUP_RESULT="$DATA_ROOT/.rc2-cleanup-$BOOT_ID-$CLEANUP_STEP-$$.txt"
        bounded_command "$CLEANUP_RESULT" pm disable "$CLEANUP_COMPONENT"
        CLEANUP_EXIT=$?
        echo "pre_reveal_stock_isolation=disable step=$CLEANUP_STEP component=$CLEANUP_COMPONENT exit=$CLEANUP_EXIT"
        cat "$CLEANUP_RESULT"
        rm -f "$CLEANUP_RESULT"
        [ "$CLEANUP_EXIT" -eq 0 ] || CLEANUP_OK=0
    done
    CLEANUP_RESULT="$DATA_ROOT/.rc2-cleanup-$BOOT_ID-force-stop-$$.txt"
    bounded_command "$CLEANUP_RESULT" am force-stop "$STOCK_PACKAGE"
    CLEANUP_EXIT=$?
    echo "pre_reveal_stock_isolation=force-stop package=$STOCK_PACKAGE exit=$CLEANUP_EXIT"
    cat "$CLEANUP_RESULT"
    rm -f "$CLEANUP_RESULT"
    [ "$CLEANUP_EXIT" -eq 0 ] || CLEANUP_OK=0
    if [ "$CLEANUP_OK" -eq 1 ]; then
        setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"
        echo "pre_reveal_stock_isolation=result-success route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)"
    else
        echo "pre_reveal_stock_isolation=result-failed route=$ROUTE boot_id=$BOOT_ID uptime=$(cat /proc/uptime 2>/dev/null)"
    fi
    chmod 0644 "$LOG"
    export_log
}
pre_reveal_cleanup_worker >> "$LOG" 2>&1 &

exit 0
'''
    text = RC1.RC0.replace_once(text, old, new, "move cleanup out of route")
    forbidden = ("deferred_finish", 'pause_one_second\n    pause_one_second')
    if any(token in text for token in forbidden):
        raise RuntimeError("RC1 post-reveal cleanup ordering survived in RC2 route")
    if (text.count('bounded_command "$CLEANUP_RESULT" pm disable') != 1
            or text.count('bounded_command "$CLEANUP_RESULT" am force-stop') != 1
            or text.count('setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"') != 1):
        raise RuntimeError("RC2 bounded cleanup worker contract is incomplete")
    return text.encode("ascii")


def patch_guard(source: bytes) -> bytes:
    text = source.decode("ascii")
    text = RC1.RC0.replace_once(
        text,
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc1"',
        'BUILD="y2-beta-v2.5-stock-3.2.0-reset-rc2"',
        "RC2 guard build identity",
    )
    rockbox_constants = r'''ROCKBOX_MEDIA_RECEIVER='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'
'''
    isolation_constants = rockbox_constants + r'''CLEANUP_REQUEST_PROPERTY="y2.v25.stock_cleanup_request"
CLEANUP_ACK_PROPERTY="y2.v25.stock_cleanup_ack"
CLEANUP_REQUESTED=0
'''
    text = RC1.RC0.replace_once(
        text, rockbox_constants, isolation_constants,
        "RC2 guard Stock constants",
    )
    release_anchor = r'''    # Presentation may never strand a functional player. Use actual elapsed
'''
    handshake = r'''    # For Rockbox-owned screens, request the exact RC1 isolation sequence and
    # wait for a current-boot success ack while bootanimation still covers the
    # display.  This loop remains nonblocking: the route worker bounds every
    # Android command and the normal elapsed-time fail-open continues below.
    if [ -n "$RELEASE" ] \
            && { [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; }; then
        if [ "$CLEANUP_REQUESTED" -eq 0 ]; then
            setprop "$CLEANUP_REQUEST_PROPERTY" "$BOOT_ID"
            CLEANUP_REQUESTED=1
            log_event "event=pre-reveal-stock-isolation-request route=$ROUTE reason=$RELEASE boot_id=$BOOT_ID"
        fi
        if [ "$(getprop "$CLEANUP_ACK_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ]; then
            RELEASE=""
        else
            log_event "event=pre-reveal-stock-isolation-ack route=$ROUTE boot_id=$BOOT_ID"
            pause_one_second
            if [ "$ROUTE" = "rockbox" ] && ! read_title_ready; then
                RELEASE=""
            fi
        fi
    fi

    # Presentation may never strand a functional player. Use actual elapsed
'''
    text = RC1.RC0.replace_once(
        text, release_anchor, handshake,
        "RC2 request/ack before fail-open evaluation",
    )
    release_anchor = r'''    if [ -n "$RELEASE" ]; then
        setprop "$TITLE_PROPERTY" 1
'''
    release_replacement = r'''    if [ -n "$RELEASE" ]; then
        if [ "$ROUTE" = "rockbox" ] || [ "$ROUTE" = "settings" ]; then
            case "$RELEASE" in
                rockbox-complete-final-title-direct-record|settings-foreground)
                    if [ "$(getprop "$CLEANUP_ACK_PROPERTY" 2>/dev/null)" != "$BOOT_ID" ]; then
                        log_event "event=pre-reveal-stock-isolation-refused-no-ack route=$ROUTE reason=$RELEASE"
                        RELEASE=""
                        continue
                    fi
                    ;;
            esac
        fi
        if [ -n "$RELEASE" ]; then
            setprop "$TITLE_PROPERTY" 1
        else
            continue
        fi
'''
    text = RC1.RC0.replace_once(
        text, release_anchor, release_replacement,
        "RC2 cleanup-before-titlegate ordering",
    )
    begin = text.index('if [ -n "$RELEASE" ]; then')
    gate = text.index('setprop "$TITLE_PROPERTY" 1', begin)
    request = text.index('setprop "$CLEANUP_REQUEST_PROPERTY" "$BOOT_ID"')
    ack = text.index('event=pre-reveal-stock-isolation-ack')
    if not request < ack < begin < gate:
        raise RuntimeError("RC2 request/ack does not precede title gate")
    if ('am force-stop "$STOCK_PACKAGE"' in text
            or 'pm disable "$STOCK_' in text):
        raise RuntimeError("blocking Stock cleanup leaked into presentation guard")
    if any(token in text for token in ("kill -9", "StateBarService", "mCurrentFocus")):
        raise RuntimeError("unbounded/later-generation suppression leaked into RC2")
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
        raise RuntimeError("frozen, fully read-back RC1 package is missing or drifted")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BASE_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("RC1 ZIP CRC failed")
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
    manifest["physical_status"] = "RC1 boot/root timing passed; title artifact failed; RC2 not tested"
    manifest["publication_authorized"] = False
    manifest.pop("reset_rc1", None)
    manifest["reset_rc2"] = {
        "scope": "RC1 with one-shot hidden-Stock isolation moved before title reveal",
        "changed_from_fully_readback_rc1": image_reports,
        "real_boot_completion_before_dispatch": True,
        "rockbox_package_mutation_during_startup": False,
        "hidden_stock_cleanup_before_titlegate": True,
        "compositor_settle_seconds_before_titlegate": 1,
        "stock_route_reenables_components_before_launch": True,
        "continuous_process_kill_loop": False,
        "global_presentation_fail_open_seconds": 75,
        "excluded_lineage": "V9 through V21",
    }
    manifest["isolation_contract"]["changed_from_reset_rc1"] = [
        "boot.img:sbin/y2v36route.sh:remove post-reveal cleanup",
        "boot.img:sbin/y2v40routeguard.sh:add one-shot pre-reveal cleanup",
        "recovery.img:sbin/y2v36route.sh:remove post-reveal cleanup",
        "recovery.img:sbin/y2v40routeguard.sh:add one-shot pre-reveal cleanup",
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
        raise RuntimeError(f"unexpected RC2 payload delta: {changed}")
    ordered = RC1.RC0.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(RC1.RC0.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("RC2 ZIP CRC failed")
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
