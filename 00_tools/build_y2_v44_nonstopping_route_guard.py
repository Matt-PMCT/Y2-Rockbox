#!/usr/bin/env python3
"""Build V44 with a route guard that never force-stops the stock package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V43 = ROOT / "12_build_outputs" / "y2-v43-stock-power-isolation"
OUT = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard"
ZIP = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-16T05:15:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 5, 15, 0)
CPIO_MTIME = 1784178900
PARTITION_SIZE = 16 * 1024 * 1024
ROUTE_GUARD_PATH = "sbin/y2v40routeguard.sh"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v43_builder = load_module(
    "v43_builder", ROOT / "00_tools" / "build_y2_v43_stock_power_isolation.py"
)
v40_builder = load_module(
    "v40_builder", ROOT / "00_tools" / "build_y2_v40_route_isolation.py"
)
boot_tools = v40_builder.boot_tools
FILES = v43_builder.FILES


# The legacy filename/service name is intentionally retained so only one CPIO file
# changes in each image. Unlike `am force-stop`, killing the already-running process
# does not call PackageManager.setPackageStoppedState() and cannot persist a stopped
# bit into the next stock boot.
NONSTOPPING_GUARD_SCRIPT = r"""#!/system/bin/sh

LOG_ROOT="/data/local/tmp/Y2_V44_ROUTE_GUARD"
LOG="$LOG_ROOT/events.txt"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"

mkdir -p "$LOG_ROOT"
chmod 0755 "$LOG_ROOT"

log_event() {
    echo "date=`date 2>/dev/null` uptime=`cat /proc/uptime 2>/dev/null` $*" >> "$LOG"
    chmod 0644 "$LOG"
}

kill_stock_processes() {
    ps | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST; do
        case "$NAME" in
            "$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)
                log_event "route=$ROUTE process=$NAME pid=$PID action=kill-process"
                kill -9 "$PID" >> "$LOG" 2>&1
                RESULT=$?
                log_event "route=$ROUTE process=$NAME pid=$PID action=kill-result result=$RESULT"
                ;;
        esac
    done
}

ROUTE=`getprop "$ROUTE_PROPERTY"`
case "$ROUTE" in
    rockbox|settings)
        ;;
    *)
        log_event "guard=refused route=$ROUTE"
        exit 0
        ;;
esac

log_event "guard=start route=$ROUTE package=$STOCK_PACKAGE mode=nonstopping-process-kill"
while [ "`getprop "$ROUTE_PROPERTY"`" = "$ROUTE" ]; do
    kill_stock_processes
    sleep 1
done

log_event "guard=exit route=`getprop "$ROUTE_PROPERTY"` expected=$ROUTE"
exit 0
"""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def copy_inputs() -> None:
    missing = [name for name in FILES if not (V43 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V43 inputs: " + ", ".join(missing))
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(V43 / name, OUT / name)


def patch_guard(image_name: str, rc_name: str, route_service: str) -> dict:
    path = OUT / image_name
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = v40_builder.v39_builder.parse_mtk_ramdisk(
        parts["ramdisk"]
    )
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError(f"{image_name} CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}
    if ROUTE_GUARD_PATH not in entry_map or rc_name not in entry_map:
        raise RuntimeError(f"{image_name} is missing the V40 route guard contract")

    old_guard = entry_map[ROUTE_GUARD_PATH]["data"]
    if b'am force-stop "$STOCK_PACKAGE"' not in old_guard:
        raise RuntimeError(f"{image_name} does not contain the expected force-stop guard")
    rc = entry_map[rc_name]["data"]
    expected_hook = (
        f"on property:sys.boot_completed=1\n"
        f"    start y2v40routeguard\n"
        f"    start {route_service}"
    ).encode("ascii")
    if rc.count(expected_hook) != 1:
        raise RuntimeError(f"{image_name}:{rc_name} route hook is not the V43 baseline")

    guard_entry = entry_map[ROUTE_GUARD_PATH]
    guard_entry["data"] = NONSTOPPING_GUARD_SCRIPT.encode("ascii")
    guard_entry["mtime"] = CPIO_MTIME

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError(f"{image_name} exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = v40_builder.v39_builder.parse_mtk_ramdisk(
        final_parts["ramdisk"]
    )
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    final_guard = final_entries[ROUTE_GUARD_PATH]["data"]
    if final_guard != NONSTOPPING_GUARD_SCRIPT.encode("ascii"):
        raise RuntimeError(f"{image_name} did not retain the exact V44 guard")
    if b"force-stop" in final_guard or b"set-stopped-state" in final_guard:
        raise RuntimeError(f"{image_name} still mutates Android package stopped state")
    if final_label != label or final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{image_name} container label or kernel changed unexpectedly")

    return {
        "image": image_name,
        "rc": rc_name,
        "route_service": route_service,
        "mtk_label": label,
        "changed_cpio_entries": [ROUTE_GUARD_PATH],
        "guard_path": ROUTE_GUARD_PATH,
        "old_guard_sha256": sha256_bytes(old_guard),
        "new_guard_sha256": sha256_bytes(final_guard),
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "outer_name_unchanged": final_parts["name"] == parts["name"],
        "size": len(after),
    }


def write_reports(boot_patch: dict, recovery_patch: dict) -> dict:
    files = {}
    for name in FILES:
        current = sha256(OUT / name)
        previous = sha256(V43 / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": current,
            "v43_sha256": previous,
            "changed_from_v43": current != previous,
        }

    manifest = {
        "build": "y2-v44-nonstopping-route-guard",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v43-stock-power-isolation",
        "physical_trigger": {
            "v43_initial_stock": "First no-key boot reached the stock root UI",
            "v43_power_failure": (
                "Short-power sleep and wake did not work before any V43 Rockbox or USB test"
            ),
            "repeated_pattern": (
                "V41 and V42 also lost stock power/USB behavior after an alternate route "
                "ran the V40 stock-package force-stop guard"
            ),
        },
        "root_cause_hypothesis": (
            "Android forceStopPackage sets the per-user package stopped state. The V40 "
            "guard repeated that operation against the system-UID Innioasis package; the "
            "state can outlive the alternate route and suppress later stock initialization."
        ),
        "fix": (
            "Keep the alternate-route guard but kill only matching running Innioasis "
            "processes by PID. Never call am force-stop, pm disable, or set-stopped-state."
        ),
        "recovery_precondition": (
            "Restore official stock and prove stock sleep/wake before V44. V44 deliberately "
            "does not attempt to repair already-persisted package state."
        ),
        "boot_image": boot_patch,
        "recovery_image": recovery_patch,
        "unchanged": (
            "V43 system/APK and all Java/native behavior, LK/key routing, kernels, route "
            "hooks, USB guard, logos, partition data, cache, and userdata"
        ),
        "files": files,
        "flash_scope_from_v43": "boot.img and recovery.img only; complete ZIP remains the supported package",
        "selection_authority": "unchanged LK keypad matrix and selected init file",
    }
    (OUT / "y2-v44-nonstopping-route-guard.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v43"]]
    lines = [
        "# Y2 V44 Non-Stopping Route Guard",
        "",
        "V44 replaces the V40 alternate-route `am force-stop` loop with direct",
        "process termination that cannot set Android's persistent package-stopped bit.",
        "",
        "## Changed from V43",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        "- Only `sbin/y2v40routeguard.sh` changes inside each boot image.",
        "- V43's complete system image and APK are byte-identical.",
        "- Kernels, init route hooks, LK, USB guard, cache, and userdata are unchanged.",
        "",
        "## Physical precondition",
        "",
        "Restore official stock and prove stock sleep/wake before flashing V44.",
        "Do not use V44 as a repair for the current failed V43 runtime state.",
        "",
    ]
    (OUT / "y2-v44-nonstopping-route-guard.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(OUT.iterdir()):
            info = zipfile.ZipInfo(path.name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())


def main() -> None:
    copy_inputs()
    boot_patch = patch_guard("boot.img", "factory_init.rc", "y2v38setroute")
    recovery_patch = patch_guard("recovery.img", "init.rc", "y2v38rbroute")
    manifest = write_reports(boot_patch, recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(OUT.relative_to(ROOT)),
                "zip": str(ZIP.relative_to(ROOT)),
                "zip_sha256": zip_hash,
                "changed_from_v43": [
                    name
                    for name, item in manifest["files"].items()
                    if item["changed_from_v43"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
