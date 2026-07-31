#!/usr/bin/env python3
"""Build the local-only V93 Innioasis updater package."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "00_tools" / "build_y2_v92_innioasis_updater_full.py"

text = SOURCE.read_text(encoding="utf-8")
text = text.replace("runtime_repair", "runtime_fixes")
text = text.replace("runtime-repair", "runtime-fixes")
text = text.replace("v92", "v93").replace("V92", "V93")
text = text.replace(
    "Y2_V93_RUNTIME_REPAIR_BUILD_AND_TEST.md",
    "Y2_V93_RUNTIME_FIXES_BUILD_AND_TEST.md",
)

exec(compile(text, str(SOURCE), "exec"), globals())
