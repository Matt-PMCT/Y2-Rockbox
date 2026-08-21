#!/usr/bin/env python3
"""Generate hash-pinned guarded-writer support for Stock Bluetooth V4."""

from __future__ import annotations

import hashlib
import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v1_writer_support.py"
GENERATED = ROOT / "build-intermediates/.generated-beta2-bluetooth-stock-v4-writer-support.py"

text = SOURCE.read_text(encoding="utf-8")
for old, new in (
    ("BLUETOOTH STOCK V1", "BLUETOOTH STOCK V4"),
    ("Bluetooth Stock V1", "Bluetooth Stock V4"),
    ("BluetoothStockV1", "BluetoothStockV4"),
    ("bluetooth-stock-v1", "bluetooth-stock-v4"),
    ("bluetooth_stock_v1", "bluetooth_stock_v4"),
    ("BLUETOOTH-STOCK-V1", "BLUETOOTH-STOCK-V4"),
    ("Bluetooth-Stock-V1", "Bluetooth-Stock-V4"),
    ("Stock Bluetooth V1", "Stock Bluetooth V4"),
):
    text = text.replace(old, new)

required = (
    "beta2-07-bluetooth-stock-v4-test.zip",
    "y2-beta2-bluetooth-stock-v4-guarded-writer-package-manifest.json",
    "run_y2_beta2_bluetooth_stock_v4_guarded_writer_offline.py",
    "run_y2_beta2_bluetooth_stock_v4_guarded_flash.py",
    "Launch Y2 Beta2 Bluetooth Stock V4 Guarded Flash.command",
    "FLASH BLUETOOTH STOCK V4",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Stock Bluetooth V4 writer anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")

# Bind the shared generated wrapper and launcher to this isolated worktree.
toolchains = (ROOT.parent / "y2-rbox-toolchains").resolve()
wrapper = toolchains / "run_y2_beta2_bluetooth_stock_v4_guarded_flash.py"
launcher = toolchains / "Launch Y2 Beta2 Bluetooth Stock V4 Guarded Flash.command"
project_root = str(ROOT.resolve())

wrapper_text = wrapper.read_text(encoding="utf-8")
old_wrapper_root = 'PROJECT_ROOT = TOOLCHAINS.parent / "y2-rbox"'
new_wrapper_root = f'PROJECT_ROOT = Path({project_root!r})'
if old_wrapper_root not in wrapper_text:
    raise SystemExit("Stock Bluetooth V4 wrapper project-root anchor drifted")
wrapper_text = wrapper_text.replace(old_wrapper_root, new_wrapper_root)
wrapper.write_text(wrapper_text, encoding="utf-8")
wrapper_sha = hashlib.sha256(wrapper_text.encode("utf-8")).hexdigest()

launcher_text = launcher.read_text(encoding="utf-8")
old_launcher_root = 'PROJECT_ROOT="${TOOL_DIR:h}/y2-rbox"'
if old_launcher_root not in launcher_text:
    raise SystemExit("Stock Bluetooth V4 launcher project-root anchor drifted")
launcher_text = launcher_text.replace(old_launcher_root, f'PROJECT_ROOT={project_root!r}')
old_wrapper_sha = next(
    line.split("=", 1)[1].strip('"')
    for line in launcher_text.splitlines()
    if line.startswith("EXPECTED_SCRIPT_SHA256=")
)
launcher_text = launcher_text.replace(old_wrapper_sha, wrapper_sha)
launcher.write_text(launcher_text, encoding="utf-8")
