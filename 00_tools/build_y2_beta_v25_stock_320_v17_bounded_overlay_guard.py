#!/usr/bin/env python3
"""Build V17 from frozen V15 with bounded title, USB, and broker guards."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V16_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_v16_usb_overlay_guard.py"
SPEC = importlib.util.spec_from_file_location("v16_blocked", V16_PATH)
V16 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V16)
V15 = V16.V15

BUILD_ID = "beta-v2.5-stock-3.2.0-v17-bounded-overlay-guard"
V15_PACKAGE = V15.OUT
V15_PACKAGE_SHA256 = "80c72963892a4cb747b648554ccd3cd4fc3bc7ff93bae7cb32a6b554c605cdfc"
BROKER_PREIMAGE_SHA256 = "ae81c389b30d3461d21301e37432daca2c048f48411bf9be684580f2b04c4b56"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
REPORT = WORK / "build-report.json"
ROUTE_GUARD_AUDIT = WORK / "y2v40routeguard.v17.sh"
USB_GUARD_AUDIT = WORK / "y2v39usbguard.v17.sh"
BROKER_AUDIT = WORK / "y2_boot_route_broker.v17.sh"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
FS_TIMESTAMP = V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE.FS_TIMESTAMP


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


def v17_route_guard() -> bytes:
    text = V16.v16_route_guard().decode("ascii")
    text = replace_once(
        text,
        "# Beta V2.5 V16: retain two pre-reveal absence checks at 500 ms intervals,\n"
        "# leaving part of Rockbox's authenticated 2.5-second title dwell visible.\n"
        "# Never disable components and never touch the Stock or Settings routes.\n"
        'BUILD="y2-beta-v2.5-v16-title-visible-usb-overlay-guard"',
        "# Beta V2.5 V17: retain two proven 500 ms pre-reveal absence checks and\n"
        "# bind later USB cleanup to exact current-boot process identity only.\n"
        "# Never disable components and never touch the Stock or Settings routes.\n"
        'BUILD="y2-beta-v2.5-v17-bounded-overlay-guard"',
        "route guard identity",
    )
    return text.encode("ascii")


def v17_usb_guard() -> bytes:
    text = V16.v16_usb_guard().decode("ascii")
    text = replace_once(
        text,
        'BUILD="y2-beta-v2.5-v16-fast-exact-pid-usb-overlay-guard"',
        'BUILD="y2-beta-v2.5-v17-bounded-exact-pid-usb-overlay-guard"',
        "USB guard identity",
    )
    text = replace_once(
        text,
        'ROUTE_PROPERTY="y2.firmware.effective_route"\n',
        'PHYSICAL_ROUTE_PROPERTY="y2.firmware.route"\n'
        'ROUTE_PROPERTY="y2.firmware.effective_route"\n',
        "physical route property",
    )
    text = replace_once(text, "DISCONNECT_REARM_POLLS=10", "DISCONNECT_REARM_POLLS=50", "five-second disconnect")
    text = replace_once(
        text,
        '[ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ] &&\n'
        '        [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "rockbox" ] &&',
        '[ "$(getprop sys.boot_completed 2>/dev/null)" = "1" ] &&\n'
        '        [ "$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)" = "$PHYSICAL_ROUTE" ] &&\n'
        '        [ "$(getprop "$ROUTE_PROPERTY" 2>/dev/null)" = "rockbox" ] &&',
        "physical route authority",
    )
    text = replace_once(
        text,
        'LOG="$DATA_ROOT/usb-root-broker-$BOOT_ID.txt"\n',
        'LOG="$DATA_ROOT/usb-root-broker-$BOOT_ID.txt"\n'
        'PHYSICAL_ROUTE=$(getprop "$PHYSICAL_ROUTE_PROPERTY" 2>/dev/null)\n',
        "physical route snapshot",
    )
    stock_probe = r'''
stock_process_running() {
    PROBE_FILE="$DATA_ROOT/.v17-usb-probe-$BOOT_ID-$$"
    ps > "$PROBE_FILE" 2>/dev/null || return 1
    while read USER PID PPID VSIZE RSS WCHAN PC PROC_STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                rm -f "$PROBE_FILE"
                return 0
                ;;
        esac
    done < "$PROBE_FILE"
    rm -f "$PROBE_FILE"
    return 1
}

'''
    text = replace_once(text, "kill_exact_stock_processes() {\n", stock_probe + "kill_exact_stock_processes() {\n", "Stock probe")
    stale_check = r'''        PROC_CMDLINE=$(cat "/proc/$PID/cmdline" 2>/dev/null)
        case "$PROC_CMDLINE" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*) ;;
            *)
                log_event "usb=$STATE event=exact-pid-kill-refused process=$NAME pid=$PID reason=proc-identity-changed"
                continue
                ;;
        esac
'''
    text = replace_once(
        text,
        '        if ! authority_valid; then\n',
        stale_check + '        if ! authority_valid; then\n',
        "immediate proc identity check",
    )
    absent_gate = r'''            # Confirm two real 100 ms process-absence observations before
            # exposing SystemUI; continue the same fast monitor afterwards.
            ABSENT_STABLE=0
            ABSENT_ATTEMPTS=0
            while [ "$ABSENT_ATTEMPTS" -lt 12 ] && [ "$ABSENT_STABLE" -lt 2 ]; do
                authority_valid || break
                if stock_process_running; then
                    kill_exact_stock_processes "pre-activity-quiesce" || break
                    ABSENT_STABLE=0
                else
                    ABSENT_STABLE=$((ABSENT_STABLE + 1))
                fi
                ABSENT_ATTEMPTS=$((ABSENT_ATTEMPTS + 1))
                [ "$ABSENT_STABLE" -lt 2 ] && sleep 0.1
            done
            if [ "$ABSENT_STABLE" -lt 2 ]; then
                log_event "usb=$STATE action=root-start-refused reason=stock-not-quiescent stable=$ABSENT_STABLE attempts=$ABSENT_ATTEMPTS"
                sleep "$POLL_SECONDS"
                continue
            fi
'''
    text = replace_once(
        text,
        '        if [ "$PROMPTED" -eq 0 ]; then\n            RESULT_FILE=',
        '        if [ "$PROMPTED" -eq 0 ]; then\n' + absent_gate + '            RESULT_FILE=',
        "pre-activity absence gate",
    )
    text = replace_once(
        text,
        '    elif [ "$SESSION_LATCHED" -eq 1 ]; then\n'
        '        kill_exact_stock_processes "disconnect-tail" || break\n'
        '        DISCONNECT_POLLS=$((DISCONNECT_POLLS + 1))',
        '    elif [ "$SESSION_LATCHED" -eq 1 ]; then\n'
        '        kill_exact_stock_processes "disconnect-tail" || break\n'
        '        if [ "$STATE" = "DISCONNECTED" ]; then\n'
        '            DISCONNECT_POLLS=$((DISCONNECT_POLLS + 1))\n'
        '        else\n'
        '            DISCONNECT_POLLS=0\n'
        '        fi',
        "stable physical disconnect only",
    )
    return text.encode("ascii")


def v17_broker(preimage: bytes) -> bytes:
    if digest(preimage) != BROKER_PREIMAGE_SHA256:
        raise RuntimeError("system broker preimage drifted")
    text = preimage.decode("ascii")
    before = '''    log_event "usb_cleanup_broker=received request_id=$USB_REQUEST_ID action=stop-hidden-stock"
    CLEANUP_OUTPUT=$(am force-stop com.innioasis.y2 2>&1)
    CLEANUP_EXIT=$?
    if [ "$CLEANUP_EXIT" -eq 0 ] && write_response \\
            "$USB_CLEANUP_RESPONSE_URI" "$USB_REQUEST_ID" ok; then
        log_event "usb_cleanup_broker=acknowledged request_id=$USB_REQUEST_ID output=$CLEANUP_OUTPUT"
        return 0
    fi
    write_response "$USB_CLEANUP_RESPONSE_URI" \\
        "$USB_REQUEST_ID" error-force-stop-failed
    log_event "usb_cleanup_broker=failed request_id=$USB_REQUEST_ID exit=$CLEANUP_EXIT output=$CLEANUP_OUTPUT"
    return 1
'''
    after = r'''    log_event "usb_cleanup_broker=received request_id=$USB_REQUEST_ID action=exact-pid-cleanup"
    CLEANUP_EXIT=0
    CLEANUP_COUNT=0
    CLEANUP_PS="/data/local/tmp/Y2_V81_DEBUG/.v17-broker-ps-$EXPECTED_BOOT_ID-$$"
    ps > "$CLEANUP_PS" 2>/dev/null || CLEANUP_EXIT=1
    while read USER PID PPID VSIZE RSS WCHAN PC PROC_STATE NAME REST; do
        case "$NAME" in
            com.innioasis.y2|com.innioasis.y2:*) ;;
            *) continue ;;
        esac
        case "$PID" in ''|*[!0-9]*) continue ;; esac
        [ "$PID" -gt 1 ] 2>/dev/null || continue
        PROC_CMDLINE=$(cat "/proc/$PID/cmdline" 2>/dev/null)
        case "$PROC_CMDLINE" in
            com.innioasis.y2|com.innioasis.y2:*) ;;
            *) continue ;;
        esac
        CURRENT_BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)
        if [ "$CURRENT_BOOT_ID" != "$EXPECTED_BOOT_ID" ] ||
           [ "$ROUTE" != "rockbox" ] ||
           [ "$(getprop y2.firmware.effective_route 2>/dev/null)" != "rockbox" ] ||
           [ "$(getprop y2.p14.route_dispatched 2>/dev/null)" != "$EXPECTED_BOOT_ID" ] ||
           [ "$(getprop y2.v25.stock_suppressed 2>/dev/null)" != "$EXPECTED_BOOT_ID" ]; then
            CLEANUP_EXIT=1
            log_event "usb_cleanup_broker=kill-refused request_id=$USB_REQUEST_ID pid=$PID reason=authority-changed"
            break
        fi
        kill -9 "$PID" >> "$LOG" 2>&1 || CLEANUP_EXIT=1
        CLEANUP_COUNT=$((CLEANUP_COUNT + 1))
    done < "$CLEANUP_PS"
    rm -f "$CLEANUP_PS"
    if [ "$CLEANUP_EXIT" -eq 0 ] && write_response \
            "$USB_CLEANUP_RESPONSE_URI" "$USB_REQUEST_ID" ok; then
        log_event "usb_cleanup_broker=acknowledged request_id=$USB_REQUEST_ID exact_pid_kills=$CLEANUP_COUNT"
        return 0
    fi
    write_response "$USB_CLEANUP_RESPONSE_URI" \
        "$USB_REQUEST_ID" error-exact-pid-cleanup-failed
    log_event "usb_cleanup_broker=failed request_id=$USB_REQUEST_ID exact_pid_kills=$CLEANUP_COUNT"
    return 1
'''
    text = replace_once(text, before, after, "system broker USB cleanup")
    text = replace_once(text, 'BUILD="y2-beta2-p12-volume-hold-v3-broker"',
                        'BUILD="y2-beta-v2.5-v17-exact-pid-system-broker"', "broker identity")
    if "am force-stop com.innioasis.y2" in text:
        raise RuntimeError("package force-stop remained in V17 broker")
    return text.encode("ascii")


def patch_boot_image(name: str, image: bytes, route_guard: bytes, usb_guard: bytes):
    return V16.patch_image(name, image, route_guard, usb_guard)


def patch_system_image(sparse_data: bytes, broker: bytes):
    base_tools = V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE
    system_dir = WORK / "system"
    payload_dir = system_dir / "payloads"
    system_dir.mkdir(parents=True)
    payload_dir.mkdir()
    sparse_source = system_dir / "system.v15.img"
    raw = system_dir / "system.v17.raw.img"
    sparse_fill = system_dir / "system.v17.fill.img"
    sparse = system_dir / "system.img"
    sparse_source.write_bytes(sparse_data)
    simg2img = base_tools.command("simg2img", "/opt/homebrew/bin/simg2img")
    img2simg = base_tools.command("img2simg", "/opt/homebrew/bin/img2simg")
    debugfs = base_tools.command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = base_tools.command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    subprocess.run([simg2img, str(sparse_source), str(raw)], check=True)
    before = payload_dir / "broker.before.sh"
    base_tools.run_debugfs(debugfs, raw, "dump /etc/y2_boot_route_broker.sh payloads/broker.before.sh", system_dir)
    if digest(before.read_bytes()) != BROKER_PREIMAGE_SHA256:
        raise RuntimeError("decoded V15 broker mismatch")
    payload = payload_dir / "broker.v17.sh"
    payload.write_bytes(broker)
    context = payload_dir / "system-file.selinux"
    context.write_bytes(b"u:object_r:system_file:s0\0")
    base_tools.run_debugfs(debugfs, raw, "rm /etc/y2_boot_route_broker.sh", system_dir, True)
    base_tools.run_debugfs(debugfs, raw, "write payloads/broker.v17.sh /etc/y2_boot_route_broker.sh", system_dir, True)
    base_tools.run_debugfs(debugfs, raw, "sif /etc/y2_boot_route_broker.sh mode 0100644", system_dir, True)
    base_tools.run_debugfs(debugfs, raw,
                           "ea_set -f payloads/system-file.selinux /etc/y2_boot_route_broker.sh security.selinux",
                           system_dir, True)
    readback = payload_dir / "broker.readback.sh"
    base_tools.run_debugfs(debugfs, raw, "dump /etc/y2_boot_route_broker.sh payloads/broker.readback.sh", system_dir)
    if readback.read_bytes() != broker:
        raise RuntimeError("V17 broker readback mismatch")
    fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True, capture_output=True,
                          env=dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP))
    fsck_text = fsck.stdout + fsck.stderr
    (system_dir / "e2fsck.txt").write_text(fsck_text)
    if fsck.returncode not in (0, 1) or "Pass 5" not in fsck_text:
        raise RuntimeError("V17 system filesystem validation failed")
    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True)
    subprocess.run(["python3", str(ROOT / "00_tools/y2_sparse_compat.py"), str(sparse_fill),
                    "--rewrite-no-fill", str(sparse)], check=True, capture_output=True, text=True)
    return sparse.read_bytes(), {"before_sparse_sha256": digest(sparse_data), "after_sparse_sha256": file_hash(sparse),
                                 "raw_sha256": file_hash(raw), "raw_bytes": raw.stat().st_size,
                                 "broker_before_sha256": BROKER_PREIMAGE_SHA256,
                                 "broker_after_sha256": digest(broker), "fsck": "all five phases passed read-only"}


def main() -> None:
    if file_hash(V15_PACKAGE) != V15_PACKAGE_SHA256:
        raise RuntimeError("frozen, physically tested V15 package drifted")
    route_guard, usb_guard = v17_route_guard(), v17_usb_guard()
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    ROUTE_GUARD_AUDIT.write_bytes(route_guard)
    USB_GUARD_AUDIT.write_bytes(usb_guard)
    with zipfile.ZipFile(V15_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V15 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], reports[name] = patch_boot_image(name, members[name], route_guard, usb_guard)

    # Extract and patch only the inherited USB cleanup helper in Stock 3.2 system.
    base_tools = V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE
    probe_dir = WORK / "broker-probe"
    probe_dir.mkdir()
    source_sparse = probe_dir / "system.img"
    source_raw = probe_dir / "system.raw.img"
    source_sparse.write_bytes(original["system.img"])
    subprocess.run([base_tools.command("simg2img", "/opt/homebrew/bin/simg2img"), str(source_sparse), str(source_raw)], check=True)
    source_broker = probe_dir / "broker.sh"
    base_tools.run_debugfs(base_tools.command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs"), source_raw,
                           "dump /etc/y2_boot_route_broker.sh broker.sh", probe_dir)
    broker = v17_broker(source_broker.read_bytes())
    BROKER_AUDIT.write_bytes(broker)
    members["system.img"], reports["system.img"] = patch_system_image(original["system.img"], broker)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["physical_status"] = "V16 blocked offline by inherited package force-stop; V17 not tested"
    manifest["build_identity"].update({"build_id": BUILD_ID, "frozen_runtime_base_sha256": V15_PACKAGE_SHA256,
                                         "stage": "bounded-title-usb-and-system-broker-overlay-guard"})
    manifest["v17_bounded_overlay_correction"] = {
        "v15_boot_id": "f04f2092-c2d7-4b72-bc97-db9e473dd580",
        "live_fractional_sleep_proof_seconds": [0.1, 0.5],
        "title": "two 500 ms absence checks",
        "usb": "100 ms exact-PID monitor; two absent checks before activity; five-second physical disconnect rearm",
        "system_broker": "package force-stop replaced by current-boot exact-PID cleanup",
        "component_state_mutation": False, "userdata_or_media_mutation": False,
        "changed_entries": reports,
    }
    manifest["isolation_contract"]["changed_from_v15"] = [
        "boot.img:sbin/y2v40routeguard.sh", "boot.img:sbin/y2v39usbguard.sh",
        "recovery.img:sbin/y2v40routeguard.sh", "recovery.img:sbin/y2v39usbguard.sh",
        "system.img:/system/etc/y2_boot_route_broker.sh",
    ]
    package_members = V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.PACKAGE_MEMBERS
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": digest(data)}
    if "system" in manifest:
        manifest["system"]["sparse_sha256"] = digest(members["system.img"])
        manifest["system"]["raw_sha256"] = reports["system.img"]["raw_sha256"]
    members["UPDATE-MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(f"{digest(members[n])}  {n}\n" for n in sorted(package_members)).encode("ascii")
    changed = sorted(name for name in package_members if members[name] != original[name])
    if changed != ["boot.img", "recovery.img", "system.img"]:
        raise RuntimeError(f"unexpected V17 payload delta: {changed}")
    ordered = package_members + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V15.V14.V13.V12.V7.V6.V5.V4.V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    with zipfile.ZipFile(OUT) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V17 package CRC failed")
        inventory = [{"name": i.filename, "size": i.file_size, "sha256": digest(archive.read(i))}
                     for i in archive.infolist()]
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    WRITER_MANIFEST.write_text(json.dumps({"output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
                                           "members": inventory}, indent=2, sort_keys=True) + "\n")
    report = {"status": "TEST_ONLY_NOT_FOR_PUBLICATION", "package": str(OUT), "bytes": OUT.stat().st_size,
              "sha256": file_hash(OUT), "base_package_sha256": V15_PACKAGE_SHA256,
              "writer_manifest": str(WRITER_MANIFEST), "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
              "changed_payloads": changed, "route_guard_sha256": digest(route_guard),
              "usb_guard_sha256": digest(usb_guard), "broker_sha256": digest(broker),
              "android_raw_sha256": reports["system.img"]["raw_sha256"], "image_reports": reports,
              "device_accessed": False, "physical_tested": False, "publication_authorized": False}
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
