#!/usr/bin/env python3
"""Fail-closed offline validation for the V2 + Stock 3.2 reset RC0."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_reset_rc0.py"
SPEC = importlib.util.spec_from_file_location("reset_rc0_builder", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)

PACKAGE = BUILDER.OUT
EXPECTED_PACKAGE_SHA256 = "4f7a04116ae33a5324e399b3268809a729b25dd958a2ce16ce2bc9c9c5f6e0d1"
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


def simulate_guard(*, pref_boot_id: str, effective_route: str,
                   dispatched: str, fail_seconds: int,
                   global_seconds: int) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc0-guard-") as temp_name:
        temp = Path(temp_name)
        mock_bin = temp / "bin"
        state = temp / "state"
        export = temp / "internal-storage"
        data = temp / "data"
        for path in (mock_bin, state, export, data):
            path.mkdir()
        (state / "route").write_text("rockbox\n", encoding="ascii")
        (state / "uptime").write_text("10.00 0.00\n", encoding="ascii")
        pref = temp / "y2_boot_title_ready_ipc.xml"
        pref.write_text(
            "<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n"
            "<map>\n"
            "  <string name=\"route\">rockbox</string>\n"
            "  <string name=\"title_ready\">1</string>\n"
            "  <string name=\"protocol_version\">3</string>\n"
            f"  <string name=\"boot_id\">{pref_boot_id}</string>\n"
            "</map>\n", encoding="utf-8",
        )
        dispatcher = mock_bin / "dispatcher"
        dispatcher.write_text(r'''#!/bin/sh
NAME=${0##*/}
case "$NAME" in
    getprop)
        case "$1" in
            y2.firmware.route) cat "$Y2_SIM_STATE/route" ;;
            y2.firmware.effective_route) echo "$Y2_SIM_EFFECTIVE_ROUTE" ;;
            y2.p14.route_dispatched) echo "$Y2_SIM_DISPATCHED" ;;
        esac
        ;;
    setprop)
        echo "$1=$2" >> "$Y2_SIM_STATE/setprop.log"
        if [ "$1" = "y2.bootanim.titlegate" ] && [ "$2" = "1" ]; then
            echo released > "$Y2_SIM_STATE/route"
        fi
        ;;
    dumpsys) ;;
    pm|am) echo "$NAME $*" >> "$Y2_SIM_STATE/package-mutation.log" ;;
esac
''', encoding="ascii")
        dispatcher.chmod(0o755)
        for name in ("getprop", "setprop", "dumpsys", "pm", "am"):
            os.symlink(dispatcher.name, mock_bin / name)
        toolbox = mock_bin / "toolbox"
        toolbox.write_text(r'''#!/bin/sh
[ "$1" = "sleep" ] || exit 2
NOW=$(cat "$Y2_SIM_STATE/uptime")
NOW=${NOW%%.*}
NOW=$((NOW + 1))
echo "$NOW.00 0.00" > "$Y2_SIM_STATE/uptime"
''', encoding="ascii")
        toolbox.chmod(0o755)
        broker = temp / "broker.sh"
        broker.write_text("#!/bin/sh\nexit 0\n", encoding="ascii")
        broker.chmod(0o755)
        env = dict(os.environ)
        env.update({
            "PATH": f"{mock_bin}:/usr/bin:/bin",
            "Y2_TEST_BOOT_ID": "unit-boot",
            "Y2_TEST_DATA_ROOT": str(data),
            "Y2_TEST_TITLE_PREF_PATHS": str(pref),
            "Y2_TEST_EXPORT_ROOTS": str(export),
            "Y2_TEST_TOOLBOX": str(toolbox),
            "Y2_TEST_BROKER_HELPER": str(broker),
            "Y2_TEST_SYSTEM_SHELL": "/bin/sh",
            "Y2_TEST_UPTIME_SOURCE": str(state / "uptime"),
            "Y2_TEST_FAIL_OPEN_SECONDS": str(fail_seconds),
            "Y2_TEST_GLOBAL_FAIL_OPEN_SECONDS": str(global_seconds),
            "Y2_SIM_STATE": str(state),
            "Y2_SIM_EFFECTIVE_ROUTE": effective_route,
            "Y2_SIM_DISPATCHED": dispatched,
        })
        guard = temp / "guard.sh"
        guard.write_bytes(extract_scripts()[BUILDER.GUARD_SCRIPT])
        result = subprocess.run(
            ["/bin/sh", str(guard)], env=env, capture_output=True,
            text=True, timeout=10,
        )
        logs = list(data.glob("p14-v8-presentation-*.txt"))
        if result.returncode != 0 or len(logs) != 1:
            raise RuntimeError(
                f"guard simulation failed rc={result.returncode} "
                f"stdout={result.stdout!r} stderr={result.stderr!r} logs={logs}"
            )
        exported = export / "y2_p14_v8_presentation_latest.txt"
        for _ in range(20):
            if exported.is_file() and exported.stat().st_size:
                break
            time.sleep(0.025)
        mutation = state / "package-mutation.log"
        return {
            "log": logs[0].read_text(encoding="utf-8"),
            "setprops": ((state / "setprop.log").read_text(encoding="ascii")
                         if (state / "setprop.log").is_file() else ""),
            "package_mutation": (mutation.read_text(encoding="ascii")
                                 if mutation.is_file() else ""),
            "atomic_export": exported.is_file() and exported.stat().st_size > 0,
            "temporary_exports": [path.name for path in export.glob(".*")],
        }


def extract_scripts() -> dict[str, bytes]:
    with zipfile.ZipFile(PACKAGE) as archive:
        _, _, entries = BUILDER.V2.BASE.parse_ramdisk(archive.read("boot.img"))
    entry_map = {entry["name"]: entry["data"] for entry in entries}
    return {
        BUILDER.ROUTE_SCRIPT: entry_map[BUILDER.ROUTE_SCRIPT],
        BUILDER.GUARD_SCRIPT: entry_map[BUILDER.GUARD_SCRIPT],
    }


def main() -> None:
    checks: list[str] = []
    if file_hash(PACKAGE) != EXPECTED_PACKAGE_SHA256:
        raise RuntimeError("reset RC0 package identity drifted")
    if file_hash(BUILDER.BASE_PACKAGE) != BUILDER.BASE_PACKAGE_SHA256:
        raise RuntimeError("frozen V2 + Stock 3.2 base drifted")
    expected_order = [
        *BUILDER.V2.PACKAGE_MEMBERS, "UPDATE-MANIFEST.json", "SHA256SUMS.txt",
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
    checks.append("pinned identities, CRC, member inventory and deterministic order")

    sums = dict(line.split("  ", 1) for line in
                candidate["SHA256SUMS.txt"].decode("ascii").splitlines())
    if set(sums.values()) != set(BUILDER.V2.PACKAGE_MEMBERS):
        raise RuntimeError("internal checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    checks.append("internal SHA-256 manifest")

    payload_delta = sorted(
        name for name in BUILDER.V2.PACKAGE_MEMBERS
        if candidate[name] != base[name]
    )
    if payload_delta != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected frozen-base delta: {payload_delta}")
    for name in ("MT6582_Android_scatter.txt", "lk.bin", "logo.bin", "system.img"):
        if candidate[name] != base[name]:
            raise RuntimeError(f"preserved V2/Stock 3.2 payload drifted: {name}")
    if digest(candidate["system.img"]) != EXPECTED_SYSTEM_SPARSE_SHA256:
        raise RuntimeError("Stock 3.2 sparse system identity drifted")
    if digest(candidate["MT6582_Android_scatter.txt"]) != EXPECTED_SCATTER_SHA256:
        raise RuntimeError("five-target scatter identity drifted")
    checks.append("only boot/recovery changed; V2 LK/logo and Stock 3.2 system preserved")

    scatter = candidate["MT6582_Android_scatter.txt"].decode("utf-8")
    enabled = []
    for block in re.split(r"(?m)^- partition_index:", scatter)[1:]:
        name = re.search(r"(?m)^\s*partition_name:\s*(\S+)\s*$", block)
        active = re.search(r"(?m)^\s*is_download:\s*(true|false)\s*$", block)
        if name and active and active.group(1) == "true":
            enabled.append(name.group(1).upper())
    if enabled != list(BUILDER.V2.WRITE_TARGETS):
        raise RuntimeError(f"scatter write scope drifted: {enabled}")
    forbidden_members = {"MBR", "EBR1", "EBR2", "cache.img", "userdata.img",
                         "preloader_eastaeon82_wet_kk.bin", "secro.img"}
    if forbidden_members.intersection(candidate):
        raise RuntimeError("stateful/protected payload entered update-only package")
    checks.append("Class A five-target update-only scope; userdata and tables absent")

    image_details = {}
    scripts = extract_scripts()
    route = scripts[BUILDER.ROUTE_SCRIPT]
    guard = scripts[BUILDER.GUARD_SCRIPT]
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc0-syntax-") as temp_name:
        temp = Path(temp_name)
        for name, data in (("route.sh", route), ("guard.sh", guard)):
            path = temp / name
            path.write_bytes(data)
            subprocess.run(["/bin/sh", "-n", str(path)], check=True)
    route_forbidden = (
        b'pm enable "$ROCKBOX_ROUTE"', b'pm enable "$ROCKBOX_STORAGE"',
        b'pm enable "$ROCKBOX_MEDIA"', b'pm disable "$STOCK_BOOT"',
        b'am force-stop "$STOCK_PACKAGE"',
    )
    if (b"sys.boot_completed" not in route
            or b"pre_dispatch_rockbox_policy=unchanged" not in route
            or b"post_dispatch_stock_process=preserved" not in route
            or any(token in route for token in route_forbidden)):
        raise RuntimeError("route lifecycle reset contract failed")
    if (b"GLOBAL_FAIL_OPEN_SECONDS" not in guard
            or b"global-monotonic-hard-bound" not in guard
            or b"rockbox-complete-final-title-direct-record" not in guard
            or b"framework2.jar" not in guard
            or any(token in guard for token in
                   (b"StateBarService", b"kill -9", b"settings-overlay", b"mCurrentFocus"))):
        raise RuntimeError("presentation guard reset contract failed")

    for name in ("boot.img", "recovery.img"):
        base_parts, base_mtk, base_entries = BUILDER.V2.BASE.parse_ramdisk(base[name])
        new_parts, new_mtk, new_entries = BUILDER.V2.BASE.parse_ramdisk(candidate[name])
        base_map = {entry["name"]: entry for entry in base_entries}
        new_map = {entry["name"]: entry for entry in new_entries}
        entry_delta = sorted(
            path for path in set(base_map) | set(new_map)
            if path not in base_map or path not in new_map
            or entry_contract(base_map[path]) != entry_contract(new_map[path])
        )
        if entry_delta != [BUILDER.ROUTE_SCRIPT, BUILDER.GUARD_SCRIPT]:
            raise RuntimeError(f"{name} ramdisk scope drifted: {entry_delta}")
        if (new_map[BUILDER.ROUTE_SCRIPT]["data"] != route
                or new_map[BUILDER.GUARD_SCRIPT]["data"] != guard):
            raise RuntimeError(f"{name} embedded script bytes drifted")
        if (new_parts["kernel"] != base_parts["kernel"]
                or new_parts["second"] != base_parts["second"]
                or new_parts["dt"] != base_parts["dt"]
                or new_mtk[:4] != base_mtk[:4]
                or new_mtk[8:] != base_mtk[8:]):
            raise RuntimeError(f"{name} non-ramdisk fields drifted")
        image_details[name] = {
            "sha256": digest(candidate[name]), "entry_delta": entry_delta,
            "kernel_unchanged": True,
        }
    checks.append("boot/recovery exact two-script delta; kernels and MTK wrappers preserved")
    checks.append("shell syntax; no Rockbox startup mutation or Stock vendor shutdown")

    manifest = json.loads(candidate["UPDATE-MANIFEST.json"])
    reset = manifest.get("reset_rc0", {})
    if (manifest.get("enabled_partitions") != list(BUILDER.V2.WRITE_TARGETS)
            or manifest.get("publication_authorized") is not False
            or manifest.get("whole_user_erase") is not False
            or manifest.get("format_all") is not False
            or manifest.get("automatic_retry") is not False
            or reset.get("excluded_lineage") != "V9 through V21"
            or reset.get("rockbox_package_mutation_during_startup") is not False
            or reset.get("stock_process_preserved_after_rockbox_title") is not True):
        raise RuntimeError("manifest safety/reset contract drifted")
    checks.append("test-only publication lock and state-preserving safety metadata")

    simg2img = BUILDER.V2.BASE.command("simg2img", "/opt/homebrew/bin/simg2img")
    e2fsck = BUILDER.V2.BASE.command(
        "e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-reset-rc0-system-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run([simg2img, str(sparse), str(raw)], check=True)
        if file_hash(raw) != EXPECTED_SYSTEM_RAW_SHA256:
            raise RuntimeError("decoded Stock 3.2 system identity drifted")
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                              capture_output=True)
        if fsck.returncode not in (0, 1) or "Pass 5" not in fsck.stdout:
            raise RuntimeError(f"Stock 3.2 filesystem check failed: {fsck.stdout}")
    checks.append("decoded Stock 3.2 raw identity and read-only filesystem check")

    direct = simulate_guard(
        pref_boot_id="unit-boot", effective_route="rockbox",
        dispatched="unit-boot", fail_seconds=45, global_seconds=75,
    )
    if ("reason=rockbox-complete-final-title-direct-record" not in direct["log"]
            or "y2.bootanim.titlegate=1" not in direct["setprops"]
            or direct["package_mutation"]
            or not direct["atomic_export"] or direct["temporary_exports"]):
        raise RuntimeError(f"current-boot title simulation failed: {direct}")
    global_release = simulate_guard(
        pref_boot_id="stale-boot", effective_route="", dispatched="",
        fail_seconds=45, global_seconds=2,
    )
    if ("reason=global-monotonic-hard-bound" not in global_release["log"]
            or "direct-record" in global_release["log"]
            or "y2.bootanim.titlegate=1" not in global_release["setprops"]
            or global_release["package_mutation"]):
        raise RuntimeError(f"global fail-open simulation failed: {global_release}")
    checks.append("simulated direct title release and unconditional global fail-open")

    report = {
        "status": "PASS", "package": str(PACKAGE),
        "sha256": file_hash(PACKAGE),
        "frozen_base_sha256": file_hash(BUILDER.BASE_PACKAGE),
        "checks": checks, "image_details": image_details,
        "simulations": {
            "current_boot_direct_title": "PASS",
            "global_monotonic_fail_open": "PASS",
            "startup_package_mutation": "ABSENT",
        },
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
