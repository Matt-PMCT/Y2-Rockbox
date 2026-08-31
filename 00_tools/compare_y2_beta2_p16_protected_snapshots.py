#!/usr/bin/env python3
"""Compare two private P16 protected-range diagnostic reports."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


RANGE_NAMES = ("PROTECT_F", "PROTECT_S", "EXPDB")
IMMUTABLE_SENTINELS = ("BEFORE_PROTECT_F", "MBR", "EBR1", "EBR2", "SECCFG")
RUNTIME_DEPENDENT_SENTINELS = ("ANDROID_HEAD",)


def load_report(path: Path) -> dict[str, object]:
    report = json.loads(path.read_text(encoding="utf-8"))
    if report.get("status") != "complete-read-only":
        raise RuntimeError(f"snapshot is not complete: {path}")
    return report


def compare(before_path: Path, after_path: Path) -> dict[str, object]:
    before = load_report(before_path)
    after = load_report(after_path)
    before_ranges = {item["name"]: item for item in before["ranges"]}
    after_ranges = {item["name"]: item for item in after["ranges"]}
    if tuple(before_ranges) != RANGE_NAMES or tuple(after_ranges) != RANGE_NAMES:
        raise RuntimeError("protected-range set drifted")
    differences = {
        name: {"before": before_ranges[name]["sha256"],
               "after": after_ranges[name]["sha256"]}
        for name in RANGE_NAMES
        if before_ranges[name]["sha256"] != after_ranges[name]["sha256"]
    }
    before_sentinels = before.get("sentinels", {})
    after_sentinels = after.get("sentinels", {})
    required_sentinels = set(IMMUTABLE_SENTINELS + RUNTIME_DEPENDENT_SENTINELS)
    if not required_sentinels.issubset(before_sentinels) \
            or not required_sentinels.issubset(after_sentinels):
        raise RuntimeError("protected snapshot sentinel set drifted")
    sentinel_differences = {
        name: {"before": before_sentinels[name], "after": after_sentinels[name]}
        for name in IMMUTABLE_SENTINELS
        if after_sentinels[name] != before_sentinels[name]
    }
    if differences or sentinel_differences:
        raise RuntimeError(
            f"protected evidence changed: ranges={differences}, sentinels={sentinel_differences}"
        )
    return {
        "status": "pass-byte-identical-protected-ranges",
        "before": str(before_path.resolve()),
        "after": str(after_path.resolve()),
        "range_sha256": {name: before_ranges[name]["sha256"] for name in RANGE_NAMES},
        "immutable_sentinels": {
            name: before_sentinels[name] for name in IMMUTABLE_SENTINELS
        },
        "runtime_dependent_sentinels_compared": False,
        "runtime_dependent_sentinels": list(RUNTIME_DEPENDENT_SENTINELS),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.before, args.after), indent=2, sort_keys=True))
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"P16 protected snapshot comparison failure: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
