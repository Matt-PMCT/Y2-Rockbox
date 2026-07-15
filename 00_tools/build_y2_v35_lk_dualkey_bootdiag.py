#!/usr/bin/env python3
"""Build the Y2 V35 dual-key LK route and boot-diagnostics package.

V34 physically proved that LK can sample active-low keypad bit 0 and route a
held Volume Down key to stock fastboot. V35 keeps that route, adds active-low
bit 1 as a stock-recovery probe, and adds an init-level diagnostic collector
to the proven V33 root-ADB boot image. The Android system image remains stock.
"""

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
OUT = ROOT / "12_build_outputs" / "y2-v35-lk-dualkey-bootdiag"
ZIP = ROOT / "12_build_outputs" / "y2-v35-lk-dualkey-bootdiag.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v35-lk-dualkey-bootdiag.zip.sha256.txt"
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
PATCH_END = 0x1698
PATCH_ORIGINAL_HEX = (
    "204878441af06df91f48294678441af068f91d48294678441af063f9"
    "204607f080fb3128fad9"
)
PATCH_EXPECTED_HEX = (
    "41f20403c1f201031888c10702d5810702d508e0632200e002224cf2"
    "1443c8f2e3131a6038bd"
)
KEYPAD_MEM1 = 0x10011004
KEYPAD_VOLDOWN_BIT = 0
KEYPAD_VOLUP_BIT = 1
G_BOOT_MODE = 0x81E3C414
RECOVERY_BOOT = 2
FASTBOOT = 99

PATCH_SOURCE = f"""
    movw r3, #0x{KEYPAD_MEM1 & 0xffff:x}
    movt r3, #0x{KEYPAD_MEM1 >> 16:x}
    ldrh r0, [r3]
    lsls r1, r0, #31
    bpl volume_down
    lsls r1, r0, #30
    bpl volume_up
    b 0x{PATCH_END:x}
volume_down:
    movs r2, #{FASTBOOT}
    b write_mode
volume_up:
    movs r2, #{RECOVERY_BOOT}
write_mode:
    movw r3, #0x{G_BOOT_MODE & 0xffff:x}
    movt r3, #0x{G_BOOT_MODE >> 16:x}
    str r2, [r3]
    pop {{r3, r4, r5, pc}}
"""

INIT_DIAG_BLOCK = """

# Y2 V35 firmware boot diagnostics. Selection remains in LK; this service
# only records the normal boot.img route after Android has completed booting.
service y2v35diag /system/bin/sh /sbin/y2v35diag.sh
    class late_start
    user root
    group root shell log input system sdcard_r sdcard_rw media_rw
    disabled
    oneshot
    seclabel u:r:init_shell:s0

on property:sys.boot_completed=1
    start y2v35diag
"""

DIAG_SCRIPT = r"""#!/system/bin/sh

BUILD="y2-v35-lk-dualkey-bootdiag"
DATA_ROOT="/data/local/tmp/Y2_V35_DEBUG"
STAMP=`date +%Y%m%d-%H%M%S 2>/dev/null`
if [ -z "$STAMP" ]; then
    STAMP="boot"
fi
SESSION="$STAMP-$$"
OUT="$DATA_ROOT/$SESSION"

mkdir -p "$OUT"
chmod 0755 "$DATA_ROOT" "$OUT"

{
    echo "Y2 V35 firmware boot diagnostics"
    echo "build=$BUILD"
    echo "session=$SESSION"
    echo "collector_pid=$$"
    echo "route_interpretation=normal boot.img reached Android boot-complete"
    echo "lk_no_key_route=stock Android"
    echo "lk_volume_down_route=FASTBOOT (99)"
    echo "lk_volume_up_route=RECOVERY_BOOT (2)"
    echo "lk_both_volume_keys=Volume Down priority, FASTBOOT (99)"
    echo "diagnostic_scope=normal Android route only; LK fastboot/recovery do not run this service"
    echo "date=`date 2>/dev/null`"
    echo "uptime=`cat /proc/uptime 2>/dev/null`"
    echo "id=`id 2>/dev/null`"
    echo "selinux=`getenforce 2>/dev/null`"
    echo "ro.bootmode=`getprop ro.bootmode 2>/dev/null`"
    echo "sys.boot_completed=`getprop sys.boot_completed 2>/dev/null`"
    echo "sys.usb.config=`getprop sys.usb.config 2>/dev/null`"
    echo "sys.usb.state=`getprop sys.usb.state 2>/dev/null`"
} > "$OUT/00-summary.txt" 2>&1

cat /proc/cmdline > "$OUT/01-proc-cmdline.txt" 2>&1
cat /proc/bootprof > "$OUT/02-bootprof.txt" 2>&1
getprop > "$OUT/03-getprop.txt" 2>&1
cat /proc/dumchar_info > "$OUT/04-dumchar-info.txt" 2>&1
cat /proc/partitions > "$OUT/05-proc-partitions.txt" 2>&1
cat /proc/lk_env > "$OUT/06-lk-env.txt" 2>&1
cat /proc/bus/input/devices > "$OUT/07-input-devices.txt" 2>&1
getevent -lp > "$OUT/08-getevent-lp.txt" 2>&1
mount > "$OUT/09-mounts.txt" 2>&1
df > "$OUT/10-df.txt" 2>&1
ps > "$OUT/11-processes.txt" 2>&1
pm list packages -f > "$OUT/12-packages.txt" 2>&1

{
    echo "--- android0 identity ---"
    for FILE in idVendor idProduct functions enable state; do
        echo "$FILE=`cat /sys/class/android_usb/android0/$FILE 2>/dev/null`"
    done
    echo "--- storage roots ---"
    ls -la /storage /mnt/sdcard /data/media 2>&1
    echo "--- block aliases ---"
    ls -la /dev/block /dev 2>&1
} > "$OUT/13-usb-storage-block.txt" 2>&1

{
    echo "--- boot and power properties ---"
    getprop | grep -Ei 'boot|usb|adb|power|recovery|factory|product|hardware'
    echo "--- boot-relevant sysfs files ---"
    find /sys -maxdepth 6 -type f 2>/dev/null | grep -Ei 'boot_reason|boot_mode|keypad|kpd|wakeup|powerkey'
} > "$OUT/14-boot-power-clues.txt" 2>&1

dmesg > "$OUT/15-dmesg.txt" 2>&1
logcat -d -v threadtime > "$OUT/16-logcat.txt" 2>&1

{
    echo "--- last_kmsg ---"
    cat /proc/last_kmsg 2>&1
    echo "--- apanic_console ---"
    cat /proc/apanic_console 2>&1
    echo "--- apanic_threads ---"
    cat /proc/apanic_threads 2>&1
    echo "--- data/dontpanic ---"
    ls -la /data/dontpanic 2>&1
} > "$OUT/17-previous-boot-crash.txt" 2>&1

{
    echo "--- root marker and payload package checks ---"
    id
    getenforce
    pm list packages -f | grep -Ei 'rockbox|y2|probe|innioasis|launcher'
    find /system/app /system/priv-app /data/app -maxdepth 3 -type f 2>/dev/null | grep -Ei 'rockbox|y2|probe|launcher'
    echo "--- existing Y2/Rockbox marker-like files ---"
    find /data/local/tmp /data/media /storage -maxdepth 7 -type f 2>/dev/null | grep -Ei 'y2|rockbox|boot|marker|debug|diag'
} > "$OUT/18-payload-marker-audit.txt" 2>&1

chmod 0644 "$OUT"/*.txt
cp "$OUT/00-summary.txt" "$DATA_ROOT/y2_v35_summary_latest.txt"
chmod 0644 "$DATA_ROOT/y2_v35_summary_latest.txt"

copy_to_shared_storage() {
    TARGET="$1"
    if mount | grep " $TARGET " >/dev/null 2>&1; then
        SHARED="$TARGET/Y2_V35_DEBUG/$SESSION"
        mkdir -p "$SHARED"
        cp "$OUT"/*.txt "$SHARED/"
        cp "$OUT/00-summary.txt" "$TARGET/y2_v35_normal_android_boot_marker.txt"
        chmod 0644 "$SHARED"/*.txt "$TARGET/y2_v35_normal_android_boot_marker.txt"
        echo "shared_copy=$SHARED" >> "$OUT/00-summary.txt"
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
    if not (V33 / "boot.img").exists():
        raise FileNotFoundError("Build V33 before V35; its root-ADB boot.img is required")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = V33 / name if name == "boot.img" else STOCK / name
        shutil.copy2(source, OUT / name)


def patch_lk() -> dict:
    lk = OUT / "lk.bin"
    data = bytearray(lk.read_bytes())
    expected = bytes.fromhex(PATCH_ORIGINAL_HEX)
    actual = bytes(data[PATCH_OFFSET:PATCH_END])
    if actual != expected:
        raise RuntimeError(
            f"LK preimage mismatch at 0x{PATCH_OFFSET:x}: "
            f"expected {expected.hex()}, got {actual.hex()}"
        )
    patched = assemble_thumb(PATCH_SOURCE, PATCH_OFFSET)
    if len(patched) != PATCH_END - PATCH_OFFSET:
        raise RuntimeError(f"V35 LK patch must be exactly 38 bytes, got {len(patched)}")
    if patched != bytes.fromhex(PATCH_EXPECTED_HEX):
        raise RuntimeError(f"Unexpected assembled bytes: {patched.hex()}")
    data[PATCH_OFFSET:PATCH_END] = patched
    lk.write_bytes(data)
    return {
        "file": "lk.bin",
        "offset": f"0x{PATCH_OFFSET:x}",
        "end": f"0x{PATCH_END:x}",
        "length": len(patched),
        "original_hex": expected.hex(),
        "patched_hex": patched.hex(),
        "patched_disassembly": disassemble_thumb(patched, PATCH_OFFSET),
        "keypad_register": f"0x{KEYPAD_MEM1:x}",
        "pressed_polarity": "active low",
        "g_boot_mode_address": f"0x{G_BOOT_MODE:x}",
        "routes": {
            "no_key": "branch to stock charging detection at 0x1698; normal stock boot",
            "volume_down": "set g_boot_mode=99 (FASTBOOT) and return",
            "volume_up": "set g_boot_mode=2 (RECOVERY_BOOT) and return",
            "both": "Volume Down has priority; set g_boot_mode=99 (FASTBOOT)",
        },
        "removed_behavior": "three diagnostic printf calls and the stock keyless 50 ms wait",
        "code_cave": "none",
    }


def new_cpio_entry(entries: list[dict], name: str, data: bytes, mode: int) -> dict:
    if any(entry["name"] == name for entry in entries):
        raise RuntimeError(f"Ramdisk entry already exists: {name}")
    trailer_index = next(i for i, entry in enumerate(entries) if entry["name"] == "TRAILER!!!")
    entry = {
        "name": name,
        "ino": max(item["ino"] for item in entries) + 1,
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
    }
    entries.insert(trailer_index, entry)
    return entry


def patch_boot_diagnostics() -> dict:
    boot = OUT / "boot.img"
    original = boot.read_bytes()
    parts = boot_tools.parse_boot_image(original)
    mtk_header, cpio = boot_tools.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)

    init_entry = next((entry for entry in entries if entry["name"] == "init.rc"), None)
    if init_entry is None:
        raise RuntimeError("init.rc not found in V33 boot ramdisk")
    init_before = init_entry["data"].decode("utf-8")
    if "service y2v35diag" in init_before:
        raise RuntimeError("V35 diagnostic service unexpectedly already exists")
    init_after = init_before.rstrip() + "\n" + INIT_DIAG_BLOCK.lstrip()
    init_entry["data"] = init_after.encode("utf-8")

    script_entry = new_cpio_entry(
        entries,
        "sbin/y2v35diag.sh",
        DIAG_SCRIPT.encode("ascii"),
        0o100750,
    )
    patched_cpio = boot_tools.build_cpio_newc(entries)
    new_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    boot.write_bytes(boot_tools.build_boot_image(parts, new_ramdisk))
    return {
        "file": "boot.img",
        "base": str((V33 / "boot.img").relative_to(ROOT)),
        "page_size": parts["page_size"],
        "old_ramdisk_size": parts["ramdisk_size"],
        "new_ramdisk_size": len(new_ramdisk),
        "init_service": "y2v35diag",
        "init_trigger": "sys.boot_completed=1",
        "init_service_domain": "u:r:init_shell:s0",
        "script": script_entry["name"],
        "script_mode": oct(script_entry["mode"]),
        "script_sha256": hashlib.sha256(script_entry["data"]).hexdigest(),
        "persistent_output": "/data/local/tmp/Y2_V35_DEBUG/<session>/*.txt",
        "shared_output": "/storage/sdcard{0,1}/Y2_V35_DEBUG/<session>/*.txt",
        "shared_marker": "/storage/sdcard{0,1}/y2_v35_normal_android_boot_marker.txt",
        "scope": "normal Android boot.img route; no Android launcher or APK changes",
    }


def write_reports(lk_patch: dict, boot_patch: dict) -> dict:
    files = {}
    for name in FILES:
        output = OUT / name
        stock = STOCK / name
        output_hash = sha256(output)
        stock_hash = sha256(stock)
        files[name] = {
            "size": output.stat().st_size,
            "sha256": output_hash,
            "stock_sha256": stock_hash,
            "changed_from_stock": output_hash != stock_hash,
            "source": "v33_root_adb_then_v35_diag" if name == "boot.img" else "stock",
        }

    manifest = {
        "build": "y2-v35-lk-dualkey-bootdiag",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "source_v33_boot": str((V33 / "boot.img").relative_to(ROOT)),
        "flash_scope": "Download Only; UBOOT/lk.bin and BOOTIMG only",
        "files": files,
        "lk_patch": lk_patch,
        "boot_diagnostics": boot_patch,
        "test_contract": {
            "no_button": "stock Android; root ADB and V35 text diagnostics should appear",
            "volume_down": "stock fastboot; USB VID_0BB4&PID_0C01",
            "volume_up": "stock recovery image; recovery UI/result is the new V35 question",
            "both_volume_keys": "fastboot because Volume Down is tested first",
        },
        "not_yet_implemented": [
            "Rockbox payload selected directly by LK",
            "Boot Settings payload selected directly by LK",
            "APT32F front-panel Centre/Menu key reads in LK",
            "saved default or user-configurable mappings",
        ],
        "safety": [
            "Stock preloader is unchanged.",
            "Stock recovery and stock Android system images are unchanged.",
            "No LK code cave or LK image-size change is used.",
            "Do not use Format All or the Innioasis full-restore XML for this probe.",
            "Flash only UBOOT/lk.bin and BOOTIMG using Download Only.",
        ],
    }
    (OUT / "y2-v35-lk-dualkey-bootdiag.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_stock"]]
    lines = [
        "# Y2 V35 LK Dual-Key Route and Boot Diagnostics",
        "",
        "## Flash Scope",
        "",
        "- Use SP Flash Tool `Download Only`.",
        "- Select only `UBOOT`/`lk.bin` and `BOOTIMG`.",
        "- Never use `Format All` for this build.",
        f"- Files changed from stock: `{', '.join(changed)}`.",
        "- Preloader, recovery, system, cache, and userdata remain stock in the package.",
        "",
        "## Route Map",
        "",
        "| Held before power | LK result | Expected physical result |",
        "| --- | --- | --- |",
        "| No volume key | normal path | stock Android, root ADB, V35 debug text files |",
        "| Volume Down | `g_boot_mode=99` | stock fastboot, USB `0BB4:0C01` |",
        "| Volume Up | `g_boot_mode=2` | stock recovery route |",
        "| Both volume keys | Volume Down priority | stock fastboot |",
        "",
        "## LK Patch",
        "",
        f"- Range: `{lk_patch['offset']}..{lk_patch['end']}` ({lk_patch['length']} bytes).",
        f"- Keypad register: `{lk_patch['keypad_register']}`.",
        f"- Global boot-mode address: `{lk_patch['g_boot_mode_address']}`.",
        "- Code cave: none.",
        "- Removed stock behavior: three diagnostic print calls and a keyless 50 ms wait.",
        "",
        "```asm",
        *lk_patch["patched_disassembly"],
        "```",
        "",
        "## Boot Diagnostics",
        "",
        "The V33 root-ADB boot ramdisk now starts `y2v35diag` after Android sets `sys.boot_completed=1`.",
        "It does not alter the launcher or install an APK.",
        "",
        f"- Persistent output: `{boot_patch['persistent_output']}`.",
        f"- Shared-storage output: `{boot_patch['shared_output']}`.",
        f"- Shared marker: `{boot_patch['shared_marker']}`.",
        "- Fastboot and recovery do not run this normal-boot service.",
        "",
        "## Test Order",
        "",
        "1. Cold boot with no volume key; confirm stock UI and root ADB.",
        "2. Connect USB storage only after boot completes; copy the V35 marker and debug folder.",
        "3. Cold boot holding Volume Up; record exactly what appears.",
        "4. Leave the proven Volume Down fastboot route for a final regression check.",
        "",
        "## Current Boundary",
        "",
        "This build proves three early outcomes, but it does not yet assign those outcomes to Rockbox and Boot Settings. The real payload integration follows after the Volume Up route is physically confirmed.",
        "",
        "## File Hashes",
        "",
    ]
    for name, item in files.items():
        lines.append(
            f"- `{name}`: sha256 `{item['sha256']}`; "
            f"changed_from_stock `{str(item['changed_from_stock']).lower()}`"
        )
    lines.append("")
    (OUT / "y2-v35-lk-dualkey-bootdiag.md").write_text(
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
    lk_patch = patch_lk()
    boot_patch = patch_boot_diagnostics()
    manifest = write_reports(lk_patch, boot_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(json.dumps({
        "output_dir": str(OUT.relative_to(ROOT)),
        "zip": str(ZIP.relative_to(ROOT)),
        "zip_sha256": zip_hash,
        "changed_files": [
            name for name, item in manifest["files"].items()
            if item["changed_from_stock"]
        ],
        "routes": lk_patch["routes"],
        "diagnostics": boot_patch,
    }, indent=2))


if __name__ == "__main__":
    main()
