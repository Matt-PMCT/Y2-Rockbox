#!/usr/bin/env python3
"""Fail-closed offline validation of the Stage 1 V3 presentation repair."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v3.py"
SPEC = importlib.util.spec_from_file_location("stage1_v3", BUILDER_PATH)
BUILDER = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BUILDER)

PACKAGE = BUILDER.OUT
EXPECTED_PACKAGE_SHA256 = "38269ad1e8788c3223ffeec2c5375b092335a76cf5b89a5bc4fd6404d887cd36"
EXPECTED_SYSTEM_SHA256 = "6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098"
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


def simulate_guard(pref_boot_id: str, focus: bool, fail_seconds: int,
                   route_change_after: int | None = None) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="y2-v25-guard-sim-") as temp_name:
        temp = Path(temp_name)
        mock_bin = temp / "bin"
        state = temp / "state"
        export = temp / "sd"
        data = temp / "data"
        for path in (mock_bin, state, export, data):
            path.mkdir()
        (state / "route").write_text("rockbox\n", encoding="ascii")
        (state / "uptime").write_text("10.00 0.00\n", encoding="ascii")
        pref = temp / "y2_boot_title_ready_ipc.xml"
        pref.write_text(
            "<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n"
            "<map>\n"
            "    <string name=\"route\">rockbox</string>\n"
            "    <string name=\"title_ready\">1</string>\n"
            "    <string name=\"protocol_version\">3</string>\n"
            f"    <string name=\"boot_id\">{pref_boot_id}</string>\n"
            "</map>\n", encoding="utf-8",
        )
        dispatcher = mock_bin / "dispatcher"
        dispatcher.write_text(r'''#!/bin/sh
NAME=${0##*/}
case "$NAME" in
    getprop)
        case "$1" in
            y2.firmware.route) cat "$Y2_SIM_STATE/route" ;;
            y2.firmware.effective_route) echo rockbox ;;
            y2.p14.route_dispatched) echo unit-boot ;;
        esac
        ;;
    setprop)
        echo "$1=$2" >> "$Y2_SIM_STATE/setprop.log"
        if [ "$1" = "y2.bootanim.titlegate" ] && [ "$2" = "1" ]; then
            echo changed > "$Y2_SIM_STATE/route"
        fi
        ;;
    dumpsys)
        if [ "$Y2_SIM_FOCUS" = "rockbox" ]; then
            echo 'mResumedActivity: ActivityRecord{unit org.rockbox/.RockboxActivity}'
        fi
        ;;
    content)
        echo called > "$Y2_SIM_STATE/content-called"
        sleep 30
        ;;
    pm|am) exit 0 ;;
esac
''', encoding="ascii")
        dispatcher.chmod(0o755)
        for name in ("getprop", "setprop", "dumpsys", "content", "pm", "am"):
            os.symlink(dispatcher.name, mock_bin / name)
        toolbox = mock_bin / "toolbox"
        toolbox.write_text(r'''#!/bin/sh
if [ "$1" != "sleep" ]; then exit 2; fi
NOW=$(cat "$Y2_SIM_STATE/uptime")
NOW=${NOW%%.*}
NOW=$((NOW + 1))
echo "$NOW.00 0.00" > "$Y2_SIM_STATE/uptime"
if [ -n "$Y2_SIM_ROUTE_CHANGE_AFTER" ] && [ "$NOW" -ge "$Y2_SIM_ROUTE_CHANGE_AFTER" ]; then
    echo changed > "$Y2_SIM_STATE/route"
fi
exit 0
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
            "Y2_SIM_STATE": str(state),
            "Y2_SIM_FOCUS": "rockbox" if focus else "none",
            "Y2_SIM_ROUTE_CHANGE_AFTER": (
                str(10 + route_change_after) if route_change_after is not None else ""
            ),
        })
        result = subprocess.run(
            ["/bin/sh", str(BUILDER.GUARD_SOURCE)], env=env,
            capture_output=True, text=True, timeout=10,
        )
        logs = list(data.glob("p14-v8-presentation-*.txt"))
        if result.returncode != 0 or len(logs) != 1:
            raise RuntimeError(
                f"guard simulation failed rc={result.returncode} "
                f"stdout={result.stdout!r} stderr={result.stderr!r} logs={logs}"
            )
        log = logs[0].read_text(encoding="utf-8")
        exported = export / "y2_p14_v8_presentation_latest.txt"
        for _ in range(20):
            if exported.is_file() and exported.stat().st_size > 0:
                break
            time.sleep(0.025)
        return {
            "log": log,
            "setprops": ((state / "setprop.log").read_text(encoding="ascii")
                         if (state / "setprop.log").is_file() else ""),
            "content_called": (state / "content-called").exists(),
            "atomic_export_present": exported.is_file() and exported.stat().st_size > 0,
            "temporary_exports": [path.name for path in export.glob(".*")],
        }


def main() -> None:
    checks: list[str] = []
    if file_hash(PACKAGE) != EXPECTED_PACKAGE_SHA256:
        raise RuntimeError("Stage 1 V3 package identity drifted")
    if file_hash(BUILDER.V2_PACKAGE) != BUILDER.V2_PACKAGE_SHA256:
        raise RuntimeError("Stage 1 V2 physical base drifted")
    expected_order = [
        *BUILDER.V2.PACKAGE_MEMBERS, "UPDATE-MANIFEST.json", "SHA256SUMS.txt",
    ]
    with zipfile.ZipFile(PACKAGE) as candidate_archive, \
            zipfile.ZipFile(BUILDER.V2_PACKAGE) as base_archive:
        if candidate_archive.testzip() is not None:
            raise RuntimeError("candidate CRC failed")
        if candidate_archive.namelist() != expected_order:
            raise RuntimeError("candidate inventory or order drifted")
        candidate = {name: candidate_archive.read(name)
                     for name in candidate_archive.namelist()}
        base = {name: base_archive.read(name) for name in base_archive.namelist()}
    checks.append("pinned identities, CRC, inventory and order")

    sums = dict(line.split("  ", 1) for line in
                candidate["SHA256SUMS.txt"].decode("ascii").splitlines())
    if set(sums.values()) != set(BUILDER.V2.PACKAGE_MEMBERS):
        raise RuntimeError("internal checksum inventory drifted")
    for value, name in sums.items():
        if value != digest(candidate[name]):
            raise RuntimeError(f"internal checksum mismatch: {name}")
    checks.append("internal checksums")

    payload_delta = sorted(
        name for name in BUILDER.V2.PACKAGE_MEMBERS
        if candidate[name] != base[name]
    )
    if payload_delta != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected base payload delta: {payload_delta}")
    if digest(candidate["system.img"]) != EXPECTED_SYSTEM_SHA256:
        raise RuntimeError("Stock 3.2.0 + accepted Beta V2 system drifted")
    for name in ("MT6582_Android_scatter.txt", "lk.bin", "logo.bin", "system.img"):
        if candidate[name] != base[name]:
            raise RuntimeError(f"preserved payload drifted: {name}")
    checks.append("only boot and recovery change; system/LK/logo/scatter exact V2")

    guard = BUILDER.GUARD_SOURCE.read_bytes()
    subprocess.run(["/bin/sh", "-n", str(BUILDER.GUARD_SOURCE)], check=True)
    if (b"/system/bin/content" in guard or b"content query" in guard
            or b"protocol_version\">3</string>" not in guard
            or b"boot_id\">'\"$BOOT_ID\"'</string>" not in guard
            or b"rockbox-current-boot-dispatch-hard-bound" not in guard
            or b"export_log_async" not in guard
            or b"if ! mv \"$EXPORT_TMP\"" not in guard):
        raise RuntimeError("guard source contract failed")
    checks.append("shell syntax, no provider client, authenticated direct record and atomic export")

    image_details = {}
    for name in ("boot.img", "recovery.img"):
        base_parts, base_mtk, base_entries = BUILDER.ramdisk(base[name])
        new_parts, new_mtk, new_entries = BUILDER.ramdisk(candidate[name])
        base_map = {entry["name"]: entry for entry in base_entries}
        new_map = {entry["name"]: entry for entry in new_entries}
        entry_delta = sorted(
            path for path in set(base_map) | set(new_map)
            if path not in base_map or path not in new_map
            or entry_contract(base_map[path]) != entry_contract(new_map[path])
        )
        if entry_delta != [BUILDER.GUARD_SCRIPT]:
            raise RuntimeError(f"{name} ramdisk scope drifted: {entry_delta}")
        if new_map[BUILDER.GUARD_SCRIPT]["data"] != guard:
            raise RuntimeError(f"{name} guard bytes drifted")
        if (new_parts["kernel"] != base_parts["kernel"]
                or new_parts["second"] != base_parts["second"]
                or new_parts["dt"] != base_parts["dt"]
                or new_mtk[:4] != base_mtk[:4]
                or new_mtk[8:] != base_mtk[8:]):
            raise RuntimeError(f"{name} non-ramdisk boot-image fields drifted")
        image_details[name] = {
            "sha256": digest(candidate[name]), "entry_delta": entry_delta,
            "guard_sha256": digest(guard), "kernel_unchanged": True,
        }
    checks.append("boot/recovery exact guard-only ramdisk delta; kernels and wrappers preserved")

    manifest = json.loads(candidate["UPDATE-MANIFEST.json"])
    if (manifest.get("build_identity", {}).get("build_id") != BUILDER.BUILD_ID
            or manifest.get("enabled_partitions") != list(BUILDER.V2.WRITE_TARGETS)
            or manifest.get("publication_authorized") is not False
            or manifest.get("whole_user_erase") is not False
            or manifest.get("format_all") is not False
            or manifest.get("automatic_retry") is not False
            or manifest.get("presentation_guard", {}).get("provider_process_launched") is not False):
        raise RuntimeError("test-only or safety manifest contract drifted")
    checks.append("five-target update-only safety and publication lock")

    direct = simulate_guard("unit-boot", True, 45)
    if ("reason=rockbox-complete-final-title-direct-record" not in direct["log"]
            or "y2.bootanim.titlegate=1" not in direct["setprops"]
            or direct["content_called"]
            or not direct["atomic_export_present"]
            or direct["temporary_exports"]):
        raise RuntimeError(f"direct-record simulation failed: {direct}")
    stale_fail_open = simulate_guard("stale-boot", True, 2)
    if ("reason=rockbox-current-boot-dispatch-hard-bound" not in stale_fail_open["log"]
            or "direct-record" in stale_fail_open["log"]
            or stale_fail_open["content_called"]):
        raise RuntimeError(f"bounded fail-open simulation failed: {stale_fail_open}")
    stale_rejected = simulate_guard("stale-boot", False, 45, route_change_after=3)
    if ("event=presentation-release" in stale_rejected["log"]
            or "direct-record" in stale_rejected["log"]
            or stale_rejected["content_called"]):
        raise RuntimeError(f"stale-record rejection failed: {stale_rejected}")
    checks.append("simulated direct success, stale-ID rejection, bounded foreground fail-open, no content launch")

    report = {
        "status": "PASS",
        "package": str(PACKAGE), "sha256": file_hash(PACKAGE),
        "base_package_sha256": file_hash(BUILDER.V2_PACKAGE),
        "checks": checks, "image_details": image_details,
        "simulations": {
            "direct_record": "PASS", "stale_record_rejected": "PASS",
            "real_time_current_boot_hard_bound": "PASS",
            "provider_process_never_launched": "PASS",
            "atomic_sd_export": "PASS",
        },
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
