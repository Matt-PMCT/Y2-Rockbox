#!/usr/bin/env python3
"""Validate the minimal V37 recovery-container correction."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STOCK = ROOT / "Y2 - Stock" / "y2_v3.1.7-20260601" / "y2_v3.1.7-20260601"
V36 = ROOT / "12_build_outputs" / "y2-v36-firmware-routes"
OUT = ROOT / "12_build_outputs" / "y2-v37-recovery-container-fix"
ZIP = ROOT / "12_build_outputs" / "y2-v37-recovery-container-fix.zip"
LOG_DIR = ROOT / "Progress logs" / "v37-offline-validation"
JSON_OUT = LOG_DIR / "v37-structural-validation.json"
MD_OUT = LOG_DIR / "v37-structural-validation.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


boot_tools = load_module(
    "v29_boot_tools", ROOT / "00_tools" / "build_y2_v29_firmware_debug_root.py"
)
builder = load_module(
    "v37_builder", ROOT / "00_tools" / "build_y2_v37_recovery_container_fix.py"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def align(value: int, alignment: int) -> int:
    return (value + alignment - 1) // alignment * alignment


def mtk_details(parts: dict) -> dict:
    ramdisk = parts["ramdisk"]
    if len(ramdisk) < 512 or ramdisk[:4] != b"\x88\x16\x88\x58":
        raise RuntimeError("Invalid MTK ramdisk header")
    payload_size = struct.unpack_from("<I", ramdisk, 4)[0]
    payload = ramdisk[512 : 512 + payload_size]
    return {
        "header": ramdisk[:512],
        "payload": payload,
        "label": ramdisk[8:40].split(b"\0", 1)[0].decode("ascii"),
        "cpio": gzip.decompress(payload),
    }


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_members = set(builder.FILES) | {
        "y2-v37-recovery-container-fix.json",
        "y2-v37-recovery-container-fix.md",
    }
    with zipfile.ZipFile(ZIP) as archive:
        members = set(archive.namelist())
        bad_member = archive.testzip()
        member_hashes = {
            name: sha256_bytes(archive.read(name)) for name in sorted(members)
        }
    check("zip_integrity", bad_member is None, {"bad_member": bad_member})
    check("zip_members", members == expected_members, {
        "missing": sorted(expected_members - members),
        "extra": sorted(members - expected_members),
    })
    check(
        "zip_members_match_output",
        all(member_hashes[name] == sha256(OUT / name) for name in members),
        "all ZIP members exactly match the output directory",
    )

    unchanged = set(builder.FILES) - {"recovery.img"}
    changed = [
        name
        for name in builder.FILES
        if (OUT / name).read_bytes() != (V36 / name).read_bytes()
    ]
    check(
        "only_recovery_changed_from_v36",
        changed == ["recovery.img"],
        changed,
    )
    check(
        "all_other_firmware_exact_v36",
        all(sha256(OUT / name) == sha256(V36 / name) for name in unchanged),
        sorted(unchanged),
    )

    v36_data = (V36 / "recovery.img").read_bytes()
    v37_data = (OUT / "recovery.img").read_bytes()
    stock_data = (STOCK / "recovery.img").read_bytes()
    v36_parts = boot_tools.parse_boot_image(v36_data)
    v37_parts = boot_tools.parse_boot_image(v37_data)
    stock_parts = boot_tools.parse_boot_image(stock_data)
    v36_mtk = mtk_details(v36_parts)
    v37_mtk = mtk_details(v37_parts)
    stock_mtk = mtk_details(stock_parts)

    check("v36_fault_reproduced", v36_mtk["label"] == "ROOTFS", v36_mtk["label"])
    check(
        "v37_mtk_label_matches_stock_recovery",
        v37_mtk["label"] == stock_mtk["label"] == "RECOVERY",
        {"v37": v37_mtk["label"], "stock": stock_mtk["label"]},
    )
    check(
        "v37_outer_name_matches_stock_recovery",
        v37_parts["name"] == stock_parts["name"] == b"\0" * 16,
        {
            "v37": v37_parts["name"].hex(),
            "stock": stock_parts["name"].hex(),
        },
    )
    check(
        "v36_payload_preserved_exactly",
        v37_mtk["payload"] == v36_mtk["payload"],
        sha256_bytes(v37_mtk["payload"]),
    )
    check(
        "v36_cpio_preserved_exactly",
        v37_mtk["cpio"] == v36_mtk["cpio"],
        sha256_bytes(v37_mtk["cpio"]),
    )
    check(
        "kernel_preserved",
        v37_parts["kernel"] == v36_parts["kernel"] == stock_parts["kernel"],
        sha256_bytes(v37_parts["kernel"]),
    )
    check(
        "boot_addresses_preserved",
        all(
            v37_parts[key] == v36_parts[key] == stock_parts[key]
            for key in (
                "kernel_addr",
                "ramdisk_addr",
                "second_addr",
                "tags_addr",
                "page_size",
            )
        ),
        {
            key: v37_parts[key]
            for key in (
                "kernel_addr",
                "ramdisk_addr",
                "second_addr",
                "tags_addr",
                "page_size",
            )
        },
    )
    check(
        "recovery_size_unchanged",
        len(v37_data) == len(v36_data),
        {"v36": len(v36_data), "v37": len(v37_data)},
    )
    check(
        "recovery_fits_partition",
        len(v37_data) <= builder.RECOVERY_PARTITION_SIZE,
        {"image": len(v37_data), "partition": builder.RECOVERY_PARTITION_SIZE},
    )

    ramdisk_start = v36_parts["page_size"] + align(
        v36_parts["kernel_size"], v36_parts["page_size"]
    )
    allowed = set(range(48, 64))
    allowed.update(range(576, 608))
    allowed.update(range(ramdisk_start + 8, ramdisk_start + 40))
    diff_offsets = [
        index
        for index, (before, after) in enumerate(zip(v36_data, v37_data))
        if before != after
    ]
    unexpected = [index for index in diff_offsets if index not in allowed]
    check(
        "binary_diff_confined_to_container_identity",
        bool(diff_offsets) and not unexpected,
        {
            "diff_count": len(diff_offsets),
            "first": hex(min(diff_offsets)),
            "last": hex(max(diff_offsets)),
            "unexpected": [hex(value) for value in unexpected],
        },
    )
    check(
        "rockbox_route_still_present",
        b"y2v36rockboxroute" in v37_mtk["cpio"]
        and b"org.rockbox.y2.FIRMWARE_ROUTE" in v37_mtk["cpio"],
        "fixed Rockbox route strings remain in the unchanged V36 cpio",
    )
    check(
        "v37_manifest_matches_image",
        json.loads((OUT / "y2-v37-recovery-container-fix.json").read_text(
            encoding="utf-8"
        ))["fix"]["v37_sha256"] == sha256(OUT / "recovery.img"),
        sha256(OUT / "recovery.img"),
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v37-recovery-container-fix",
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": sha256(ZIP),
        "recovery_sha256": sha256(OUT / "recovery.img"),
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V37 Structural Validation",
        "",
        f"Overall: `{'PASS' if passed else 'FAIL'}`",
        "",
        f"ZIP SHA-256: `{report['zip_sha256']}`",
        "",
        f"Recovery SHA-256: `{report['recovery_sha256']}`",
        "",
        "| Check | Result | Detail |",
        "| --- | --- | --- |",
    ]
    for name, item in checks.items():
        detail = json.dumps(item["detail"], sort_keys=True).replace("|", "\\|")
        lines.append(f"| `{name}` | `{'PASS' if item['passed'] else 'FAIL'}` | {detail} |")
    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": report["zip_sha256"],
        "recovery_sha256": report["recovery_sha256"],
        "json": str(JSON_OUT.relative_to(ROOT)),
        "markdown": str(MD_OUT.relative_to(ROOT)),
    }, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
