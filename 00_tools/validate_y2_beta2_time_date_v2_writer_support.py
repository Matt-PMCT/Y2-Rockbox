#!/usr/bin/env python3
"""Offline safety gate for time/date V2 writer and launcher."""

from __future__ import annotations

import runpy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "validate_y2_beta2_boot_v3_writer_support.py"
GENERATED = (
    ROOT / "build-intermediates"
    / ".generated-beta2-time-date-v2-writer-validation.py"
)

text = SOURCE.read_text(encoding="utf-8")
replacements = (
    ("beta2-01-boot-feedback-v3-focused-test.zip",
     "beta2-05-time-date-v2-test.zip"),
    ("y2-beta2-boot-v3-guarded-writer-package-manifest.json",
     "y2-beta2-time-date-v2-guarded-writer-package-manifest.json"),
    ("run_y2_beta2_boot_v3_guarded_writer_offline.py",
     "run_y2_beta2_time_date_v2_guarded_writer_offline.py"),
    ("run_y2_beta2_boot_v3_guarded_flash.py",
     "run_y2_beta2_time_date_v2_guarded_flash.py"),
    ("Launch Y2 Beta2 Boot V3 Guarded Flash.command",
     "Launch Y2 Beta2 Time Date V2 Guarded Flash.command"),
    ("beta2-01-boot-v3-writer-validation.json",
     "beta2-05-time-date-v2-writer-validation.json"),
    ("boot-feedback v3", "time/date V2"),
    ("boot-feedback-v3", "time-date-v2"),
    ("boot_feedback_v3", "time_date_v2"),
    ("boot_v3", "time_date_v2"),
    ("boot-v3", "time-date-v2"),
    ("Boot V3", "Time Date V2"),
    ("Boot v3", "Time/date V2"),
    ("BootV3", "TimeDateV2"),
    ("Boot-v3", "Time-Date-V2"),
    ("BOOT V3", "TIME DATE V2"),
    ("BOOT-V3", "TIME-DATE-V2"),
    ("FLASH BOOT V3", "FLASH TIME DATE V2"),
)
for old, new in replacements:
    text = text.replace(old, new)

hashes = {
    "359bcabf54482b49004af6239769f8e2fd769f3065e191a86be7d09b5fbd374b":
        "70f66416d5614dbaa23e78e31e388f901dc0c40b7a03ab38242bc82f379833ef",
    "1edc28b0a5d22d3443e05aeb781de8636904f3df64e07929823447d3cf7b371c":
        "fd4506355d6cff3002857febe59c9381eee4a74db9c9e01a95e59bd4522cee23",
    "160dab7e00e050b830504106b304f5c0533ea81d5d0ad787b616ebb31e364452":
        "5d64ae8a4bf09f26b5a6ab579e0ebd63043721a5c60ed3cbe0439a007f27a39f",
    "0c9be13fa05518891791d67d2fa5cb3e47218b4cd6d510e1602afe06cf5680ca":
        "628e72711025afc0e17adf62ebebb8e426332d98b339dc90e24e434a6109d9a6",
    "291be61c16cdb4fad5fb5ad2856eccc3fb9cd8e9ff645876168cdf67e458a84a":
        "73b8b179377a673d11f551041139ce6e27f0386066f02459981f2657ab99b359",
}
for old, new in hashes.items():
    if old not in text:
        raise SystemExit("time/date V2 validation hash anchor drifted: " + old)
    text = text.replace(old, new)

required = (
    "beta2-05-time-date-v2-test.zip",
    "y2-beta2-time-date-v2-guarded-writer-package-manifest.json",
    "run_y2_beta2_time_date_v2_guarded_writer_offline.py",
    "run_y2_beta2_time_date_v2_guarded_flash.py",
    "Launch Y2 Beta2 Time Date V2 Guarded Flash.command",
    "Type FLASH TIME DATE V2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"time/date V2 writer validation anchors drifted: {missing}")
GENERATED.write_text(text, encoding="utf-8")
runpy.run_path(str(GENERATED), run_name="__main__")
