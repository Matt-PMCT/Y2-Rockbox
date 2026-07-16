#!/usr/bin/env python3
"""Build the V42 boot-scoped USB return package from V41."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V41 = ROOT / "12_build_outputs" / "y2-v41-usb-stability"
V42_SYSTEM = ROOT / "12_build_outputs" / "y2-rockbox-system-prototype-v42-boot-scoped-usb"
OUT = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb"
ZIP = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb.zip.sha256.txt"
BUILD_TIMESTAMP_UTC = "2026-07-16T05:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 5, 0, 0)

V41_BUILDER_PATH = ROOT / "00_tools" / "build_y2_v41_usb_stability.py"
spec = importlib.util.spec_from_file_location("v41_builder", V41_BUILDER_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot import {V41_BUILDER_PATH}")
v41_builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v41_builder)
FILES = v41_builder.FILES


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def copy_inputs() -> None:
    missing = [name for name in FILES if not (V41 / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing V41 inputs: " + ", ".join(missing))
    system_image = V42_SYSTEM / "system.img"
    if not system_image.is_file():
        raise FileNotFoundError(f"Missing V42 system image: {system_image}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        source = system_image if name == "system.img" else V41 / name
        shutil.copy2(source, OUT / name)


def write_reports() -> dict:
    files = {}
    for name in FILES:
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": sha256(OUT / name),
            "v41_sha256": sha256(V41 / name),
            "changed_from_v41": sha256(OUT / name) != sha256(V41 / name),
        }

    manifest = {
        "build": "y2-v42-boot-scoped-usb",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": "y2-v41-usb-stability",
        "physical_trigger": {
            "cold_rockbox_boot": (
                "V41 timed out with Storage is not ready for Rockbox after a clean stock boot"
            ),
            "stock_route": (
                "The same V41 session then failed stock power sleep and repeatedly failed to show USB storage controls"
            ),
        },
        "fixes": {
            "boot_scope": "Every fixed firmware-route boot clears stale USB-return state exactly once",
            "route_scope": "Storage broadcasts on stock and Boot Settings routes return before marker-file access, state mutation, or service launch",
            "session_scope": "Only a Rockbox session that reached native main may arm a USB export return",
            "cold_mount": "Mounted/scanner broadcasts without a pending Rockbox USB return are ignored",
            "ums_disconnect": "UMS_DISCONNECTED is neutral and cannot cancel a valid mounted return candidate",
            "stock_power": "The firmware HOME shield does not request TURN_SCREEN_ON on the stock route",
        },
        "unchanged": (
            "V41 theme/config and database fixes, V40 route guards, LK/key mappings, "
            "kernels, logo.bin, boot animation, partition tables, native Rockbox "
            "libraries, cache, and userdata"
        ),
        "files": files,
        "flash_scope_from_v41": "system.img only; complete ZIP remains the supported package",
        "selection_authority": "unchanged LK keypad matrix and selected init file",
    }
    (OUT / "y2-v42-boot-scoped-usb.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    changed = [name for name, item in files.items() if item["changed_from_v41"]]
    lines = [
        "# Y2 V42 Boot-Scoped USB Return",
        "",
        "V42 clears stale USB-return state at each fixed-route boot, ignores storage",
        "events outside the Rockbox route, and only arms remount handling after a",
        "Rockbox session has reached native main.",
        "",
        "## Changed from V41",
        "",
        f"- Firmware files changed: `{', '.join(changed)}`",
        "- Boot, recovery, LK, kernels, route guards, logos, partition tables,",
        "  cache, and userdata are byte-identical to V41.",
        "- All 42 native Rockbox libraries are byte-identical to V41.",
        "",
        "Use the complete V42 ZIP with Download Only. Never use Format All.",
        "",
    ]
    (OUT / "y2-v42-boot-scoped-usb.md").write_text(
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
    manifest = write_reports()
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(OUT.relative_to(ROOT)),
                "zip": str(ZIP.relative_to(ROOT)),
                "zip_sha256": zip_hash,
                "changed_from_v41": [
                    name
                    for name, item in manifest["files"].items()
                    if item["changed_from_v41"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
