#!/usr/bin/env python3
"""Offline safety gate for item 4 Overlay V7 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_overlay_v6_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v7-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("overlay-v6", "overlay-v7"),
    ("overlay_v6", "overlay_v7"),
    ("Overlay V6", "Overlay V7"),
    ("Overlay v6", "Overlay v7"),
    ("OVERLAY V6", "OVERLAY V7"),
    ("OVERLAY-V6", "OVERLAY-V7"),
)
for old, new in replacements:
    text = text.replace(old, new)

hashes = {
    "feed939f3cac7e99ef631aad0f844dc7d9565af243254fa7cc4c53b0e134f266":
        "2eccd463becf733b2d222a23b6250dbf37403f0b8ef0b2fff903845975cee2ef",
    "a401ed4d843322701352316dba89e8ff8a448b6a0671ecae6e8fcde53a34005a":
        "cd806fddb2da659ff08a1bb540942944e96acc30f2a7049105104767fd2740d4",
    "f8ca0cc86756d33090aa4b845db24d808ad200d9597819d9167f37762d2692b9":
        "44fa31fd6e5582c1b287bd82c8c3dae10b844a3aa372f4429a9344f87016d688",
    "97c923c3d3c7ba822360ac08be1661e8843e38a9a698cb235da3a233fa553d9b":
        "af73a2910d28c913cd1c9db5a55cc6bb2ab7b62f8c205832e28daefbe94952ed",
    "5ccbab3a8923a3c0dbad2fb9b3cfd5789dd70d3bfa7b649bea5a46e2bb04eb9d":
        "4a6f839a6f7da356d5cfdf25838e94c430a4c9f4ae7a085485dc29fcde766992",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("Overlay V7 validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v7-test.zip",
    "y2-beta2-overlay-v7-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v7_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v7_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V7 Guarded Flash.command",
    "Type FLASH OVERLAY V7",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Overlay V7 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
