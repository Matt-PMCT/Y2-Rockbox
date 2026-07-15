#!/usr/bin/env python3
"""Build the Y2 V36 firmware-owned stock/Rockbox/settings route package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from keystone.keystone import KS_ARCH_ARM, KS_MODE_THUMB, Ks


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V33 = ROOT / "12_build_outputs" / "y2-v33-adbd-privdrop-bypass"
V36_SYSTEM = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v36-firmware-route"
OUT = ROOT / "12_build_outputs" / "y2-v36-firmware-routes"
ZIP = ROOT / "12_build_outputs" / "y2-v36-firmware-routes.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v36-firmware-routes.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-15T00:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 15, 0, 0, 0)
CPIO_MTIME = 1784073600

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

PATCH_OFFSET = 0x1672
PATCH_END = 0x16A2
PATCH_ORIGINAL_HEX = (
    "204878441af06df91f48294678441af068f91d48294678441af063f9"
    "204607f080fb3128fad915f06ef900281cd11748"
)
PATCH_EXPECTED_HEX = (
    "41f20403c1f20103188810f0030003280bd0d0f103025200002808bf"
    "63224cf21443c8f2e3131a6038bd15f06cf938bd"
)
KEYPAD_MEM1 = 0x10011004
G_BOOT_MODE = 0x81E3C414
RECOVERY_BOOT = 2
FACTORY_BOOT = 4
FASTBOOT = 99

PATCH_SOURCE = f"""
    movw r3, #0x{KEYPAD_MEM1 & 0xffff:x}
    movt r3, #0x{KEYPAD_MEM1 >> 16:x}
    ldrh r0, [r3]
    ands r0, r0, #3
    cmp r0, #3
    beq normal
    rsbs r2, r0, #3
    lsls r2, r2, #1
    cmp r0, #0
    it eq
    moveq r2, #{FASTBOOT}
    movw r3, #0x{G_BOOT_MODE & 0xffff:x}
    movt r3, #0x{G_BOOT_MODE >> 16:x}
    str r2, [r3]
    pop {{r3, r4, r5, pc}}
normal:
    bl 0x16978
    pop {{r3, r4, r5, pc}}
"""

ROUTE_SCRIPT = r"""#!/system/bin/sh

BUILD="y2-v36-firmware-routes"
ROUTE="$1"
ACTION="org.rockbox.y2.FIRMWARE_ROUTE"
DATA_ROOT="/data/local/tmp/Y2_V36_DEBUG"
STAMP=`date +%Y%m%d-%H%M%S 2>/dev/null`
if [ -z "$STAMP" ]; then
    STAMP="boot"
fi
SESSION="$STAMP-$ROUTE-$$"
OUT="$DATA_ROOT/$SESSION"

mkdir -p "$OUT"
chmod 0755 "$DATA_ROOT" "$OUT"
setprop y2.firmware.route "$ROUTE"

{
    echo "Y2 V36 firmware-owned route"
    echo "build=$BUILD"
    echo "route=$ROUTE"
    echo "session=$SESSION"
    echo "selection_owner=LK keypad matrix plus selected boot ramdisk"
    echo "android_button_detection=disabled"
    echo "no_key=stock via normal boot.img init.rc"
    echo "volume_down=rockbox via RECOVERY_BOOT and recovery.img init.rc"
    echo "volume_up=settings via FACTORY_BOOT and boot.img factory_init.rc"
    echo "both_volume_keys=fastboot safety route"
    echo "date=`date 2>/dev/null`"
    echo "uptime=`cat /proc/uptime 2>/dev/null`"
    echo "id=`id 2>/dev/null`"
    echo "selinux=`getenforce 2>/dev/null`"
    echo "ro.bootmode=`getprop ro.bootmode 2>/dev/null`"
    echo "ro.factorytest=`getprop ro.factorytest 2>/dev/null`"
    echo "sys.boot_completed=`getprop sys.boot_completed 2>/dev/null`"
    echo "sys.usb.config=`getprop sys.usb.config 2>/dev/null`"
} > "$OUT/00-summary.txt" 2>&1

cat /proc/cmdline > "$OUT/01-proc-cmdline.txt" 2>&1
getprop > "$OUT/02-getprop.txt" 2>&1
cat /proc/bootprof > "$OUT/03-bootprof.txt" 2>&1
cat /proc/lk_env > "$OUT/04-lk-env.txt" 2>&1
pm path org.rockbox > "$OUT/05-rockbox-package.txt" 2>&1

ATTEMPT=0
while [ "$ATTEMPT" -lt 20 ]; do
    if pm path org.rockbox 2>/dev/null | grep '^package:' >/dev/null 2>&1; then
        break
    fi
    ATTEMPT=`expr "$ATTEMPT" + 1`
    sleep 1
done

{
    echo "attempt=$ATTEMPT"
    echo "command=am broadcast -a $ACTION --es route $ROUTE"
    am broadcast -a "$ACTION" --es route "$ROUTE"
    echo "result=$?"
} > "$OUT/06-route-dispatch.txt" 2>&1

sleep 4
dumpsys activity activities > "$OUT/07-activities.txt" 2>&1
dumpsys package org.rockbox > "$OUT/08-rockbox-package-state.txt" 2>&1
logcat -d -v threadtime > "$OUT/09-logcat.txt" 2>&1
dmesg > "$OUT/10-dmesg.txt" 2>&1

chmod 0644 "$OUT"/*.txt
cp "$OUT/00-summary.txt" "$DATA_ROOT/y2_v36_${ROUTE}_latest.txt"
chmod 0644 "$DATA_ROOT/y2_v36_${ROUTE}_latest.txt"

copy_to_shared_storage() {
    TARGET="$1"
    if mount | grep " $TARGET " >/dev/null 2>&1; then
        SHARED="$TARGET/Y2_V36_DEBUG/$SESSION"
        mkdir -p "$SHARED"
        cp "$OUT"/*.txt "$SHARED/"
        cp "$OUT/00-summary.txt" "$TARGET/y2_v36_${ROUTE}_boot_marker.txt"
        chmod 0644 "$SHARED"/*.txt "$TARGET/y2_v36_${ROUTE}_boot_marker.txt"
    fi
}

copy_to_shared_storage /storage/sdcard0
copy_to_shared_storage /storage/sdcard1
sync
exit 0
"""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def assemble_thumb(source: str, address: int) -> bytes:
    assembler = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    encoding, _ = assembler.asm(source, addr=address)
    return bytes(encoding)


def disassemble_thumb(blob: bytes, address: int) -> list[str]:
    disassembler = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    return [
        f"0x{insn.address:x}: {insn.bytes.hex()}  {insn.mnemonic} {insn.op_str}".rstrip()
        for insn in disassembler.disasm(blob, address)
    ]


def copy_inputs() -> None:
    required = [V33 / "boot.img", V36_SYSTEM / "system.img"]
    for path in required:
        if not path.exists():
            raise FileNotFoundError(f"Missing V36 input: {path}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        if name in {"lk.bin", "boot.img", "recovery.img"}:
            continue
        source = V36_SYSTEM / name if name == "system.img" else STOCK / name
        shutil.copy2(source, OUT / name)
    shutil.copy2(STOCK / "lk.bin", OUT / "lk.bin")


def patch_lk() -> dict:
    path = OUT / "lk.bin"
    data = bytearray(path.read_bytes())
    expected = bytes.fromhex(PATCH_ORIGINAL_HEX)
    actual = bytes(data[PATCH_OFFSET:PATCH_END])
    if actual != expected:
        raise RuntimeError(
            f"LK preimage mismatch at 0x{PATCH_OFFSET:x}: "
            f"expected {expected.hex()}, got {actual.hex()}"
        )
    patched = assemble_thumb(PATCH_SOURCE, PATCH_OFFSET)
    if len(patched) != PATCH_END - PATCH_OFFSET:
        raise RuntimeError(f"V36 LK patch must be 48 bytes, got {len(patched)}")
    if patched != bytes.fromhex(PATCH_EXPECTED_HEX):
        raise RuntimeError(f"Unexpected V36 LK bytes: {patched.hex()}")
    data[PATCH_OFFSET:PATCH_END] = patched
    path.write_bytes(data)
    return {
        "offset": f"0x{PATCH_OFFSET:x}",
        "end": f"0x{PATCH_END:x}",
        "length": len(patched),
        "original_hex": expected.hex(),
        "patched_hex": patched.hex(),
        "disassembly": disassemble_thumb(patched, PATCH_OFFSET),
        "keypad_register": f"0x{KEYPAD_MEM1:x}",
        "g_boot_mode_address": f"0x{G_BOOT_MODE:x}",
        "routes": {
            "no_key_matrix_3": "stock charging detection then normal boot.img",
            "volume_down_matrix_2": "g_boot_mode=2 RECOVERY_BOOT",
            "volume_up_matrix_1": "g_boot_mode=4 FACTORY_BOOT",
            "both_matrix_0": "g_boot_mode=99 FASTBOOT",
        },
        "code_cave": "none",
    }


def route_init_block(service: str, route: str) -> str:
    return f"""

# Y2 V36: LK and the selected ramdisk already own the route. This service
# dispatches that fixed route after Android has completed booting.
service {service} /system/bin/sh /sbin/y2v36route.sh {route}
    class late_start
    user root
    group root shell log input system sdcard_r sdcard_rw media_rw
    disabled
    oneshot
    seclabel u:r:init_shell:s0

on property:sys.boot_completed=1
    start {service}
"""


def upsert_cpio_entry(entries: list[dict], name: str, data: bytes, mode: int) -> None:
    existing = next((entry for entry in entries if entry["name"] == name), None)
    if existing is not None:
        existing["data"] = data
        existing["mode"] = mode
        existing["mtime"] = CPIO_MTIME
        return
    trailer_index = next(i for i, entry in enumerate(entries) if entry["name"] == "TRAILER!!!")
    entries.insert(trailer_index, {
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
    })


def build_route_image(destination: Path, primary_route: str, factory_settings: bool) -> dict:
    source = V33 / "boot.img"
    parts = boot_tools.parse_boot_image(source.read_bytes())
    mtk_header, cpio = boot_tools.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)

    init_entry = next(entry for entry in entries if entry["name"] == "init.rc")
    normal_init = init_entry["data"].decode("utf-8")
    service = f"y2v36{primary_route}route"
    init_entry["data"] = (
        normal_init.rstrip() + "\n" + route_init_block(service, primary_route).lstrip()
    ).encode("utf-8")

    factory_details = None
    if factory_settings:
        factory_entry = next(entry for entry in entries if entry["name"] == "factory_init.rc")
        factory_project = next(
            entry for entry in entries if entry["name"] == "factory_init.project.rc"
        )
        normal_project = next(entry for entry in entries if entry["name"] == "init.project.rc")
        factory_entry["data"] = (
            normal_init.rstrip()
            + "\n"
            + route_init_block("y2v36settingsroute", "settings").lstrip()
        ).encode("utf-8")
        factory_project["data"] = normal_project["data"]
        factory_details = {
            "factory_init_source": "full normal init.rc plus fixed settings route",
            "factory_project_source": "init.project.rc",
        }

    upsert_cpio_entry(
        entries,
        "sbin/y2v36route.sh",
        ROUTE_SCRIPT.encode("ascii"),
        0o100750,
    )
    patched_cpio = boot_tools.build_cpio_newc(entries)
    ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    destination.write_bytes(boot_tools.build_boot_image(parts, ramdisk))
    return {
        "file": destination.name,
        "base": str(source.relative_to(ROOT)),
        "primary_route": primary_route,
        "primary_init": "init.rc",
        "factory_settings": factory_settings,
        "factory_details": factory_details,
        "old_ramdisk_size": parts["ramdisk_size"],
        "new_ramdisk_size": len(ramdisk),
        "route_script_sha256": hashlib.sha256(ROUTE_SCRIPT.encode("ascii")).hexdigest(),
        "debug_root": "/data/local/tmp/Y2_V36_DEBUG",
        "shared_markers": "/storage/sdcard{0,1}/y2_v36_<route>_boot_marker.txt",
    }


def write_reports(lk_patch: dict, boot_patch: dict, recovery_patch: dict) -> dict:
    files = {}
    for name in FILES:
        output = OUT / name
        stock = STOCK / name
        output_hash = sha256(output)
        stock_hash = sha256(stock)
        source = "stock"
        if name == "lk.bin":
            source = "stock plus V36 in-place route patch"
        elif name in {"boot.img", "recovery.img"}:
            source = "V33 root-ADB boot image plus V36 route ramdisk"
        elif name == "system.img":
            source = "V29 Rockbox system plus V36 firmware-route APK"
        files[name] = {
            "size": output.stat().st_size,
            "sha256": output_hash,
            "stock_sha256": stock_hash,
            "changed_from_stock": output_hash != stock_hash,
            "source": source,
        }

    manifest = {
        "build": "y2-v36-firmware-routes",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "selection_owner": "LK keypad read at power-on",
        "execution_handoff": "LK boot mode -> boot/recovery image -> fixed init route -> Android-hosted payload",
        "files": files,
        "lk_patch": lk_patch,
        "boot_image": boot_patch,
        "recovery_image": recovery_patch,
        "test_contract": {
            "no_button": "normal boot.img init.rc -> stock Y2 UI",
            "volume_down": "RECOVERY_BOOT loads recovery.img -> Rockbox",
            "volume_up": "FACTORY_BOOT loads boot.img factory_init.rc -> Boot Settings",
            "both_volume_keys": "stock LK fastboot safety route",
        },
        "android_selector_removed": [
            "Rockbox Y2BootReceiver BOOT_COMPLETED route is disabled",
            "Y2BootKeyCaptureActivity is no longer a HOME activity",
            "no Android component reads held power-on buttons",
        ],
        "known_boundary": (
            "V36 uses fixed mappings. Boot Settings persistence is not yet consumed by LK, "
            "and the front APT32F buttons are not yet sampled before Android."
        ),
        "flash_scope": "SP Flash Tool Download Only: UBOOT, BOOTIMG, RECOVERY, ANDROID",
        "safety": [
            "Preloader and partition tables remain stock.",
            "Both volume keys retain the physical fastboot escape route.",
            "The official full stock restore package remains the recovery path.",
            "Never use Format All for V36.",
        ],
    }
    (OUT / "y2-v36-firmware-routes.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_stock"]]
    lines = [
        "# Y2 V36 Firmware-Owned Routes",
        "",
        "## Route Map",
        "",
        "| Held before power | LK mode | Selected payload |",
        "| --- | --- | --- |",
        "| No volume key | normal | stock Y2 UI |",
        "| Volume Down | `RECOVERY_BOOT=2` | Android-hosted Rockbox from `recovery.img` |",
        "| Volume Up | `FACTORY_BOOT=4` | Boot Settings from `factory_init.rc` |",
        "| Both volume keys | `FASTBOOT=99` | stock LK fastboot safety route |",
        "",
        "The button decision is made in LK. Android does not read a power-on key or choose a default route.",
        "",
        "## Flash Scope",
        "",
        "Use SP Flash Tool `Download Only` and select exactly:",
        "",
        "- `UBOOT` / `lk.bin`",
        "- `BOOTIMG` / `boot.img`",
        "- `RECOVERY` / `recovery.img`",
        "- `ANDROID` / `system.img`",
        "",
        "Never use `Format All`. Preloader, MBR/EBR, secro, logo, cache, and userdata are unchanged.",
        "",
        "## Changed Files",
        "",
        f"`{', '.join(changed)}`",
        "",
        "## Payload Handoff",
        "",
        "```text",
        "LK matrix read -> g_boot_mode -> selected boot image/init file",
        "               -> fixed V36 route broadcast -> selected Android-hosted UI",
        "```",
        "",
        "The V29 `BOOT_COMPLETED` selector is disabled and Rockbox is no longer registered as a HOME activity. The only V36 route broadcast comes from the init file selected by LK.",
        "",
        "## Diagnostics",
        "",
        "Each Android route writes route-specific evidence to:",
        "",
        "- `/data/local/tmp/Y2_V36_DEBUG/<session>/`",
        "- `/storage/sdcard0/Y2_V36_DEBUG/<session>/` when mounted",
        "- `/storage/sdcard1/Y2_V36_DEBUG/<session>/` when mounted",
        "- `y2_v36_<route>_boot_marker.txt` at each mounted storage root",
        "",
        "## Current Boundary",
        "",
        "V36 proves fixed firmware-owned payload routing. The existing Boot Settings screen can be reached, but its saved mappings are not yet read by LK. Front-wheel buttons remain behind the APT32F I2C controller and are not part of this build.",
        "",
        "## LK Patch",
        "",
        f"Range: `{lk_patch['offset']}..{lk_patch['end']}` ({lk_patch['length']} bytes), code cave: none.",
        "",
        "```asm",
        *lk_patch["disassembly"],
        "```",
        "",
        "## File Hashes",
        "",
    ]
    for name, item in files.items():
        lines.append(
            f"- `{name}`: `{item['sha256']}`; changed_from_stock "
            f"`{str(item['changed_from_stock']).lower()}`"
        )
    lines.append("")
    (OUT / "y2-v36-firmware-routes.md").write_text("\n".join(lines), encoding="utf-8")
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
    lk_patch = patch_lk()
    boot_patch = build_route_image(OUT / "boot.img", "stock", factory_settings=True)
    recovery_patch = build_route_image(
        OUT / "recovery.img", "rockbox", factory_settings=False
    )
    manifest = write_reports(lk_patch, boot_patch, recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(json.dumps({
        "output_dir": str(OUT.relative_to(ROOT)),
        "zip": str(ZIP.relative_to(ROOT)),
        "zip_sha256": zip_hash,
        "changed_files": [
            name for name, item in manifest["files"].items() if item["changed_from_stock"]
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
