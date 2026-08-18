#!/usr/bin/env python3
"""Offline safety gate for time/date V1 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-time-date-v1-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-05-time-date-v1-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-time-date-v1-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_time_date_v1_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_time_date_v1_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Time Date V1 Guarded Flash.command"),
    ("beta2-01-boot-v3-writer-validation.json",
     "beta2-05-time-date-v1-writer-validation.json"),
    ("boot-feedback v3", "time/date V1"),
    ("boot-feedback-v3", "time-date-v1"),
    ("boot_feedback_v3", "time_date_v1"),
    ("boot_v3", "time_date_v1"),
    ("boot-v3", "time-date-v1"),
    ("Boot V3", "Time Date V1"),
    ("Boot v3", "Time/date V1"),
    ("BootV3", "TimeDateV1"),
    ("Boot-v3", "Time-Date-V1"),
    ("BOOT V3", "TIME DATE V1"),
    ("BOOT-V3", "TIME-DATE-V1"),
    ("FLASH BOOT V3", "FLASH TIME DATE V1"),
)
for old, new in replacements:
    text = text.replace(old, new)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "ae3c8e343b511eda6b695c0cb003e075b9ad2bc031df626287d455c0deaac22b",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "179d95ebdfaee5cddb10e60fa721fd0f9ff972391b3420cc7e1ea1095b382ed0",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "d6751417989f08599b45354eeab5d662cfae5ce54fab6ce1832d63d5d4dd9e6b",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "8d9d04cab65e163d57e401e1d2069a8a20358edb228ea246665144122c3ed2a9",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "293035e26e6fbd45ecfbe9d4f19e20b8bea6ce11e675bf1f4a5d52f78045e892",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("time/date V1 validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-05-time-date-v1-test.zip",
    "y2-beta2-time-date-v1-guarded-writer-package-manifest.json",
    "run_y2_beta2_time_date_v1_guarded_writer_offline.py",
    "run_y2_beta2_time_date_v1_guarded_flash.py",
    "Launch Y2 Beta2 Time Date V1 Guarded Flash.command",
    "Type FLASH TIME DATE V1",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"time/date V1 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
