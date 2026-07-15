#!/usr/bin/env python3
"""Build the Y2 V34 LK held-Volume-Down fastboot-routing probe.

V33 supplies the root-ADB boot image. V34 additionally replaces three
diagnostic LK print calls with an in-place 28-byte Thumb sequence that reads
MT6582 keypad matrix slot 0. A held Volume Down sets g_boot_mode to FASTBOOT;
an unheld key rejoins the untouched 50 ms wait and charging/normal-boot flow.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB
from keystone.keystone import KS_ARCH_ARM, KS_MODE_THUMB, Ks


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V33 = ROOT / "12_build_outputs" / "y2-v33-adbd-privdrop-bypass"
OUT = ROOT / "12_build_outputs" / "y2-v34-lk-voldown-fastboot-probe"
ZIP = ROOT / "12_build_outputs" / "y2-v34-lk-voldown-fastboot-probe.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v34-lk-voldown-fastboot-probe.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-15T00:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 15, 0, 0, 0)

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
PATCH_END = 0x168E
PATCH_ORIGINAL_HEX = (
    "204878441af06df91f48294678441af068f91d48294678441af063f9"
)
KEYPAD_MEM1 = 0x10011004
KEYPAD_VOLDOWN_BIT = 0
G_BOOT_MODE = 0x81E3C414
FASTBOOT = 99

PATCH_SOURCE = f"""
    movw r3, #0x{KEYPAD_MEM1 & 0xffff:x}
    movt r3, #0x{KEYPAD_MEM1 >> 16:x}
    ldrh r0, [r3]
    lsls r0, r0, #31
    bmi 0x{PATCH_END:x}
    movs r2, #{FASTBOOT}
    movw r3, #0x{G_BOOT_MODE & 0xffff:x}
    movt r3, #0x{G_BOOT_MODE >> 16:x}
    str r2, [r3]
    pop {{r3, r4, r5, pc}}
"""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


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
        raise FileNotFoundError("Build V33 before V34; its root-ADB boot.img is required")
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
        raise RuntimeError(f"V34 patch must be exactly 28 bytes, got {len(patched)}")
    expected_patch = bytes.fromhex(
        "41f20403c1f201031888c00706d463224cf21443c8f2e3131a6038bd"
    )
    if patched != expected_patch:
        raise RuntimeError(f"Unexpected assembled bytes: {patched.hex()}")
    data[PATCH_OFFSET:PATCH_END] = patched
    lk.write_bytes(data)
    if lk.read_bytes()[PATCH_OFFSET:PATCH_END] != patched:
        raise RuntimeError("Post-write LK patch verification failed")
    return {
        "file": "lk.bin",
        "offset": f"0x{PATCH_OFFSET:x}",
        "end": f"0x{PATCH_END:x}",
        "length": len(patched),
        "original_hex": expected.hex(),
        "patched_hex": patched.hex(),
        "patched_disassembly": disassemble_thumb(patched, PATCH_OFFSET),
        "keypad_register": f"0x{KEYPAD_MEM1:x}",
        "keypad_slot": KEYPAD_VOLDOWN_BIT,
        "keypad_slot_mapping": "slot 0 = Linux KEY_VOLUMEDOWN (114)",
        "pressed_polarity": "active low",
        "g_boot_mode_address": f"0x{G_BOOT_MODE:x}",
        "selected_boot_mode": FASTBOOT,
        "selected_boot_mode_name": "FASTBOOT",
        "no_key_path": "branch to stock 50 ms wait at 0x168e, then stock charging/normal boot",
        "held_key_path": "set g_boot_mode=99 and return from boot_mode_select",
        "removed_behavior": "three diagnostic printf calls only",
        "code_cave": "none",
    }


def write_reports(patch: dict) -> dict:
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
            "source": "v33_root_adb" if name == "boot.img" else "stock",
        }
    manifest = {
        "build": "y2-v34-lk-voldown-fastboot-probe",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "source_v33_boot": str((V33 / "boot.img").relative_to(ROOT)),
        "flash_scope": "Download Only; UBOOT/lk.bin and BOOTIMG only",
        "files": files,
        "patch": patch,
        "test_contract": {
            "no_button": "normal V33 boot; root ADB should return",
            "volume_down_held_before_power": (
                "LK fastboot route; Windows should enumerate USB VID_0BB4&PID_0C01"
            ),
            "other_buttons": "not part of V34; should follow the no-button path",
        },
        "safety": [
            "Stock preloader is unchanged.",
            "No code cave or image-size change is used.",
            "The no-key charging and normal-boot code remains byte-for-byte stock.",
            "Do not use Format All or the Innioasis full-restore XML for this probe.",
            "Flash only UBOOT/lk.bin and BOOTIMG using Download Only.",
        ],
    }
    (OUT / "y2-v34-lk-voldown-fastboot-probe.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    changed = [name for name, item in files.items() if item["changed_from_stock"]]
    lines = [
        "# Y2 V34 LK Volume-Down Fastboot Probe",
        "",
        "## Scope",
        "",
        "- Flash mode: `Download Only`.",
        "- Select only `UBOOT`/`lk.bin` and `BOOTIMG`.",
        "- Never select `Format All` for this probe.",
        f"- Files changed from stock: `{', '.join(changed)}`.",
        "- `boot.img` is the physically proven V33 root-ADB image.",
        "- Preloader, partition tables, recovery, system, cache, and userdata are stock.",
        "",
        "## Test Contract",
        "",
        "1. No button held: boot normally and restore V33 root ADB.",
        "2. Hold Volume Down before pressing power: LK sets `g_boot_mode=99`.",
        "3. Expected held-key USB identity: `VID_0BB4&PID_0C01`.",
        "4. The current PC lacks a matching fastboot driver; USB identity is the primary signal.",
        "5. Use the pinhole reset or a long power hold to leave fastboot if Windows cannot bind it.",
        "",
        "## LK Patch",
        "",
        f"- Range: `{patch['offset']}..{patch['end']}` ({patch['length']} bytes).",
        f"- Keypad register: `{patch['keypad_register']}`.",
        f"- Global boot-mode address: `{patch['g_boot_mode_address']}`.",
        "- Code cave: none.",
        "- Removed stock behavior: three diagnostic print calls only.",
        "",
        "```asm",
        *patch["patched_disassembly"],
        "```",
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
    (OUT / "y2-v34-lk-voldown-fastboot-probe.md").write_text(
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
    patch = patch_lk()
    manifest = write_reports(patch)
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
        "patch": patch,
    }, indent=2))


if __name__ == "__main__":
    main()
