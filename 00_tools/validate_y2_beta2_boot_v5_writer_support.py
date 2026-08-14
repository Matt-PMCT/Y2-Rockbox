#!/usr/bin/env python3
"""Offline safety gate for the boot-feedback v5 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = ROOT / "build-intermediates" / ".generated-beta2-boot-v5-writer-validation.py"

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("boot-feedback v3", "boot-feedback v5"),
    ("boot-feedback-v3", "boot-feedback-v5"),
    ("boot_feedback_v3", "boot_feedback_v5"),
    ("boot_v3", "boot_v5"),
    ("boot-v3", "boot-v5"),
    ("Boot V3", "Boot V5"),
    ("BootV3", "BootV5"),
    ("Boot-v3", "Boot-v5"),
    ("BOOT V3", "BOOT V5"),
    ("v3 guarded", "v5 guarded"),
    ("V3 guarded", "V5 guarded"),
    ("v3 writer", "v5 writer"),
)
for old, new in replacements:
    text = text.replace(old, new)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "d357f22b7c2900de98771d8fa5b85997998a37d287bf611152a5ac4b3d620d93",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "0f7d5d5e940dcef1587a6050723c774a024e08c4efe69f9be38505be912426ea",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "99485b4d6f87bd65e8ec3442a35539ab4dff1991a822619678c1a1b91eb96ad7",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "c9d48d253352140f9650c105dddb25590e249fe70b8d88a3775cef1f67761a18",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "0431de3baf6e7e1c8944481786ce352e129560d066d3283df1d1bd5231e58b1f",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("V5 writer validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-01-boot-feedback-v5-focused-test.zip",
    "y2-beta2-boot-v5-guarded-writer-package-manifest.json",
    "run_y2_beta2_boot_v5_guarded_writer_offline.py",
    "run_y2_beta2_boot_v5_guarded_flash.py",
    "Launch Y2 Beta2 Boot V5 Guarded Flash.command",
    "Type FLASH BOOT V5",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"V5 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
