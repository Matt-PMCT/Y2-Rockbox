#!/usr/bin/env python3
"""Build V39 with a firmware-route HOME shield and direct USB storage handoff."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import shutil
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V38 = ROOT / "12_build_outputs" / "y2-v38-init-service-name-fix"
V39_SYSTEM = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v39-route-shield"
OUT = ROOT / "12_build_outputs" / "y2-v39-route-shield-usb"
ZIP = ROOT / "12_build_outputs" / "y2-v39-route-shield-usb.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v39-route-shield-usb.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-16T04:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 4, 0, 0)
CPIO_MTIME = 1784167200
PARTITION_SIZE = 16 * 1024 * 1024
USB_GUARD_SERVICE = "y2v39usbguard"

BOOT_TOOLS_PATH = ROOT / "00_tools" / "build_y2_v29_firmware_debug_root.py"
spec = importlib.util.spec_from_file_location("v29_boot_tools", BOOT_TOOLS_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot import {BOOT_TOOLS_PATH}")
boot_tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boot_tools)

FILES = [
    "MT6582_Android_scatter.txt",
    "preloader_eastaeon82_wet_kk.bin",
    "MBR",
    "EBR1",
    "EBR2",
    "lk.bin",
    "boot.img",
    "recovery.img",
    "secro.img",
    "logo.bin",
    "system.img",
    "cache.img",
    "userdata.img",
]

USB_GUARD_SCRIPT = r"""#!/system/bin/sh

LOG_ROOT="/data/local/tmp/Y2_V39_USB_GUARD"
LOG="$LOG_ROOT/events.txt"
STATE_FILE="/sys/class/android_usb/android0/state"
ROUTE_PROPERTY="y2.firmware.route"
USB_ACTIVITY="com.android.systemui/.usb.UsbStorageActivity"

mkdir -p "$LOG_ROOT"
chmod 0755 "$LOG_ROOT"

log_event() {
    echo "date=`date 2>/dev/null` uptime=`cat /proc/uptime 2>/dev/null` $*" >> "$LOG"
    chmod 0644 "$LOG"
}

LAST_STATE="unknown"
PROMPTED=0
log_event "guard=start route=`getprop $ROUTE_PROPERTY`"

while [ "`getprop $ROUTE_PROPERTY`" = "rockbox" ]; do
    STATE=`cat "$STATE_FILE" 2>/dev/null`
    if [ -z "$STATE" ]; then
        STATE="unknown"
    fi

    if [ "$STATE" = "CONFIGURED" -o "$STATE" = "CONNECTED" ]; then
        if [ "$PROMPTED" -eq 0 ]; then
            log_event "usb=$STATE action=start-usb-storage-activity"
            am start -n "$USB_ACTIVITY" >> "$LOG" 2>&1
            log_event "usb=$STATE action=start-result result=$?"
            PROMPTED=1
        fi
    else
        if [ "$LAST_STATE" = "CONFIGURED" -o "$LAST_STATE" = "CONNECTED" ]; then
            log_event "usb=$STATE action=connection-ended"
        fi
        PROMPTED=0
    fi

    LAST_STATE="$STATE"
    sleep 1
done

log_event "guard=exit route=`getprop $ROUTE_PROPERTY`"
exit 0
"""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def parse_mtk_ramdisk(ramdisk: bytes) -> tuple[bytes, bytes, str]:
    if len(ramdisk) < 512 or ramdisk[:4] != b"\x88\x16\x88\x58":
        raise RuntimeError("Ramdisk is missing the 512-byte MTK header")
    payload_size = struct.unpack_from("<I", ramdisk, 4)[0]
    payload = ramdisk[512 : 512 + payload_size]
    if len(payload) != payload_size or payload[:2] != b"\x1f\x8b":
        raise RuntimeError("MTK gzip payload is missing or truncated")
    label = ramdisk[8:40].split(b"\0", 1)[0].decode("ascii")
    return ramdisk[:512], gzip.decompress(payload), label


def upsert_cpio_entry(entries: list[dict], name: str, data: bytes, mode: int) -> None:
    existing = next((entry for entry in entries if entry["name"] == name), None)
    if existing is not None:
        existing["data"] = data
        existing["mode"] = mode
        existing["mtime"] = CPIO_MTIME
        return
    trailer_index = next(
        index for index, entry in enumerate(entries) if entry["name"] == "TRAILER!!!"
    )
    entries.insert(
        trailer_index,
        {
            "name": name,
            "ino": max(entry["ino"] for entry in entries) + 1,
            "mode": mode,
            "uid": 0,
            "gid": 0,
            "nlink": 1,
            "mtime": CPIO_MTIME,
            "data": data,
            "devmajor": 0,
            "devminor": 0,
            "rdevmajor": 0,
            "rdevminor": 0,
        },
    )


def early_route_block(route: str) -> str:
    return f"""

# Y2 V39: LK selected this init file. Publish that fixed route before HOME
# resolution so the Rockbox-owned black route shield cannot use stale state.
on early-init
    setprop y2.firmware.route {route}
"""


def usb_guard_block() -> str:
    return f"""

# Y2 V39: root-owned USB prompt handoff for the fixed Rockbox route.
service {USB_GUARD_SERVICE} /system/bin/sh /sbin/y2v39usbguard.sh
    class late_start
    user root
    group root shell log system sdcard_r sdcard_rw media_rw
    disabled
    oneshot
    seclabel u:r:init_shell:s0

on property:sys.boot_completed=1
    start {USB_GUARD_SERVICE}
"""


def patch_rc(entry: dict, route: str, add_usb_guard: bool = False) -> None:
    text = entry["data"].decode("utf-8")
    if "Y2 V39:" in text or "setprop y2.firmware.route" in text:
        raise RuntimeError(f"Refusing to apply V39 route block twice for {route}")
    text = text.rstrip() + "\n" + early_route_block(route).lstrip()
    if add_usb_guard:
        text = text.rstrip() + "\n" + usb_guard_block().lstrip()
    entry["data"] = text.encode("utf-8")
    entry["mtime"] = CPIO_MTIME


def patch_image(image_name: str, routes: list[tuple[str, str, bool]]) -> dict:
    path = OUT / image_name
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError(f"{image_name} CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}

    changed_entries = []
    for entry_name, route, add_usb_guard in routes:
        patch_rc(entry_map[entry_name], route, add_usb_guard)
        changed_entries.append(entry_name)
    if any(add_usb_guard for _, _, add_usb_guard in routes):
        upsert_cpio_entry(
            entries,
            "sbin/y2v39usbguard.sh",
            USB_GUARD_SCRIPT.encode("ascii"),
            0o100750,
        )
        changed_entries.append("sbin/y2v39usbguard.sh")

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError(f"{image_name} exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for entry_name, route, add_usb_guard in routes:
        rc = final_entries[entry_name]["data"]
        if rc.count(f"setprop y2.firmware.route {route}".encode("ascii")) != 1:
            raise RuntimeError(f"{image_name}:{entry_name} route did not verify")
        if add_usb_guard and USB_GUARD_SERVICE.encode("ascii") not in rc:
            raise RuntimeError(f"{image_name}:{entry_name} USB guard did not verify")

    if final_label != label or final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{image_name} container or kernel changed unexpectedly")
    return {
        "image": image_name,
        "mtk_label": label,
        "changed_cpio_entries": changed_entries,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "outer_name_unchanged": final_parts["name"] == parts["name"],
        "size": len(after),
    }


def copy_inputs() -> None:
    missing = [name for name in FILES if not (V38 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V38 inputs: " + ", ".join(missing))
    if not (V39_SYSTEM / "system.img").is_file():
        raise FileNotFoundError(f"Missing V39 system image: {V39_SYSTEM / 'system.img'}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = V39_SYSTEM / "system.img" if name == "system.img" else V38 / name
        shutil.copy2(source, OUT / name)


def write_reports(boot_patch: dict, recovery_patch: dict) -> dict:
    files = {}
    for name in FILES:
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": sha256(OUT / name),
            "v38_sha256": sha256(V38 / name),
            "changed_from_v38": (OUT / name).read_bytes() != (V38 / name).read_bytes(),
        }

    manifest = {
        "build": "y2-v39-route-shield-usb",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v38-init-service-name-fix",
        "physical_trigger": {
            "volume_down": "V38 launched Rockbox after briefly showing stock UI",
            "usb_attach": "stock task came forward before the USB storage activity",
            "usb_export": "MountService killed Rockbox because .rockbox files were open on exported storage",
        },
        "fixes": {
            "home_route_shield": (
                "High-priority black HOME activity dispatches only the route published "
                "by the init file already selected by LK"
            ),
            "early_route_property": (
                "normal, factory, and recovery init files publish stock, settings, and "
                "rockbox respectively during early-init"
            ),
            "usb_prompt": (
                "Rockbox recovery init runs a root USB guard that opens the non-exported "
                "SystemUI UsbStorageActivity on the first configured USB connection"
            ),
            "usb_return": (
                "Rockbox remains stopped while its storage is exported and is reasserted "
                "only after MEDIA_MOUNTED, scanner-finished, or UMS_DISCONNECTED"
            ),
        },
        "boot_image": boot_patch,
        "recovery_image": recovery_patch,
        "usb_guard_service": USB_GUARD_SERVICE,
        "files": files,
        "flash_scope_from_v38": "boot.img, recovery.img, and system.img differ; full ZIP supported",
        "selection_authority": "unchanged LK keypad matrix and selected init file",
    }
    (OUT / "y2-v39-route-shield-usb.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v38"]]
    lines = [
        "# Y2 V39 Route Shield and USB Handoff",
        "",
        "V38 proved the firmware-owned Volume Down route and launched Rockbox. V39",
        "keeps the stock HOME task from becoming visible and makes USB mass-storage",
        "handoff deterministic.",
        "",
        "## Changed from V38",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        "- LK, kernels, recovery container label, partition tables, userdata, and cache",
        "  are unchanged.",
        "- The Android APK adds a black high-priority HOME shield; it does not read keys.",
        "- Recovery init adds a root USB guard for the fixed Rockbox route.",
        "",
        "## Expected USB behavior",
        "",
        "The USB storage screen replaces Rockbox while storage is exported. Android must",
        "stop Rockbox because its runtime files are on that storage. After USB storage is",
        "turned off or disconnected and the volume remounts, Rockbox launches again.",
        "",
        "Use the complete V39 ZIP with Download Only. Never use Format All.",
        "",
    ]
    (OUT / "y2-v39-route-shield-usb.md").write_text(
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
    boot_patch = patch_image(
        "boot.img",
        [("init.rc", "stock", False), ("factory_init.rc", "settings", False)],
    )
    recovery_patch = patch_image(
        "recovery.img", [("init.rc", "rockbox", True)]
    )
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
                "changed_from_v38": [
                    name
                    for name, item in manifest["files"].items()
                    if item["changed_from_v38"]
                ],
                "usb_guard_service": USB_GUARD_SERVICE,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
