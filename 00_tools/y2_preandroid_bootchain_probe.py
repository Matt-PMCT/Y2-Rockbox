#!/usr/bin/env python3
"""
Build a narrow Y2 v26 pre-Android boot-chain probe bundle.

This is intentionally read-only. It fingerprints the stock preloader/LK images
and extracts early boot/key/USB mode hints so the next physical test can focus
on literal powered-off button holds before Android exists.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Dict, Iterable, List


DEFAULT_STOCK = Path("Y2 - Stock") / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
KEYWORDS = [
    "boot",
    "brom",
    "download",
    "factory",
    "fastboot",
    "gpio",
    "home",
    "kpd",
    "key",
    "lk",
    "meta",
    "mode",
    "pmic",
    "power",
    "pwr",
    "recovery",
    "uart",
    "usb",
    "vcom",
    "vol",
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def ascii_strings(data: bytes, min_len: int = 4) -> Iterable[Dict[str, object]]:
    start = None
    buf = bytearray()
    for offset, byte in enumerate(data):
        if 32 <= byte <= 126:
            if start is None:
                start = offset
            buf.append(byte)
            continue
        if start is not None and len(buf) >= min_len:
            yield {"offset": start, "text": buf.decode("ascii", errors="replace")}
        start = None
        buf = bytearray()
    if start is not None and len(buf) >= min_len:
        yield {"offset": start, "text": buf.decode("ascii", errors="replace")}


def interesting_strings(path: Path) -> List[Dict[str, object]]:
    data = path.read_bytes()
    hits: List[Dict[str, object]] = []
    pattern = re.compile("|".join(re.escape(k) for k in KEYWORDS), re.IGNORECASE)
    for item in ascii_strings(data):
        text = str(item["text"])
        if pattern.search(text):
            hits.append(item)
    return hits


def write_text_report(report: Dict[str, object], output: Path) -> None:
    lines: List[str] = []
    lines.append("# Y2 v26 Pre-Android Boot-Chain Probe")
    lines.append("")
    lines.append("Purpose: start button detection at the pre-Android boot chain, beginning with preloader-level evidence.")
    lines.append("")
    lines.append("This bundle does not patch or replace `preloader_eastaeon82_wet_kk.bin`.")
    lines.append("The preloader is the earliest mutable stage and must not be modified until the stock image has a reversible key path identified.")
    lines.append("")
    lines.append("## Images")
    for name, info in report["images"].items():
        lines.append(f"- `{name}`: size={info['size']} sha256={info['sha256']}")
    lines.append("")
    lines.append("## Physical Test Matrix")
    lines.append("Use a powered-off Y2 and watch Windows Device Manager / USB device changes.")
    lines.append("")
    lines.append("- No button held while connecting USB")
    lines.append("- MENU held before connecting USB, keep holding for 10 seconds")
    lines.append("- Centre held before connecting USB, keep holding for 10 seconds")
    lines.append("- Left held before connecting USB, keep holding for 10 seconds")
    lines.append("- Right held before connecting USB, keep holding for 10 seconds")
    lines.append("- Play held before connecting USB, keep holding for 10 seconds")
    lines.append("- Volume Down held before connecting USB, keep holding for 10 seconds")
    lines.append("")
    lines.append("Record for each case:")
    lines.append("- USB VID/PID")
    lines.append("- COM port name if one appears")
    lines.append("- Whether it stays in BROM/PreLoader/DA, boots Android, or powers off")
    lines.append("- Whether the screen changes before Android starts")
    lines.append("- Whether the normal Y2 FAT/SD volumes mount")
    lines.append("")
    lines.append("Known prior signal: Volume Down while connecting powered-off exposed BROM as `VID_0E8D&PID_0003`.")
    lines.append("")
    lines.append("## String Hints")
    for image_name, hits in report["interesting_strings"].items():
        lines.append(f"### {image_name}")
        if not hits:
            lines.append("- No keyword string hits.")
            continue
        for hit in hits[:120]:
            lines.append(f"- `0x{hit['offset']:08x}` {hit['text']}")
        if len(hits) > 120:
            lines.append(f"- ... {len(hits) - 120} more hits in JSON report")
        lines.append("")
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", type=Path, default=DEFAULT_STOCK)
    parser.add_argument("--out", type=Path, default=Path("12_build_outputs") / "y2-v26-preandroid-bootchain-probe")
    args = parser.parse_args()

    stock = args.stock
    required = {
        "preloader_eastaeon82_wet_kk.bin": stock / "preloader_eastaeon82_wet_kk.bin",
        "lk.bin": stock / "lk.bin",
        "boot.img": stock / "boot.img",
        "MT6582_Android_scatter.txt": stock / "MT6582_Android_scatter.txt",
    }
    missing = [str(path) for path in required.values() if not path.exists()]
    if missing:
        raise SystemExit("Missing required stock files: " + ", ".join(missing))

    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    report: Dict[str, object] = {"stock_root": str(stock), "images": {}, "interesting_strings": {}}
    for name, path in required.items():
        dest = out / name
        dest.write_bytes(path.read_bytes())
        report["images"][name] = {"size": path.stat().st_size, "sha256": sha256(path)}
        if name.endswith(".bin") or name == "boot.img":
            report["interesting_strings"][name] = interesting_strings(path)

    json_path = out / "y2-v26-preandroid-bootchain-probe.json"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_text_report(report, out / "y2-v26-preandroid-bootchain-probe.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
