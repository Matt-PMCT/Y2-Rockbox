#!/usr/bin/env python3
"""Focused fail-closed validation for reset RC6 early Stock isolation."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc6.py"
SPEC = importlib.util.spec_from_file_location("reset_rc6_builder", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)

PACKAGE = BUILDER.OUT
EXPECTED_PACKAGE_SHA256 = "6b7ae6e082c6f66548d3480e6c83bdf8f14e493cd2e7095c431f238c65784535"
EXPECTED_SYSTEM_SPARSE_SHA256 = "6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098"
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
    parts, mtk, entries = BUILDER.RC5.RC1.RC0.V2.BASE.parse_ramdisk(image)
    return parts, mtk, {entry["name"]: entry for entry in entries}


def normal_release(route: str, title: bool, cleanup_ack: bool,
                   dispatched: bool, elapsed: int) -> str:
    """Small model of the unchanged RC5 release rules plus early ACK."""
    if route == "rockbox" and dispatched and title and cleanup_ack:
        return "title+early-ack"
    if route == "rockbox" and dispatched and elapsed >= 45:
        return "route-hard-bound"
    if elapsed >= 75:
        return "global-hard-bound"
    return "closed"


def main() -> None:
    checks: list[str] = []
    if file_hash(PACKAGE) != EXPECTED_PACKAGE_SHA256:
        raise RuntimeError("RC6 package identity drifted")
    if file_hash(BUILDER.BASE_PACKAGE) != BUILDER.BASE_PACKAGE_SHA256:
        raise RuntimeError("frozen RC5 base drifted")

    expected_order = [
        *BUILDER.RC5.RC1.RC0.V2.PACKAGE_MEMBERS,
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
    checks.append("pinned RC5 base; deterministic full-package inventory and CRC")

    sums = dict(line.split("  ", 1) for line in
                candidate["SHA256SUMS.txt"].decode("ascii").splitlines())
    if set(sums.values()) != set(BUILDER.RC5.RC1.RC0.V2.PACKAGE_MEMBERS):
        raise RuntimeError("internal checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    checks.append("internal SHA-256 manifest")

    payload_delta = sorted(name for name in BUILDER.RC5.RC1.RC0.V2.PACKAGE_MEMBERS
                           if candidate[name] != base[name])
    if payload_delta != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected RC5 payload delta: {payload_delta}")
    for name in ("MT6582_Android_scatter.txt", "lk.bin", "logo.bin", "system.img"):
        if candidate[name] != base[name]:
            raise RuntimeError(f"preserved payload drifted: {name}")
    if digest(candidate["system.img"]) != EXPECTED_SYSTEM_SPARSE_SHA256:
        raise RuntimeError("Stock 3.2 sparse system drifted")
    if digest(candidate["MT6582_Android_scatter.txt"]) != EXPECTED_SCATTER_SHA256:
        raise RuntimeError("scatter drifted")

    scatter = candidate["MT6582_Android_scatter.txt"].decode("utf-8")
    enabled = []
    for block in re.split(r"(?m)^- partition_index:", scatter)[1:]:
        name = re.search(r"(?m)^\s*partition_name:\s*(\S+)\s*$", block)
        active = re.search(r"(?m)^\s*is_download:\s*(true|false)\s*$", block)
        if name and active and active.group(1) == "true":
            enabled.append(name.group(1).upper())
    if enabled != list(BUILDER.RC5.RC1.RC0.V2.WRITE_TARGETS):
        raise RuntimeError(f"write scope drifted: {enabled}")
    forbidden_members = {"MBR", "EBR1", "EBR2", "cache.img", "userdata.img",
                         "preloader_eastaeon82_wet_kk.bin", "secro.img"}
    if forbidden_members.intersection(candidate):
        raise RuntimeError("stateful/protected payload entered candidate")
    checks.append("exact five-target Class A scope; LK/logo/system unchanged")

    _, _, boot_map = image_entries(candidate["boot.img"])
    route = boot_map[BUILDER.ROUTE_SCRIPT]["data"]
    guard = boot_map[BUILDER.GUARD_SCRIPT]["data"]
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc6-syntax-") as temp_name:
        temp = Path(temp_name)
        for name, data in (("route.sh", route), ("guard.sh", guard)):
            path = temp / name
            path.write_bytes(data)
            subprocess.run(["/bin/sh", "-n", str(path)], check=True)
    checks.append("embedded route/guard shell syntax")

    stock_names = ("BOOT", "SD", "PLAY", "HOME", "MAIN", "UNMOUNT", "STATEBAR")
    components = {
        "BOOT": b"com.innioasis.y1.receiver.BootCompletedReceiver",
        "SD": b"com.innioasis.y1.receiver.SDReceiver",
        "PLAY": b"com.innioasis.y1.ui.receiver.PlayControllerReceiver",
        "HOME": b"com.innioasis.y1.activity.SplashActivity",
        "MAIN": b"com.innioasis.y1.activity.MainActivity",
        "UNMOUNT": b"com.innioasis.y1.receiver.UnmountSdcardReceiver",
        "STATEBAR": b"com.innioasis.y1.service.StateBarService",
    }
    if any(value not in route for value in components.values()):
        raise RuntimeError("seven-component Stock inventory incomplete")
    launches = [
        route.index(f'disable_early_stock_component {step} "$STOCK_{name}" & EARLY_PID_{step}=$!'.encode())
        for step, name in enumerate(stock_names, 1)
    ]
    waits = [route.index(f'wait "$EARLY_PID_{step}"'.encode()) for step in range(1, 8)]
    result_loop = route.index(b"for EARLY_STEP in 1 2 3 4 5 6 7; do")
    force_stop = route.index(
        b'bounded_cleanup_command "$EARLY_RESULT" am force-stop "$STOCK_PACKAGE"')
    final_revalidation = route.index(
        b'|| ! validate_early_isolation_boundary; then', force_stop)
    ack = route.index(b'setprop "$CLEANUP_ACK_PROPERTY" "$BOOT_ID"', final_revalidation)
    boot_wait = route.index(b"BOOT_COMPLETE_TICKS=0", ack)
    dispatch = route.index(b'setprop "$DISPATCH_PROPERTY" "$BOOT_ID"', boot_wait)
    if not max(launches) < min(waits) <= max(waits) < result_loop < force_stop \
            < final_revalidation < ack < boot_wait < dispatch:
        raise RuntimeError("early isolation ordering is not parallel/force-stop/revalidate/ack/boot/dispatch")
    pm_probe = route.index(b'bounded_command "$EARLY_PM_RESULT" pm path "$STOCK_PACKAGE"')
    if not pm_probe < min(launches):
        raise RuntimeError("bounded Stock PM readiness does not precede early isolation")
    if route.count(b'bounded_cleanup_command "$EARLY_RESULT" pm disable') != 1:
        raise RuntimeError("early disable helper count drifted")
    if (b"pre_reveal_cleanup_worker" in route
            or b".rc4-cleanup-" in route
            or route.count(b'am force-stop "$STOCK_PACKAGE"') != 1):
        raise RuntimeError("late/second Stock cleanup survived")
    checks.append("bounded PM readiness then seven parallel disables, force-stop-last, revalidate, early ACK")

    boundary_start = route.index(b"validate_early_isolation_boundary() {")
    boundary_end = route.index(b"\n}\n\n# Prevent Stock", boundary_start)
    boundary = route[boundary_start:boundary_end]
    for token in (b"resolve_current_route", b'getprop "$PHYSICAL_ROUTE_PROPERTY"',
                  b'getprop "$DISPATCH_PROPERTY"', b'ROUTE" = "rockbox',
                  b'ROUTE" = "settings'):
        if token not in boundary:
            raise RuntimeError(f"early boundary missing {token!r}")
    if any(token in route for token in (
            b'am force-stop "org.rockbox"', b'am force-stop "$ROCKBOX_PACKAGE"',
            b"REDRAW_ACK", b"presentation_epoch", b"y2_boot_title_ready_ipc.xml",
            b"dumpsys window", b"SurfaceFlinger", b"kill -9")):
        raise RuntimeError("forbidden Rockbox/redraw/quiescence/recurring behavior entered route")
    checks.append("current-boot/physical/effective/empty-dispatch boundary; no Rockbox mutation or redraw protocol")

    stock_policy = route[route.index(b'if [ "$ROUTE" = "stock" ]; then'):
                         route.index(b"# Do not use am -W")]
    for name in stock_names:
        if stock_policy.count(f'pm enable "$STOCK_{name}"'.encode()) != 1:
            raise RuntimeError(f"Stock enable symmetry missing: {name}")
    if b"pm disable" in stock_policy:
        raise RuntimeError("Stock branch contains isolation disable")
    checks.append("Stock route skips early block and symmetrically enables exact seven components")

    if (b'FAIL_OPEN_SECONDS="${Y2_TEST_FAIL_OPEN_SECONDS:-45}"' not in guard
            or b'GLOBAL_FAIL_OPEN_SECONDS="${Y2_TEST_GLOBAL_FAIL_OPEN_SECONDS:-75}"' not in guard
            or b"rockbox-complete-final-title-direct-record" not in guard
            or b'getprop "$CLEANUP_ACK_PROPERTY"' not in guard):
        raise RuntimeError("guard title/ACK/fail-open contract drifted")
    _, _, base_boot_map = image_entries(base["boot.img"])
    expected_guard = BUILDER.patch_guard(base_boot_map[BUILDER.GUARD_SCRIPT]["data"])
    if guard != expected_guard:
        raise RuntimeError("guard differs beyond RC6's exact identity/comment transform")
    if normal_release("rockbox", True, False, True, 20) != "closed":
        raise RuntimeError("model accepted title without early ACK")
    if normal_release("rockbox", True, True, True, 20) != "title+early-ack":
        raise RuntimeError("model rejected authenticated title plus early ACK")
    if normal_release("rockbox", False, False, True, 45) != "route-hard-bound":
        raise RuntimeError("45-second fail-open model drifted")
    if normal_release("", False, False, False, 75) != "global-hard-bound":
        raise RuntimeError("75-second fail-open model drifted")
    checks.append("title cannot normally release without early ACK; 45/75 fail-opens preserved")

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
            raise RuntimeError(f"{name} embedded scripts differ")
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
    reset = manifest.get("reset_rc6", {})
    if (manifest.get("enabled_partitions") != list(BUILDER.RC5.RC1.RC0.V2.WRITE_TARGETS)
            or manifest.get("publication_authorized") is not False
            or manifest.get("whole_user_erase") is not False
            or manifest.get("format_all") is not False
            or manifest.get("automatic_retry") is not False
            or reset.get("early_isolation_before_boot_complete_wait") is not True
            or reset.get("early_isolation_before_dispatch") is not True
            or reset.get("stock_components_disabled_parallel") != 7
            or reset.get("stock_route_reenables_same_components") != 7
            or reset.get("late_cleanup_worker") is not False
            or reset.get("rockbox_package_mutation_during_startup") is not False
            or reset.get("title_protocol_changed") is not False
            or reset.get("runtime_quiescence_polling") is not False):
        raise RuntimeError("manifest safety/RC6 contract drifted")
    checks.append("test-only lock and RC6 safety metadata")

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
