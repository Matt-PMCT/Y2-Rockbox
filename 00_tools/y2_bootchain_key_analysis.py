#!/usr/bin/env python3
"""Offline Y2 preloader/LK key-path analysis.

The binaries are raw ARM boot-chain images, not ELF files. This script maps
important strings to file offsets, searches for ARM/Thumb literal references to
those strings, and emits compact disassembly windows around candidate xrefs.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM, CS_MODE_THUMB
from capstone.arm import ARM_OP_IMM, ARM_OP_MEM, ARM_OP_REG, ARM_REG_PC


STOCK = Path("Y2 - Stock") / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
OUT = Path("04_theme_analysis") / "v26_bootchain_key_analysis"

TARGETS = {
    "preloader": {
        "path": STOCK / "preloader_eastaeon82_wet_kk.bin",
        "base_candidates": [0x0, 0x201000, 0x100000, 0x200000],
        "strings": [
            "Enter mtk_kpd_gpio_set!",
            "kpd debug column",
            "kpd debug row",
            "kpd write fail",
            "kpd read addr",
            "power key is pressed",
            "key %d is pressed",
            "download keys are pressed",
            "boot mode: %d",
            "MTK_BYPASS_KEY",
        ],
    },
    "lk": {
        "path": STOCK / "lk.bin",
        "base_candidates": [0x0, 0x81E00000, 0x80000000, 0x81F00000],
        "strings": [
            "MT65XX_FACTORY_KEY",
            "MT65XX_BOOT_MENU_KEY",
            "MT65XX_RECOVERY_KEY",
            "eng build",
            "[FACTORY]",
            "Check boot menu",
            "Wait 50ms for special keys",
            "Enable factory mode",
            "Enable recovery mode",
            "Detect key",
            "Detect cal key",
            "mtk detect key function key = %d",
            "key %d is pressed",
            "boot mode select",
            "[LK] boot mode is DOWNLOAD_BOOT",
            "=> FASTBOOT mode",
            "RECOVERY",
            "kernel_charging_boot",
        ],
    },
}


@dataclass
class Xref:
    mode: str
    offset: int
    base: int
    insn: str
    op: str


def find_all(data: bytes, needle: bytes) -> Iterable[int]:
    start = 0
    while True:
        idx = data.find(needle, start)
        if idx < 0:
            return
        yield idx
        start = idx + 1


def u32le(data: bytes, off: int) -> int:
    return int.from_bytes(data[off : off + 4], "little")


def printable_spans(data: bytes, min_len: int = 4) -> List[Tuple[int, int]]:
    spans: List[Tuple[int, int]] = []
    start: Optional[int] = None
    for idx, byte in enumerate(data + b"\x00"):
        is_text = byte in (0x09, 0x0A, 0x0D) or 0x20 <= byte <= 0x7E
        if is_text and start is None:
            start = idx
        elif not is_text and start is not None:
            if idx - start >= min_len:
                spans.append((start, idx))
            start = None
    return spans


def printable_mask(size: int, spans: List[Tuple[int, int]]) -> bytearray:
    mask = bytearray(size)
    for start, end in spans:
        mask[start:end] = b"\x01" * (end - start)
    return mask


def literal_xrefs(data: bytes, target_off: int, bases: List[int]) -> List[Xref]:
    xrefs: List[Xref] = []
    target_values = {target_off + base: base for base in bases}
    # Direct literal pool references to target virtual addresses.
    for off in range(0, len(data) - 4, 4):
        value = u32le(data, off)
        if value in target_values:
            xrefs.append(Xref("literal32", off, target_values[value], ".word", f"0x{value:08x}"))
    return xrefs


def near_target(target_file: int, target_offsets: List[int], tolerance: int = 4) -> Optional[int]:
    for target_off in target_offsets:
        if abs(target_file - target_off) <= tolerance:
            return target_off
    return None


def pc_relative_xref_map(
    data: bytes,
    target_offsets: List[int],
    bases: List[int],
    data_mask: bytearray,
) -> Dict[int, List[Xref]]:
    xref_map: Dict[int, List[Xref]] = {off: [] for off in target_offsets}
    for mode_name, mode in [("arm", CS_MODE_ARM), ("thumb", CS_MODE_THUMB)]:
        md = Cs(CS_ARCH_ARM, mode)
        md.detail = True
        md.skipdata = True
        for base in bases:
            for insn in md.disasm(data, base):
                insn_file = insn.address - base
                if 0 <= insn_file < len(data_mask) and data_mask[insn_file]:
                    continue
                target_file = None
                mnem = insn.mnemonic.lower()
                try:
                    operands = insn.operands
                except Exception:
                    continue
                if mnem == "adr" and len(operands) >= 2 and operands[1].type == ARM_OP_IMM:
                    target_file = operands[1].imm - base
                elif mnem in ("ldr", "ldrb", "ldrh") and len(operands) >= 2:
                    op = operands[1]
                    if op.type == ARM_OP_MEM and op.mem.base == ARM_REG_PC:
                        pc = insn.address + (4 if mode_name == "thumb" else 8)
                        if mode_name == "thumb":
                            pc &= ~3
                        pool_file = pc + op.mem.disp - base
                        if 0 <= pool_file <= len(data) - 4:
                            loaded_addr = u32le(data, pool_file)
                            loaded_file = loaded_addr - base
                            matched = near_target(loaded_file, target_offsets)
                            if matched is not None:
                                xref_map[matched].append(
                                    Xref(
                                        mode_name,
                                        insn_file,
                                        base,
                                        insn.mnemonic,
                                        (
                                            f"{insn.op_str} ; pool=0x{pool_file:x} "
                                            f"value=0x{loaded_addr:x} -> 0x{loaded_file:x}"
                                        ),
                                    )
                                )
                        continue
                if target_file is None:
                    continue
                matched = near_target(target_file, target_offsets)
                if matched is not None:
                    xref_map[matched].append(
                        Xref(
                            mode_name,
                            insn_file,
                            base,
                            insn.mnemonic,
                            insn.op_str + f" ; -> 0x{target_file:x}",
                        )
                    )
    # Deduplicate noisy overlapping chunk decode.
    for target_off, xrefs in list(xref_map.items()):
        seen = set()
        unique: List[Xref] = []
        for x in xrefs:
            key = (x.mode, x.offset, x.base, x.insn, x.op)
            if key not in seen:
                seen.add(key)
                unique.append(x)
        xref_map[target_off] = unique
    return xref_map


def pic_string_xref_map(
    data: bytes,
    target_offsets: List[int],
    bases: List[int],
    data_mask: bytearray,
) -> Dict[int, List[Xref]]:
    xref_map: Dict[int, List[Xref]] = {off: [] for off in target_offsets}
    for mode_name, mode in [("arm", CS_MODE_ARM), ("thumb", CS_MODE_THUMB)]:
        md = Cs(CS_ARCH_ARM, mode)
        md.detail = True
        md.skipdata = True
        for base in bases:
            recent_loads: Dict[int, Tuple[int, int, int]] = {}
            for insn in md.disasm(data, base):
                insn_file = insn.address - base
                if 0 <= insn_file < len(data_mask) and data_mask[insn_file]:
                    continue
                try:
                    operands = insn.operands
                except Exception:
                    continue
                mnem = insn.mnemonic.lower()
                if mnem == "ldr" and len(operands) >= 2:
                    dst, src = operands[0], operands[1]
                    if dst.type == ARM_OP_REG and src.type == ARM_OP_MEM and src.mem.base == ARM_REG_PC:
                        pc = insn.address + (4 if mode_name == "thumb" else 8)
                        if mode_name == "thumb":
                            pc &= ~3
                        pool_file = pc + src.mem.disp - base
                        if 0 <= pool_file <= len(data) - 4:
                            recent_loads[dst.reg] = (u32le(data, pool_file), pool_file, insn_file)
                        continue
                if mnem == "add" and len(operands) >= 2:
                    dst = operands[0]
                    if dst.type != ARM_OP_REG:
                        continue
                    has_pc = any(op.type == ARM_OP_REG and op.reg == ARM_REG_PC for op in operands[1:])
                    if not has_pc or dst.reg not in recent_loads:
                        continue
                    value, pool_file, load_file = recent_loads[dst.reg]
                    # Thumb high-register ADD uses the architectural PC value
                    # (instruction address + 4) without the literal-load
                    # alignment rule. Aligning here hides valid PIC strings in
                    # the Y2 LK image.
                    pc = insn.address + (4 if mode_name == "thumb" else 8)
                    target_file = pc + value - base
                    matched = near_target(target_file, target_offsets, tolerance=4)
                    if matched is not None:
                        xref_map[matched].append(
                            Xref(
                                mode_name,
                                load_file,
                                base,
                                "ldr/add-pc",
                                (
                                    f"pool=0x{pool_file:x} rel=0x{value:x}; "
                                    f"add@0x{insn_file:x} -> 0x{target_file:x}"
                                ),
                            )
                        )
    for target_off, xrefs in list(xref_map.items()):
        seen = set()
        unique: List[Xref] = []
        for x in xrefs:
            key = (x.mode, x.offset, x.base, x.insn, x.op)
            if key not in seen:
                seen.add(key)
                unique.append(x)
        xref_map[target_off] = unique
    return xref_map


def restarted_pic_string_xref_map(
    data: bytes,
    target_offsets: List[int],
    data_mask: bytearray,
) -> Dict[int, List[Xref]]:
    """Find short Thumb PIC string sequences across mixed-code images.

    A linear decode stops at the LK ARM/Thumb transitions. Restarting at every
    aligned Thumb offset recovers local ``ldr``/``add pc`` sequences without
    requiring symbols or a complete control-flow graph.
    """
    xref_map: Dict[int, List[Xref]] = {off: [] for off in target_offsets}
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB)
    md.detail = True
    for start in range(0, len(data) - 24, 2):
        if data_mask[start]:
            continue
        instructions = list(md.disasm(data[start : start + 24], start, count=6))
        if not instructions or instructions[0].address != start:
            continue
        load = instructions[0]
        if load.mnemonic.lower() != "ldr" or len(load.operands) < 2:
            continue
        dst, src = load.operands[0], load.operands[1]
        if dst.type != ARM_OP_REG or src.type != ARM_OP_MEM or src.mem.base != ARM_REG_PC:
            continue
        pool_file = ((load.address + 4) & ~3) + src.mem.disp
        if not 0 <= pool_file <= len(data) - 4:
            continue
        relative = u32le(data, pool_file)
        for insn in instructions[1:]:
            if insn.address - load.address > 16:
                break
            operands = insn.operands
            # A later load into the same register supersedes this candidate.
            if (
                insn.mnemonic.lower() == "ldr"
                and operands
                and operands[0].type == ARM_OP_REG
                and operands[0].reg == dst.reg
            ):
                break
            if insn.mnemonic.lower() != "add" or not operands:
                continue
            if operands[0].type != ARM_OP_REG or operands[0].reg != dst.reg:
                continue
            if not any(op.type == ARM_OP_REG and op.reg == ARM_REG_PC for op in operands[1:]):
                continue
            target_file = insn.address + 4 + relative
            matched = near_target(target_file, target_offsets, tolerance=4)
            if matched is not None:
                xref_map[matched].append(
                    Xref(
                        "thumb-restart",
                        start,
                        0,
                        "ldr/add-pc",
                        (
                            f"pool=0x{pool_file:x} rel=0x{relative:x}; "
                            f"add@0x{insn.address:x} -> 0x{target_file:x}"
                        ),
                    )
                )
            break
    return xref_map


def disasm_window(data: bytes, start: int, size: int, mode_name: str, base: int) -> List[Dict[str, object]]:
    start = max(0, start)
    end = min(len(data), start + size)
    mode = CS_MODE_THUMB if mode_name == "thumb" else CS_MODE_ARM
    md = Cs(CS_ARCH_ARM, mode)
    md.detail = False
    address = base + start
    if mode_name == "thumb" and address % 2:
        address -= 1
    rows = []
    for insn in md.disasm(data[start:end], address):
        rows.append({
            "offset": insn.address - base,
            "address": insn.address,
            "bytes": insn.bytes.hex(" "),
            "mnemonic": insn.mnemonic,
            "op_str": insn.op_str,
        })
    return rows


def find_string_offsets(data: bytes, strings: List[str]) -> Dict[str, List[int]]:
    result: Dict[str, List[int]] = {}
    for s in strings:
        offsets = list(find_all(data, s.encode("ascii")))
        result[s] = offsets
    return result


def analyze_target(name: str, cfg: Dict[str, object]) -> Dict[str, object]:
    path = Path(cfg["path"])
    data = path.read_bytes()
    bases = list(cfg["base_candidates"])
    strings = list(cfg["strings"])
    string_offsets = find_string_offsets(data, strings)
    all_string_offsets = [off for offsets in string_offsets.values() for off in offsets]
    data_spans = printable_spans(data)
    data_mask = printable_mask(len(data), data_spans)
    pc_xrefs = pc_relative_xref_map(data, all_string_offsets, bases, data_mask)
    pic_xrefs = pic_string_xref_map(data, all_string_offsets, bases, data_mask)
    restarted_pic_xrefs = restarted_pic_string_xref_map(data, all_string_offsets, data_mask)
    report: Dict[str, object] = {
        "path": str(path),
        "size": len(data),
        "base_candidates": bases,
        "printable_spans": len(data_spans),
        "strings": {},
        "disassembly_windows": [],
    }
    for s, offsets in string_offsets.items():
        entries = []
        for off in offsets:
            xrefs = literal_xrefs(data, off, bases)
            xrefs.extend(pc_xrefs.get(off, []))
            xrefs.extend(pic_xrefs.get(off, []))
            xrefs.extend(restarted_pic_xrefs.get(off, []))
            xrefs = list({
                (xref.mode, xref.offset, xref.base, xref.insn, xref.op): xref
                for xref in xrefs
            }.values())
            entries.append({
                "offset": off,
                "base_addresses": [off + base for base in bases],
                "literal_xrefs": [xref.__dict__ for xref in xrefs],
            })
            for xref in xrefs[:8]:
                window_start = max(0, xref.offset - 0x80)
                report["disassembly_windows"].append({
                    "label": f"{s} literal@0x{xref.offset:x} base=0x{xref.base:x}",
                    "mode": "arm",
                    "start_offset": window_start,
                    "instructions": disasm_window(data, window_start, 0x180, "arm", xref.base),
                })
                # Also try Thumb around the same region. LK/preloader builds can mix.
                thumb_start = window_start & ~1
                report["disassembly_windows"].append({
                    "label": f"{s} literal@0x{xref.offset:x} base=0x{xref.base:x}",
                    "mode": "thumb",
                    "start_offset": thumb_start,
                    "instructions": disasm_window(data, thumb_start, 0x180, "thumb", xref.base),
                })
        report["strings"][s] = entries
    return report


def write_markdown(reports: Dict[str, object], out: Path) -> None:
    lines: List[str] = ["# Y2 V26 Boot-Chain Key Analysis", ""]
    lines.append("This is offline static analysis of stock preloader/LK binaries.")
    lines.append("")
    for name, report in reports.items():
        lines.append(f"## {name}")
        lines.append("")
        lines.append(f"- Path: `{report['path']}`")
        lines.append(f"- Size: `{report['size']}` bytes")
        lines.append(f"- Base candidates: {', '.join('0x%x' % b for b in report['base_candidates'])}")
        lines.append("")
        lines.append("### Target Strings")
        for s, entries in report["strings"].items():
            if not entries:
                lines.append(f"- `{s}`: not found")
                continue
            for entry in entries:
                xrefs = entry["literal_xrefs"]
                lines.append(f"- `{s}` at file offset `0x{entry['offset']:x}`; literal xrefs: `{len(xrefs)}`")
                for xref in xrefs[:6]:
                    lines.append(
                        f"  - `{xref['mode']}` offset `0x{xref['offset']:x}` base `0x{xref['base']:x}` op `{xref['op']}`"
                    )
        lines.append("")
        lines.append("### Candidate Disassembly Windows")
        for window in report["disassembly_windows"][:30]:
            lines.append(f"#### {window['label']} ({window['mode']})")
            lines.append("")
            lines.append("```asm")
            for insn in window["instructions"][:80]:
                lines.append(
                    f"{insn['offset']:08x} {insn['address']:08x}: {insn['bytes']:<14} {insn['mnemonic']} {insn['op_str']}"
                )
            lines.append("```")
            lines.append("")
        if len(report["disassembly_windows"]) > 30:
            lines.append(f"- Additional windows omitted from markdown; see JSON for all {len(report['disassembly_windows'])}.")
            lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    reports = {name: analyze_target(name, cfg) for name, cfg in TARGETS.items()}
    (args.out / "y2_v26_bootchain_key_analysis.json").write_text(
        json.dumps(reports, indent=2), encoding="utf-8"
    )
    write_markdown(reports, args.out / "y2_v26_bootchain_key_analysis.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
