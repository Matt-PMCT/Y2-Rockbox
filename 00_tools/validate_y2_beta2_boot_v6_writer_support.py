#!/usr/bin/env python3
"""Offline safety gate for the boot-feedback v6 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-boot-v6-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("boot-feedback v3", "boot-feedback v6"),
    ("boot-feedback-v3", "boot-feedback-v6"),
    ("boot_feedback_v3", "boot_feedback_v6"),
    ("boot_v3", "boot_v6"),
    ("boot-v3", "boot-v6"),
    ("Boot V3", "Boot V6"),
    ("BootV3", "BootV6"),
    ("Boot-v3", "Boot-v6"),
    ("BOOT V3", "BOOT V6"),
    ("v3 guarded", "v6 guarded"),
    ("V3 guarded", "V6 guarded"),
    ("v3 writer", "v6 writer"),
    ("beta2-01-boot-feedback-v6-focused-test.zip",
     "beta2-01-boot-feedback-v6-recovery-test.zip"),
)
for old, new in replacements:
    text = text.replace(old, new)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "b1872735240584535393be1ada8201213186347940efe4f03a273ac51a3f2d4a",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "2089dc9418a9405b6786b18de9e87df0bda7b431773c3338a0482dad266f1439",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "73a7e4060467e7da7f25a8436876f7463fe3d0c66a2935f0956665021be3f979",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "516a914a390a9c2dea7d025f56e1610d01604ad487d2ed3eded77a27aef9622a",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "0738b5686e54b49b8ccec3b77111d297a01d01a99c27f8ccef32b74aa399f312",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("V6 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-01-boot-feedback-v6-recovery-test.zip",
    "y2-beta2-boot-v6-guarded-writer-package-manifest.json",
    "run_y2_beta2_boot_v6_guarded_writer_offline.py",
    "run_y2_beta2_boot_v6_guarded_flash.py",
    "Launch Y2 Beta2 Boot V6 Guarded Flash.command",
    "Type FLASH BOOT V6",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"V6 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
