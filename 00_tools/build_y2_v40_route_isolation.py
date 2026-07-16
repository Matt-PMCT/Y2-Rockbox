#!/usr/bin/env python3
"""Build V40 route isolation and reliable Rockbox USB return from V39."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V39 = ROOT / "12_build_outputs" / "y2-v39-route-shield-usb"
V40_SYSTEM = (
    ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v40-route-isolation"
)
OUT = ROOT / "12_build_outputs" / "y2-v40-route-isolation"
ZIP = ROOT / "12_build_outputs" / "y2-v40-route-isolation.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v40-route-isolation.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-16T06:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 6, 30, 0)
CPIO_MTIME = 1784176200
PARTITION_SIZE = 16 * 1024 * 1024
ROUTE_GUARD_SERVICE = "y2v40routeguard"
ROUTE_GUARD_PATH = "sbin/y2v40routeguard.sh"

V39_BUILDER_PATH = ROOT / "00_tools" / "build_y2_v39_route_shield_usb.py"
spec = importlib.util.spec_from_file_location("v39_builder", V39_BUILDER_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot import {V39_BUILDER_PATH}")
v39_builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v39_builder)
boot_tools = v39_builder.boot_tools
FILES = v39_builder.FILES

ROUTE_GUARD_SCRIPT = r"""#!/system/bin/sh

LOG_ROOT="/data/local/tmp/Y2_V40_ROUTE_GUARD"
LOG="$LOG_ROOT/events.txt"
ROUTE_PROPERTY="y2.firmware.route"
STOCK_PACKAGE="com.innioasis.y2"
NEEDS_INITIAL_STOP=1

mkdir -p "$LOG_ROOT"
chmod 0755 "$LOG_ROOT"

log_event() {
    echo "date=`date 2>/dev/null` uptime=`cat /proc/uptime 2>/dev/null` $*" >> "$LOG"
    chmod 0644 "$LOG"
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

log_event "guard=start route=$ROUTE package=$STOCK_PACKAGE"
while [ "`getprop "$ROUTE_PROPERTY"`" = "$ROUTE" ]; do
    STOCK_RUNNING=0
    ps | grep "$STOCK_PACKAGE" | grep -v grep >/dev/null 2>&1 && STOCK_RUNNING=1

    if [ "$NEEDS_INITIAL_STOP" -eq 1 -o "$STOCK_RUNNING" -eq 1 ]; then
        log_event "route=$ROUTE stockRunning=$STOCK_RUNNING action=force-stop-stock"
        am force-stop "$STOCK_PACKAGE" >> "$LOG" 2>&1
        RESULT=$?
        log_event "route=$ROUTE action=force-stop-result result=$RESULT"
        if [ "$RESULT" -eq 0 ]; then
            NEEDS_INITIAL_STOP=0
        fi
    fi
    sleep 1
done

log_event "guard=exit route=`getprop "$ROUTE_PROPERTY"` expected=$ROUTE"
exit 0
"""

SERVICE_BLOCK = f"""

# Y2 V40: this root guard exists only in alternate-route init files. It clears
# the Innioasis task and suppresses its scanner/status overlays without changing
# the normal no-key stock route.
service {ROUTE_GUARD_SERVICE} /system/bin/sh /{ROUTE_GUARD_PATH}
    class late_start
    user root
    group root shell log system sdcard_r sdcard_rw media_rw
    oneshot
    seclabel u:r:init_shell:s0
"""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def copy_inputs() -> None:
    missing = [name for name in FILES if not (V39 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V39 inputs: " + ", ".join(missing))
    system_image = V40_SYSTEM / "system.img"
    if not system_image.is_file():
        raise FileNotFoundError(f"Missing V40 system image: {system_image}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = system_image if name == "system.img" else V39 / name
        shutil.copy2(source, OUT / name)


def patch_route_rc(entry: dict, route_service: str) -> None:
    text = entry["data"].decode("utf-8")
    if "Y2 V40:" in text or ROUTE_GUARD_SERVICE in text:
        raise RuntimeError("Refusing to apply the V40 route guard twice")
    trigger = f"on property:sys.boot_completed=1\n    start {route_service}"
    replacement = (
        "on property:sys.boot_completed=1\n"
        f"    start {ROUTE_GUARD_SERVICE}\n"
        f"    start {route_service}"
    )
    if text.count(trigger) != 1:
        raise RuntimeError(f"Expected one boot trigger for {route_service}")
    text = text.replace(trigger, replacement)
    text = text.rstrip() + "\n" + SERVICE_BLOCK.lstrip()
    entry["data"] = text.encode("utf-8")
    entry["mtime"] = CPIO_MTIME


def patch_image(image_name: str, rc_name: str, route_service: str) -> dict:
    path = OUT / image_name
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = v39_builder.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError(f"{image_name} CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}

    patch_route_rc(entry_map[rc_name], route_service)
    v39_builder.upsert_cpio_entry(
        entries,
        ROUTE_GUARD_PATH,
        ROUTE_GUARD_SCRIPT.encode("ascii"),
        0o100750,
    )
    script_entry = next(entry for entry in entries if entry["name"] == ROUTE_GUARD_PATH)
    script_entry["mtime"] = CPIO_MTIME

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError(f"{image_name} exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = v39_builder.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    rc = final_entries[rc_name]["data"]
    expected = (
        f"on property:sys.boot_completed=1\n"
        f"    start {ROUTE_GUARD_SERVICE}\n"
        f"    start {route_service}"
    ).encode("ascii")
    if rc.count(expected) != 1 or ROUTE_GUARD_PATH not in final_entries:
        raise RuntimeError(f"{image_name}:{rc_name} route guard did not verify")
    if final_label != label or final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{image_name} container or kernel changed unexpectedly")
    return {
        "image": image_name,
        "mtk_label": label,
        "changed_cpio_entries": [rc_name, ROUTE_GUARD_PATH],
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "outer_name_unchanged": final_parts["name"] == parts["name"],
        "size": len(after),
    }


def write_reports(boot_patch: dict, recovery_patch: dict) -> dict:
    files = {}
    for name in FILES:
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": sha256(OUT / name),
            "v39_sha256": sha256(V39 / name),
            "changed_from_v39": (OUT / name).read_bytes() != (V39 / name).read_bytes(),
        }

    manifest = {
        "build": "y2-v40-route-isolation",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v39-route-shield-usb",
        "physical_trigger": {
            "route_overlay": "V39 still showed Innioasis scan/rescan dialogs and status-strip pixels on alternate routes",
            "usb_return": "V39 skipped relaunch when Rockbox was alive but paused behind the stock task",
        },
        "fixes": {
            "route_isolation": (
                "A root init guard force-stops com.innioasis.y2 only on the fixed "
                "Rockbox and Boot Settings routes"
            ),
            "usb_return": (
                "The Android reassert service always starts the single-task Rockbox "
                "activity to bring an existing runtime back to the foreground"
            ),
        },
        "unchanged": (
            "normal stock init, LK/key mappings, kernels, logo.bin, boot animation, "
            "V39 USB guard, partition tables, cache, and userdata"
        ),
        "boot_image": boot_patch,
        "recovery_image": recovery_patch,
        "route_guard_service": ROUTE_GUARD_SERVICE,
        "files": files,
        "flash_scope_from_v39": "boot.img, recovery.img, and system.img differ; full ZIP supported",
        "selection_authority": "unchanged LK keypad matrix and selected init file",
    }
    (OUT / "y2-v40-route-isolation.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v39"]]
    lines = [
        "# Y2 V40 Route Isolation",
        "",
        "V40 suppresses the Innioasis task on the two alternate firmware routes and",
        "reliably brings an existing Rockbox task forward after USB storage returns.",
        "",
        "## Changed from V39",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        "- Normal/no-key stock init is byte-identical to V39.",
        "- LK, key mappings, kernels, logo.bin, boot animation, V39 USB guard,",
        "  partition tables, cache, and userdata are unchanged.",
        "",
        "Use the complete V40 ZIP with Download Only. Never use Format All.",
        "",
    ]
    (OUT / "y2-v40-route-isolation.md").write_text(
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
    boot_patch = patch_image("boot.img", "factory_init.rc", "y2v38setroute")
    recovery_patch = patch_image("recovery.img", "init.rc", "y2v38rbroute")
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
                "changed_from_v39": [
                    name
                    for name, item in manifest["files"].items()
                    if item["changed_from_v39"]
                ],
                "route_guard_service": ROUTE_GUARD_SERVICE,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
