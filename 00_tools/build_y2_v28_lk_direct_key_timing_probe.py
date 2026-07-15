#!/usr/bin/env python3
"""Build Y2 V28 LK direct-key timing probe package.

V28 keeps the V27 Rockbox-capable Android system image, keeps the stock
preloader, and patches only LK.  The LK patch replaces the V26/V27 fixed
10 second wait with a small Thumb thunk:

1. always wait 10 seconds in LK,
2. read the MT6582 keypad memory registers directly,
3. wait another 10 seconds if any scanned matrix register is not idle.

This is deliberately a timing probe rather than a boot-route patch.  It tests
whether held buttons are visible through the LK raw keypad path without making
a bad key read change the boot destination.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

from keystone.keystone import KS_ARCH_ARM, KS_MODE_THUMB, Ks


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V25_FULLRAW = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v25-usb-bootkey-fullraw"
OUT = ROOT / "12_build_outputs" / "y2-rockbox-v28-lk-direct-key-timing-probe"
ZIP = ROOT / "12_build_outputs" / "y2-rockbox-v28-lk-direct-key-timing-probe.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-rockbox-v28-lk-direct-key-timing-probe.zip.sha256.txt"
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

PATCH_SITE_OFFSET = 0x168E
PATCH_SITE_ORIGINAL_HEX = "204607f080fb3128fad9"
CODE_CAVE_OFFSET = 0x399E0
CODE_CAVE_MIN_ZERO_LEN = 0x100
LK_DELAY_MS = 10000
KEYPAD_MEM1_BASE = 0x10011004

THUNK_SOURCE = f"""
    push {{r4, r5, lr}}
    movw r0, #{LK_DELAY_MS}
    bl 0x17954
    movw r4, #0x1004
    movt r4, #0x1001
    movw r5, #0xffff
    ldrh r0, [r4]
    cmp r0, r5
    bne extra_delay
    ldrh r0, [r4, #4]
    cmp r0, r5
    bne extra_delay
    ldrh r0, [r4, #8]
    cmp r0, r5
    bne extra_delay
    ldrh r0, [r4, #12]
    cmp r0, r5
    bne extra_delay
    ldrh r0, [r4, #16]
    cmp r0, r5
    beq done
extra_delay:
    movw r0, #{LK_DELAY_MS}
    bl 0x17954
done:
    pop {{r4, r5, pc}}
"""


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def assemble_thumb(source: str, address: int) -> bytes:
    ks = Ks(KS_ARCH_ARM, KS_MODE_THUMB)
    encoding, _ = ks.asm(source, addr=address)
    return bytes(encoding)


def copy_inputs() -> None:
    if not (V25_FULLRAW / "system.img").exists():
        raise FileNotFoundError(f"Missing V25 Rockbox system image: {V25_FULLRAW / 'system.img'}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = V25_FULLRAW / name if name == "system.img" else STOCK / name
        shutil.copy2(source, OUT / name)


def patch_lk() -> dict:
    lk = OUT / "lk.bin"
    data = bytearray(lk.read_bytes())

    site_original = bytes.fromhex(PATCH_SITE_ORIGINAL_HEX)
    site_actual = bytes(data[PATCH_SITE_OFFSET : PATCH_SITE_OFFSET + len(site_original)])
    if site_actual != site_original:
        raise RuntimeError(
            f"LK patch preimage mismatch at 0x{PATCH_SITE_OFFSET:x}: "
            f"expected {site_original.hex()}, got {site_actual.hex()}"
        )

    cave = bytes(data[CODE_CAVE_OFFSET : CODE_CAVE_OFFSET + CODE_CAVE_MIN_ZERO_LEN])
    if cave != b"\x00" * CODE_CAVE_MIN_ZERO_LEN:
        raise RuntimeError(f"LK code cave at 0x{CODE_CAVE_OFFSET:x} is not clean zero padding")

    thunk = assemble_thumb(THUNK_SOURCE, CODE_CAVE_OFFSET)
    site_patch = assemble_thumb(
        f"""
        bl 0x{CODE_CAVE_OFFSET:x}
        nop
        nop
        nop
        """,
        PATCH_SITE_OFFSET,
    )
    if len(site_patch) != len(site_original):
        raise RuntimeError(f"Unexpected patch-site length: {len(site_patch)}")

    data[PATCH_SITE_OFFSET : PATCH_SITE_OFFSET + len(site_patch)] = site_patch
    data[CODE_CAVE_OFFSET : CODE_CAVE_OFFSET + len(thunk)] = thunk
    lk.write_bytes(data)

    return {
        "file": "lk.bin",
        "patch_site_offset": PATCH_SITE_OFFSET,
        "patch_site_original_hex": PATCH_SITE_ORIGINAL_HEX,
        "patch_site_patched_hex": site_patch.hex(),
        "code_cave_offset": CODE_CAVE_OFFSET,
        "code_cave_length": len(thunk),
        "code_cave_patched_hex": thunk.hex(),
        "keypad_mem1_base": f"0x{KEYPAD_MEM1_BASE:x}",
        "scanned_halfword_offsets": ["0x0", "0x4", "0x8", "0xc", "0x10"],
        "idle_assumption": "each scanned halfword reads 0xffff when no matrix key is pressed",
        "intent": (
            "Always delay 10 seconds in LK, then read MT6582 keypad memory directly; "
            "if any scanned halfword differs from 0xffff, delay another 10 seconds and "
            "then continue the normal boot flow."
        ),
    }


def write_reports(patch: dict) -> dict:
    files = {}
    for name in FILES:
        out_path = OUT / name
        stock_path = STOCK / name
        out_hash = sha256(out_path)
        stock_hash = sha256(stock_path)
        files[name] = {
            "size": out_path.stat().st_size,
            "sha256": out_hash,
            "stock_sha256": stock_hash,
            "changed_from_stock": out_hash != stock_hash,
            "source": "v25_rockbox_fullraw" if name == "system.img" else "stock",
        }

    manifest = {
        "build": "y2-rockbox-v28-lk-direct-key-timing-probe",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "source_rockbox_system": str((V25_FULLRAW / "system.img").relative_to(ROOT)),
        "flash_scope": "full flasher package shape; lk.bin and system.img intentionally differ from stock",
        "files": files,
        "patch": patch,
        "expected_test_signal": [
            "No-button boot should still pause about 10 seconds before Android/Rockbox starts.",
            "A held key visible through LK raw keypad memory should add a second 10 second pause, for about 20 seconds total before Android/Rockbox starts.",
            "The boot destination is intentionally unchanged: after either timing path, the package should continue into the V25 Rockbox-capable Android system.",
            "If no-button also takes about 20 seconds, the scan is too broad or the idle mask assumption is wrong; do not treat that as a final routing signal.",
            "If MENU or Centre takes about 20 seconds while no-button takes about 10 seconds, LK can see the key and V29 can replace timing with real boot routing.",
        ],
    }
    (OUT / "y2-rockbox-v28-lk-direct-key-timing-probe.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, info in files.items() if info["changed_from_stock"]]
    md = [
        "# Y2 Rockbox V28 LK Direct-Key Timing Probe",
        "",
        "## Scope",
        "",
        "- Flash package: full Y2 flasher package shape.",
        "- Intentional stock differences: `lk.bin`, `system.img`.",
        "- Preloader remains stock.",
        "- `system.img` source: V25 USB boot-key Rockbox system image.",
        f"- Changed files: `{', '.join(changed) if changed else 'none'}`.",
        "",
        "## Why This Build Exists",
        "",
        "V27 proved the LK wait-window patch runs, but Android still resolved all tested boots as `no-button`. V28 probes below Android by reading the MT6582 keypad memory registers directly from LK.",
        "",
        "This build does not route to stock, Rockbox, or Boot Settings based on the key yet. It only changes timing so held-key visibility can be tested without changing the final boot destination.",
        "",
        "## LK Patch",
        "",
        f"- Patch site: `0x{PATCH_SITE_OFFSET:x}`",
        f"- Original site bytes: `{PATCH_SITE_ORIGINAL_HEX}`",
        f"- Patched site bytes: `{patch['patch_site_patched_hex']}`",
        f"- Code cave: `0x{CODE_CAVE_OFFSET:x}`",
        f"- Code cave patch length: `{patch['code_cave_length']}` bytes",
        f"- Keypad memory base scanned: `{patch['keypad_mem1_base']}`",
        "- Scanned halfword offsets: `0x0`, `0x4`, `0x8`, `0xc`, `0x10`.",
        f"- Intent: {patch['intent']}",
        "",
        "## Test Signal",
        "",
    ]
    md.extend(f"- {item}" for item in manifest["expected_test_signal"])
    md.extend(["", "## Flash Test Checklist", ""])
    md.extend(
        [
            "1. Flash `12_build_outputs/y2-rockbox-v28-lk-direct-key-timing-probe.zip` with the normal Y2 flasher.",
            "2. Power on with no button held and time the black-screen/LK delay until Android/Rockbox starts.",
            "3. Repeat from powered off with MENU held before power-on.",
            "4. Repeat from powered off with Centre held before power-on.",
            "5. Optional: repeat Left, Right, Play, Volume Up, and Volume Down to map whether any other matrix keys produce the extra delay.",
            "6. After testing, plug in storage and collect marker files as usual. Markers are still Android-level and are secondary evidence; the timing difference is the primary V28 signal.",
        ]
    )
    md.extend(["", "## File Hashes", ""])
    for name, info in files.items():
        md.append(
            f"- `{name}`: sha256 `{info['sha256']}`; "
            f"changed_from_stock `{str(info['changed_from_stock']).lower()}`; "
            f"source `{info['source']}`"
        )
    md.append("")
    (OUT / "y2-rockbox-v28-lk-direct-key-timing-probe.md").write_text(
        "\n".join(md), encoding="utf-8"
    )
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(OUT.iterdir()):
            info = zipfile.ZipInfo(path.name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes())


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
            name for name, info in manifest["files"].items()
            if info["changed_from_stock"]
        ],
        "patch": patch,
    }, indent=2))


if __name__ == "__main__":
    main()
