#!/usr/bin/env python3
"""Offline safety gate for item 4 overlay v3 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-overlay-v3-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-04-overlay-v3-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-overlay-v3-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_overlay_v3_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_overlay_v3_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Overlay V3 Guarded Flash.command"),
    ("boot-feedback v3", "item 4 overlay v3"),
    ("boot-feedback-v3", "overlay-v3"),
    ("boot_feedback_v3", "overlay_v3"),
    ("boot_v3", "overlay_v3"),
    ("boot-v3", "overlay-v3"),
    ("Boot V3", "Overlay V3"),
    ("Boot v3", "Overlay v3"),
    ("BootV3", "OverlayV3"),
    ("Boot-v3", "Overlay-v3"),
    ("BOOT V3", "OVERLAY V3"),
    ("BOOT-V3", "OVERLAY-V3"),
)
for old, new in replacements:
    text = text.replace(old, new)
text = text.replace(
    "beta2-01-overlay-v3-focused-test",
    "beta2-04-overlay-v3-test",
)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "de18d37c1cff44f509e7168fb97d334d51adad25393e1d8024b2b4a8a8aff0f2",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "58034393401676d2a6ffb0fd55b4771bd618beb2182c6deec7a7b4228c1d3e5b",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "b1ef45d8bf300398fe5845576f97447efed2de5e61ba89ffaf7ec549da29cd1f",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "d6c458aedb578f54a8fee9a3dfdd4c6b9bf06624a7c0047b595b098fd0a8ee13",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "d24a08ad319cf1e0504d100b7d04276fc418c6b53842fc9e8b144ba57137ab0f",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("overlay v3 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-04-overlay-v3-test.zip",
    "y2-beta2-overlay-v3-guarded-writer-package-manifest.json",
    "run_y2_beta2_overlay_v3_guarded_writer_offline.py",
    "run_y2_beta2_overlay_v3_guarded_flash.py",
    "Launch Y2 Beta2 Overlay V3 Guarded Flash.command",
    "Type FLASH OVERLAY V3",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"overlay v3 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")

