#!/usr/bin/env python3
"""Fail-closed offline validation for reset RC5."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import signal
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc5.py"
SPEC = importlib.util.spec_from_file_location("reset_rc5_builder", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)

PACKAGE = BUILDER.OUT
EXPECTED_PACKAGE_SHA256 = "eaaddacc76e8a07bddbbbc8f87867c28eabbc10b5487dfbead9cb89e77ad8bb9"
EXPECTED_SYSTEM_SPARSE_SHA256 = "6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098"
EXPECTED_SYSTEM_RAW_SHA256 = "bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
EXPECTED_SCATTER_SHA256 = "dc2f0769ed4697fe16846fab092a2d7fd91f6ea117957c9ec4b8ef5eca83e658"
REPORT = BUILDER.WORK / "offline-validation.json"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def entry_contract(entry: dict) -> tuple:
    return tuple(entry.get(key) for key in (
        "mode", "uid", "gid", "nlink", "mtime", "data", "devmajor",
        "devminor", "rdevmajor", "rdevminor",
    ))


def image_entries(image: bytes) -> tuple[dict, bytes, dict[str, dict]]:
    parts, mtk, entries = BUILDER.RC1.RC0.V2.BASE.parse_ramdisk(image)
    return parts, mtk, {entry["name"]: entry for entry in entries}


def main() -> None:
    checks: list[str] = []
    if file_hash(PACKAGE) != EXPECTED_PACKAGE_SHA256:
        raise RuntimeError("reset RC5 package identity drifted")
    if file_hash(BUILDER.BASE_PACKAGE) != BUILDER.BASE_PACKAGE_SHA256:
        raise RuntimeError("fully read-back RC4 base drifted")
    expected_order = [
        *BUILDER.RC1.RC0.V2.PACKAGE_MEMBERS,
        "UPDATE-MANIFEST.json", "SHA256SUMS.txt",
    ]
    with zipfile.ZipFile(PACKAGE) as candidate_archive, \
            zipfile.ZipFile(BUILDER.BASE_PACKAGE) as base_archive:
        if candidate_archive.testzip() is not None:
            raise RuntimeError("candidate ZIP CRC failed")
        if candidate_archive.namelist() != expected_order:
            raise RuntimeError("candidate member inventory/order drifted")
        candidate = {name: candidate_archive.read(name)
                     for name in candidate_archive.namelist()}
        base = {name: base_archive.read(name) for name in base_archive.namelist()}
    checks.append("pinned readback RC4 base; ZIP CRC and deterministic inventory")

    sums = dict(line.split("  ", 1) for line in
                candidate["SHA256SUMS.txt"].decode("ascii").splitlines())
    if set(sums.values()) != set(BUILDER.RC1.RC0.V2.PACKAGE_MEMBERS):
        raise RuntimeError("internal checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    checks.append("internal SHA-256 manifest")

    payload_delta = sorted(name for name in BUILDER.RC1.RC0.V2.PACKAGE_MEMBERS
                           if candidate[name] != base[name])
    if payload_delta != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected RC4 delta: {payload_delta}")
    for name in ("MT6582_Android_scatter.txt", "lk.bin", "logo.bin", "system.img"):
        if candidate[name] != base[name]:
            raise RuntimeError(f"preserved payload drifted: {name}")
    if digest(candidate["system.img"]) != EXPECTED_SYSTEM_SPARSE_SHA256:
        raise RuntimeError("Stock 3.2 sparse system drifted")
    if digest(candidate["MT6582_Android_scatter.txt"]) != EXPECTED_SCATTER_SHA256:
        raise RuntimeError("scatter identity drifted")
    checks.append("RC4 LK/logo/Stock 3.2 system/scatter preserved exactly")

    scatter = candidate["MT6582_Android_scatter.txt"].decode("utf-8")
    enabled = []
    for block in re.split(r"(?m)^- partition_index:", scatter)[1:]:
        name = re.search(r"(?m)^\s*partition_name:\s*(\S+)\s*$", block)
        active = re.search(r"(?m)^\s*is_download:\s*(true|false)\s*$", block)
        if name and active and active.group(1) == "true":
            enabled.append(name.group(1).upper())
    if enabled != list(BUILDER.RC1.RC0.V2.WRITE_TARGETS):
        raise RuntimeError(f"write scope drifted: {enabled}")
    forbidden = {"MBR", "EBR1", "EBR2", "cache.img", "userdata.img",
                 "preloader_eastaeon82_wet_kk.bin", "secro.img"}
    if forbidden.intersection(candidate):
        raise RuntimeError("stateful/protected image entered candidate")
    checks.append("exact five-target state-preserving update scope")

    _, _, boot_map = image_entries(candidate["boot.img"])
    route = boot_map[BUILDER.ROUTE_SCRIPT]["data"]
    guard = boot_map[BUILDER.GUARD_SCRIPT]["data"]
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc5-syntax-") as temp_name:
        temp = Path(temp_name)
        for name, data in (("route.sh", route), ("guard.sh", guard)):
            path = temp / name
            path.write_bytes(data)
            subprocess.run(["/bin/sh", "-n", str(path)], check=True)

    route_required = (
        b"sys.boot_completed", b"pre_dispatch_rockbox_policy=unchanged",
        b"resolve_current_route()", b'FILE_PHYSICAL=$(read_kv "$ROUTE_FILE" physical_route)',
        b'FILE_ROUTE=$(read_kv "$ROUTE_FILE" route)',
        b'FILE_BOOT_ID=$(read_kv "$ROUTE_FILE" boot_id)',
        b'[ "$FILE_PHYSICAL" != "$PHYSICAL_ROUTE" ]',
        b'[ "$FILE_ROUTE" != "$ROUTE" ]',
        b'[ "$FILE_BOOT_ID" != "$BOOT_ID" ]',
        b'setprop "$EFFECTIVE_ROUTE_PROPERTY" "$FILE_ROUTE"',
        b'[ "$(getprop "$EFFECTIVE_ROUTE_PROPERTY" 2>/dev/null)" = "$FILE_ROUTE" ]',
        b"result=effective-route-record-or-publication-failed",
        b'CLEANUP_REQUEST_PROPERTY="y2.v25.stock_cleanup_request"',
        b'CLEANUP_ACK_PROPERTY="y2.v25.stock_cleanup_ack"',
        b'pre_reveal_cleanup_worker >> "$LOG" 2>&1 &',
        b'bounded_cleanup_command "$CLEANUP_RESULT" pm disable "$CLEANUP_COMPONENT"',
        b'bounded_cleanup_command "$CLEANUP_RESULT" am force-stop "$STOCK_PACKAGE"',
        b'setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"',
        b"result-current-boot-revalidation-failed",
        b"CLEANUP_TIMEOUT_MARKER", b"CLEANUP_COMPLETE_MARKER",
        b"return 124", b"request-armed-after-dispatch",
    )
    if any(token not in route for token in route_required):
        raise RuntimeError("bounded route-worker cleanup contract incomplete")
    if (b"deferred_finish" in route or b"kill -9" in route
            or route.count(b'bounded_cleanup_command "$CLEANUP_RESULT" am force-stop') != 1
            or route.count(b'setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"') != 1):
        raise RuntimeError("route cleanup is not bounded and one-shot")
    if b'for CLEANUP_COMPONENT in "$STOCK_BOOT"' in route:
        raise RuntimeError("sequential component-disable loop survived into RC5")
    launches = [
        route.index(f'disable_cleanup_component {step} "$STOCK_{name}" & CLEANUP_PID_{step}=$!'.encode())
        for step, name in enumerate(("BOOT", "SD", "PLAY", "HOME", "MAIN"), 1)
    ]
    waits = [route.index(f'wait "$CLEANUP_PID_{step}"'.encode()) for step in range(1, 6)]
    result_loop = route.index(b'for CLEANUP_STEP in 1 2 3 4 5; do')
    force_stop = route.index(b'bounded_cleanup_command "$CLEANUP_RESULT" am force-stop')
    ack_write = route.index(b'setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"')
    if not max(launches) < min(waits) <= max(waits) < result_loop < force_stop < ack_write:
        raise RuntimeError("cleanup order is not parallel-disables/wait/results/force-stop/ack")
    if any(token not in route for token in (
            b'"$STOCK_BOOT"', b'"$STOCK_SD"', b'"$STOCK_PLAY"',
            b'"$STOCK_HOME"', b'"$STOCK_MAIN"')):
        raise RuntimeError("cleanup component inventory drifted")
    dispatch = route.index(b'setprop "$DISPATCH_PROPERTY" "$BOOT_ID"')
    initial_resolve = route.index(b"if ! resolve_current_route; then")
    armed = route.index(b'setprop "$CLEANUP_REQUEST_PROPERTY" "$BOOT_ID"', dispatch)
    worker_launch = route.index(b'pre_reveal_cleanup_worker >> "$LOG" 2>&1 &')
    if not initial_resolve < dispatch < armed < worker_launch:
        raise RuntimeError("cleanup request is not armed after current-boot dispatch")
    cleanup_start = route.index(b"pre_reveal_cleanup_worker() {")
    cleanup_end = route.index(b'\n}\ncase "$ROUTE" in', cleanup_start)
    cleanup = route[cleanup_start:cleanup_end]
    if (b"|| ! resolve_current_route" not in cleanup
            or b'getprop "$EFFECTIVE_ROUTE_PROPERTY"' in cleanup):
        raise RuntimeError("cleanup still trusts the volatile effective-route property")
    wrapper_start = route.index(b"bounded_cleanup_command() {")
    wrapper_end = route.index(b"\n\n# Wait in a bounded background worker", wrapper_start)
    wrapper = route[wrapper_start:wrapper_end].decode("ascii")
    if wrapper.count("pause_one_second") != 3:
        raise RuntimeError("cleanup watchdog is not exactly three seconds")
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc5-watchdog-") as temp_name:
        temp = Path(temp_name)
        shell = temp / "watchdog.sh"
        shell.write_text(
            "pause_one_second() { sleep 1; }\n" + wrapper +
            '\nSTART_MODE="$1"\nshift\n'
            'bounded_cleanup_command "' + str(temp / "command.out") + '" "$@"\n'
            'printf "%s\\n" "$?"\n', encoding="ascii")
        def probe(command: str) -> tuple[str, float]:
            started = time.monotonic()
            process = subprocess.Popen(
                ["/bin/sh", str(shell), "probe", "/bin/sh", "-c", command],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                start_new_session=True)
            assert process.stdout is not None
            line = process.stdout.readline().strip()
            elapsed = time.monotonic() - started
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except (PermissionError, ProcessLookupError):
                    process.terminate()
            return line, elapsed

        fast_rc, fast_elapsed = probe("exit 0")
        slow_rc, slow_elapsed = probe("sleep 8")
        if fast_rc != "0" or fast_elapsed >= 1.0:
            raise RuntimeError(f"fast cleanup retained polling latency: {fast_elapsed:.3f}s")
        if slow_rc != "124" or not 2.5 <= slow_elapsed <= 4.5:
            raise RuntimeError(f"cleanup watchdog bound failed: rc={slow_rc!r} elapsed={slow_elapsed:.3f}s")
    checks.append("five disables launch concurrently, join and validate before force-stop/ack")
    checks.append("post-dispatch direct-wait cleanup has zero fast-path delay and a three-second watchdog")
    checks.append("current-boot durable route record is authoritative and heals the volatile route property")

    guard_required = (
        b"protocol_version", b"title_ready", b'<string name="boot_id">', b"$BOOT_ID",
        b'ROUTE_FILE="$DATA_ROOT/effective-route-$BOOT_ID.txt"',
        b"resolve_effective_route()",
        b'FILE_PHYSICAL=$(read_kv "$ROUTE_FILE" physical_route)',
        b'FILE_ROUTE=$(read_kv "$ROUTE_FILE" route)',
        b'FILE_BOOT_ID=$(read_kv "$ROUTE_FILE" boot_id)',
        b'[ "$FILE_PHYSICAL" != "$PHYSICAL_ROUTE" ]',
        b'[ "$FILE_BOOT_ID" != "$BOOT_ID" ]',
        b'setprop "$EFFECTIVE_ROUTE_PROPERTY" "$RESOLVED_ROUTE"',
        b'RESOLVED_ROUTE="$FILE_ROUTE"',
        b'route">rockbox', b'setprop "$CLEANUP_REQUEST_PROPERTY" "$BOOT_ID"',
        b'getprop "$CLEANUP_ACK_PROPERTY"', b"pre-reveal-stock-isolation-ack",
        b"rockbox-current-boot-dispatch-hard-bound", b"global-monotonic-hard-bound",
    )
    if any(token not in guard for token in guard_required):
        raise RuntimeError("guard authentication/request/ack/fail-open contract drifted")
    if any(token in guard for token in (
            b'am force-stop "$STOCK_PACKAGE"', b'pm disable "$STOCK_',
            b"kill -9", b"StateBarService", b"mCurrentFocus")):
        raise RuntimeError("blocking or later-generation Stock suppression leaked into guard")
    resolution = (
        b'    ROUTE=""\n'
        b'    CANDIDATE=""\n'
        b'    if resolve_effective_route; then CANDIDATE="$RESOLVED_ROUTE"; fi\n'
        b'    case "$CANDIDATE" in rockbox|stock|settings) ROUTE="$CANDIDATE" ;; esac\n'
    )
    if resolution not in guard:
        raise RuntimeError("guard route is sticky or does not resolve from the durable record each loop")
    ack_line = b'log_event "event=pre-reveal-stock-isolation-ack route=$ROUTE boot_id=$BOOT_ID"'
    ack_pos = guard.index(ack_line)
    title_recheck = guard.index(b'if [ "$ROUTE" = "rockbox" ] && ! read_title_ready', ack_pos)
    if b"pause_one_second" in guard[ack_pos:title_recheck]:
        raise RuntimeError("post-ack compositor settle still consumes title dwell")
    request = guard.index(b'setprop "$CLEANUP_REQUEST_PROPERTY" "$BOOT_ID"')
    ack = guard.index(b"event=pre-reveal-stock-isolation-ack")
    hard_bound = guard.index(b"rockbox-current-boot-dispatch-hard-bound")
    normal_release = guard.index(b'    if [ -n "$RELEASE" ]; then', hard_bound)
    gate = guard.index(b'setprop "$TITLE_PROPERTY" 1', normal_release)
    if not request < ack < hard_bound < normal_release < gate:
        raise RuntimeError("request/ack/authenticated reveal ordering drifted")
    if (guard.index(b"global-monotonic-hard-bound") > normal_release
            or b'case "$RELEASE" in\n                rockbox-complete-final-title-direct-record|settings-foreground)' not in guard):
        raise RuntimeError("hard-bound independence or ack-required release cases drifted")
    checks.append("nonblocking request/ack precedes authenticated title reveal; hard bounds independent")

    image_details = {}
    for name in ("boot.img", "recovery.img"):
        base_parts, base_mtk, base_map = image_entries(base[name])
        new_parts, new_mtk, new_map = image_entries(candidate[name])
        entry_delta = sorted(path for path in set(base_map) | set(new_map)
                             if path not in base_map or path not in new_map
                             or entry_contract(base_map[path]) != entry_contract(new_map[path]))
        if entry_delta != [BUILDER.ROUTE_SCRIPT, BUILDER.GUARD_SCRIPT]:
            raise RuntimeError(f"{name} ramdisk scope drifted: {entry_delta}")
        if (new_map[BUILDER.ROUTE_SCRIPT]["data"] != route
                or new_map[BUILDER.GUARD_SCRIPT]["data"] != guard):
            raise RuntimeError(f"{name} script bytes differ from boot image")
        if (new_parts["kernel"] != base_parts["kernel"]
                or new_parts["second"] != base_parts["second"]
                or new_parts["dt"] != base_parts["dt"]
                or new_mtk[:4] != base_mtk[:4] or new_mtk[8:] != base_mtk[8:]):
            raise RuntimeError(f"{name} non-ramdisk fields drifted")
        image_details[name] = {"sha256": digest(candidate[name]),
                               "entry_delta": entry_delta,
                               "kernel_unchanged": True}
    checks.append("boot/recovery exact two-script delta; kernels/wrappers preserved")

    manifest = json.loads(candidate["UPDATE-MANIFEST.json"])
    reset = manifest.get("reset_rc5", {})
    if (manifest.get("enabled_partitions") != list(BUILDER.RC1.RC0.V2.WRITE_TARGETS)
            or manifest.get("publication_authorized") is not False
            or manifest.get("whole_user_erase") is not False
            or manifest.get("format_all") is not False
            or manifest.get("automatic_retry") is not False
            or reset.get("hidden_stock_cleanup_before_titlegate") is not True
            or reset.get("cleanup_request_after_dispatch") is not True
            or reset.get("cleanup_completion_wait_uses_direct_wait_with_3s_watchdog") is not True
            or reset.get("component_disables_parallel") is not True
            or reset.get("force_stop_after_all_disable_results") is not True
            or reset.get("route_record_requires_current_boot_id") is not True
            or reset.get("route_record_requires_physical_route_match") is not True
            or reset.get("volatile_effective_route_healed_from_record") is not True
            or reset.get("compositor_settle_seconds_before_titlegate") != 0
            or reset.get("continuous_process_kill_loop") is not False
            or reset.get("excluded_lineage") != "V9 through V21"):
        raise RuntimeError("manifest safety/RC5 contract drifted")
    checks.append("test-only lock and RC5 safety metadata")

    simg2img = BUILDER.RC1.RC0.V2.BASE.command("simg2img", "/opt/homebrew/bin/simg2img")
    e2fsck = BUILDER.RC1.RC0.V2.BASE.command(
        "e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc5-system-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run([simg2img, str(sparse), str(raw)], check=True)
        if file_hash(raw) != EXPECTED_SYSTEM_RAW_SHA256:
            raise RuntimeError("decoded Stock 3.2 identity drifted")
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                              capture_output=True)
        if fsck.returncode not in (0, 1) or "Pass 5" not in fsck.stdout:
            raise RuntimeError(f"Stock 3.2 filesystem check failed: {fsck.stdout}")
    checks.append("decoded Stock 3.2 identity and read-only filesystem check")

    report = {
        "status": "PASS", "package": str(PACKAGE),
        "sha256": file_hash(PACKAGE), "base_sha256": file_hash(BUILDER.BASE_PACKAGE),
        "checks": checks, "image_details": image_details,
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
