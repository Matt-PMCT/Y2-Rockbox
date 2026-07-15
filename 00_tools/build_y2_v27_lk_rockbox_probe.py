#!/usr/bin/env python3
"""Build Y2 V27 LK wait + Rockbox-system probe package.

V27 combines the V26 LK wait-window patch with the latest proven Rockbox
Android system image from V25.  The package is full-shape for the existing Y2
flasher.  Expected stock differences are lk.bin and system.img only.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V25_FULLRAW = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v25-usb-bootkey-fullraw"
OUT = ROOT / "12_build_outputs" / "y2-rockbox-v27-lk-rockbox-probe"
ZIP = ROOT / "12_build_outputs" / "y2-rockbox-v27-lk-rockbox-probe.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-rockbox-v27-lk-rockbox-probe.zip.sha256.txt"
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

PATCH = {
    "file": "lk.bin",
    "offset": 0x168E,
    "original_hex": "204607f080fb3128fad9",
    "patched_hex": "42f2107016f05ff9c046",
    "intent": (
        "Replace LK boot_mode_select() 50 ms get_timer loop with a 10 second "
        "LK delay before stock kernel_power_off_charging_detection continues."
    ),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_inputs() -> None:
    if not (V25_FULLRAW / "system.img").exists():
        raise FileNotFoundError(f"Missing V25 Rockbox system image: {V25_FULLRAW / 'system.img'}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = V25_FULLRAW / name if name == "system.img" else STOCK / name
        shutil.copy2(source, OUT / name)


def patch_lk() -> None:
    lk = OUT / "lk.bin"
    data = bytearray(lk.read_bytes())
    offset = PATCH["offset"]
    original = bytes.fromhex(PATCH["original_hex"])
    patched = bytes.fromhex(PATCH["patched_hex"])
    actual = bytes(data[offset : offset + len(original)])
    if actual != original:
        raise RuntimeError(
            f"LK patch preimage mismatch at 0x{offset:x}: "
            f"expected {original.hex()}, got {actual.hex()}"
        )
    data[offset : offset + len(original)] = patched
    lk.write_bytes(data)


def write_reports() -> dict:
    files = {}
    for name in FILES:
        out_path = OUT / name
        stock_path = STOCK / name
        files[name] = {
            "size": out_path.stat().st_size,
            "sha256": sha256(out_path),
            "stock_sha256": sha256(stock_path),
            "changed_from_stock": sha256(out_path) != sha256(stock_path),
            "source": "v25_rockbox_fullraw" if name == "system.img" else "stock",
        }

    manifest = {
        "build": "y2-rockbox-v27-lk-rockbox-probe",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "source_rockbox_system": str((V25_FULLRAW / "system.img").relative_to(ROOT)),
        "flash_scope": "full flasher package shape; lk.bin and system.img intentionally differ from stock",
        "files": files,
        "patch": PATCH,
        "expected_test_signal": [
            "Normal boot should pause in LK for about 10 seconds before Android/Rockbox starts.",
            "Rockbox Android layer should be present again after boot, unlike V26 full-stock-system test.",
            "Marker files may still use V25 names because V27 reuses the proven V25 Rockbox APK/system image.",
            "Any held-button route change during or after the 10 second LK window is evidence for the next LK routing patch.",
        ],
    }
    (OUT / "y2-rockbox-v27-lk-rockbox-probe.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, info in files.items() if info["changed_from_stock"]]
    md = [
        "# Y2 Rockbox V27 LK + Rockbox Probe",
        "",
        "## Scope",
        "",
        "- Flash package: full Y2 flasher package shape.",
        "- Intentional stock differences: `lk.bin`, `system.img`.",
        "- `system.img` source: V25 USB boot-key Rockbox system image.",
        f"- Changed files: `{', '.join(changed) if changed else 'none'}`.",
        "",
        "## LK Patch",
        "",
        f"- Offset: `0x{PATCH['offset']:x}`",
        f"- Original bytes: `{PATCH['original_hex']}`",
        f"- Patched bytes: `{PATCH['patched_hex']}`",
        f"- Intent: {PATCH['intent']}",
        "",
        "## Test Signal",
        "",
    ]
    md.extend(f"- {item}" for item in manifest["expected_test_signal"])
    md.extend(["", "## File Hashes", ""])
    for name, info in files.items():
        md.append(
            f"- `{name}`: sha256 `{info['sha256']}`; "
            f"changed_from_stock `{str(info['changed_from_stock']).lower()}`; "
            f"source `{info['source']}`"
        )
    md.append("")
    (OUT / "y2-rockbox-v27-lk-rockbox-probe.md").write_text(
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
    patch_lk()
    manifest = write_reports()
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
    }, indent=2))


if __name__ == "__main__":
    main()
