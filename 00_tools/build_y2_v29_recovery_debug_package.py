#!/usr/bin/env python3
"""Build Y2 V29 recovery-safe debug package.

V29 is a response to the failed V28 LK direct-key timing probe.  It deliberately
uses stock preloader and stock LK, and only swaps in a Rockbox Android system
image with v29 marker/debug files.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V29_FULLRAW = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v29-recovery-debug-fullraw"
OUT = ROOT / "12_build_outputs" / "y2-rockbox-v29-recovery-debug"
ZIP = ROOT / "12_build_outputs" / "y2-rockbox-v29-recovery-debug.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-rockbox-v29-recovery-debug.zip.sha256.txt"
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


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def copy_inputs() -> None:
    if not (V29_FULLRAW / "system.img").exists():
        raise FileNotFoundError(f"Missing V29 system image: {V29_FULLRAW / 'system.img'}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = V29_FULLRAW / name if name == "system.img" else STOCK / name
        shutil.copy2(source, OUT / name)


def write_reports() -> dict:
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
            "source": "v29_recovery_debug_fullraw" if name == "system.img" else "stock",
        }

    manifest = {
        "build": "y2-rockbox-v29-recovery-debug",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "source_stock": str(STOCK.relative_to(ROOT)),
        "source_rockbox_system": str((V29_FULLRAW / "system.img").relative_to(ROOT)),
        "flash_scope": "full flasher package shape; only system.img intentionally differs from stock",
        "files": files,
        "safety": {
            "preloader": "stock",
            "lk": "stock",
            "boot": "stock",
            "reason": "V28 could not power on; V29 removes all pre-Android code patches.",
        },
        "expected_marker_files": [
            "y2_rockbox_v29_recovery_debug_marker.txt",
            "y2_rockbox_v29_recovery_debug_snapshot.txt",
        ],
        "expected_test_signal": [
            "Device should power on normally because preloader and LK are stock.",
            "Rockbox should launch through the Android-hosted route.",
            "Storage should contain v29 marker/debug files after boot and after USB mount.",
            "Held-button routing is not expected to work in V29; this build restores safe debug evidence after V28.",
        ],
    }
    (OUT / "y2-rockbox-v29-recovery-debug.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, info in files.items() if info["changed_from_stock"]]
    md = [
        "# Y2 Rockbox V29 Recovery Debug",
        "",
        "## Scope",
        "",
        "- Flash package: full Y2 flasher package shape.",
        "- Intentional stock difference: `system.img` only.",
        "- Preloader: stock.",
        "- LK: stock.",
        "- `system.img` source: V29 recovery-debug Rockbox system image.",
        f"- Changed files: `{', '.join(changed) if changed else 'none'}`.",
        "",
        "## Why LK Is Stock",
        "",
        "V28 patched LK to branch into a code cave and read keypad MMIO directly. The device did not power on after flashing V28. V29 removes all pre-Android patching so we can regain a bootable Rockbox debug layer and collect marker files.",
        "",
        "## Marker Files",
        "",
    ]
    md.extend(f"- `{name}`" for name in manifest["expected_marker_files"])
    md.extend(["", "## Test Signal", ""])
    md.extend(f"- {item}" for item in manifest["expected_test_signal"])
    md.extend(["", "## File Hashes", ""])
    for name, info in files.items():
        md.append(
            f"- `{name}`: sha256 `{info['sha256']}`; "
            f"changed_from_stock `{str(info['changed_from_stock']).lower()}`; "
            f"source `{info['source']}`"
        )
    md.append("")
    (OUT / "y2-rockbox-v29-recovery-debug.md").write_text(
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
