#!/usr/bin/env python3
"""Validate V49 as official stock with the exact V42 boot+system pair."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v49-offline-validation"
JSON_OUT = LOG_DIR / "v49-structural-validation.json"
MD_OUT = LOG_DIR / "v49-structural-validation.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v49_builder",
    ROOT / "00_tools" / "build_y2_v49_full_stock_v42_boot_system_pair.py",
)
generic = load_module("y2_firmware_validator", ROOT / "00_tools" / "y2_firmware_validator.py")
v47_validator = load_module(
    "v47_validator_base",
    ROOT / "00_tools" / "validate_y2_v47_full_stock_v42_system_isolation.py",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_members = set(builder.FILES) | {builder.REPORT_JSON, builder.REPORT_MD}
    with zipfile.ZipFile(builder.ZIP) as archive:
        names = archive.namelist()
        members = set(names)
        bad_member = archive.testzip()
        member_hashes = {name: sha256_bytes(archive.read(name)) for name in members}
    check("zip_integrity", bad_member is None, {"bad_member": bad_member})
    check("zip_has_no_duplicate_members", len(names) == len(members), names)
    check(
        "zip_members_exact",
        members == expected_members,
        {"missing": sorted(expected_members - members), "extra": sorted(members - expected_members)},
    )
    check(
        "zip_members_match_output",
        all(member_hashes[name] == sha256(builder.OUT / name) for name in members),
        "all ZIP members exactly match the output directory",
    )
    changed_vs_official = [
        name
        for name in builder.FILES
        if sha256(builder.OUT / name) != sha256(builder.OFFICIAL / name)
    ]
    check(
        "only_boot_and_system_differ_from_official",
        changed_vs_official == ["boot.img", "system.img"],
        changed_vs_official,
    )
    check(
        "boot_is_exact_verified_v42",
        sha256(builder.OUT / "boot.img") == builder.EXPECTED_V42_BOOT_SHA256,
        sha256(builder.OUT / "boot.img"),
    )
    check(
        "system_is_exact_verified_v42",
        sha256(builder.OUT / "system.img") == builder.EXPECTED_V42_SYSTEM_SHA256,
        sha256(builder.OUT / "system.img"),
    )
    check(
        "official_boot_and_system_references_verified",
        sha256(builder.OFFICIAL / "boot.img") == builder.EXPECTED_OFFICIAL_BOOT_SHA256
        and sha256(builder.OFFICIAL / "system.img")
        == builder.EXPECTED_OFFICIAL_SYSTEM_SHA256,
        {
            "boot": sha256(builder.OFFICIAL / "boot.img"),
            "system": sha256(builder.OFFICIAL / "system.img"),
        },
    )
    check(
        "all_other_files_are_exact_official",
        all(
            sha256(builder.OUT / name) == sha256(builder.OFFICIAL / name)
            for name in builder.FILES
            if name not in {"boot.img", "system.img"}
        ),
        [name for name in builder.FILES if name not in {"boot.img", "system.img"}],
    )
    check(
        "v42_source_zip_verified",
        sha256(builder.V42_ZIP) == builder.EXPECTED_V42_ZIP_SHA256,
        sha256(builder.V42_ZIP),
    )

    scatter = generic.parse_scatter(builder.OUT / "MT6582_Android_scatter.txt")
    boot_partition_size = int(scatter["BOOTIMG"]["partition_size"])
    android_partition_size = int(scatter["ANDROID"]["partition_size"])
    layout = v47_validator.sparse_layout(builder.OUT / "system.img")
    check(
        "v42_boot_fits_official_partition",
        (builder.OUT / "boot.img").stat().st_size <= boot_partition_size,
        {
            "boot_size": (builder.OUT / "boot.img").stat().st_size,
            "partition_size": boot_partition_size,
        },
    )
    check(
        "v42_system_sparse_layout_valid",
        layout["major"] == 1
        and set(layout["chunk_counts"]).issubset({"0xcac1", "0xcac3"})
        and "0xcac1" in layout["chunk_counts"],
        layout,
    )
    check(
        "v42_system_fits_official_partition",
        layout["expanded_size"] <= android_partition_size,
        {
            "expanded_size": layout["expanded_size"],
            "partition_size": android_partition_size,
        },
    )
    check(
        "scatter_lk_and_recovery_are_exact_official",
        all(
            sha256(builder.OUT / name) == sha256(builder.OFFICIAL / name)
            for name in ("MT6582_Android_scatter.txt", "lk.bin", "recovery.img")
        ),
        {
            name: sha256(builder.OUT / name)
            for name in ("MT6582_Android_scatter.txt", "lk.bin", "recovery.img")
        },
    )
    manifest = json.loads((builder.OUT / builder.REPORT_JSON).read_text(encoding="utf-8"))
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(builder.OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the manifest",
    )
    check(
        "manifest_encodes_pair_and_safety",
        manifest["composition"]["changed_files_vs_official"]
        == ["boot.img", "system.img"]
        and "Download Only" in manifest["flash_safety"]
        and "Never" in manifest["flash_safety"]
        and "official-stock baseline" in manifest["physical_boundary"]
        and "do not run Rockbox" in manifest["physical_boundary"],
        {
            "composition": manifest["composition"],
            "flash_safety": manifest["flash_safety"],
            "physical_boundary": manifest["physical_boundary"],
        },
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v49-full-stock-v42-boot-system-pair",
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": sha256(builder.ZIP),
        "boot_sha256": sha256(builder.OUT / "boot.img"),
        "system_sha256": sha256(builder.OUT / "system.img"),
        "changed_files_vs_official": changed_vs_official,
        "sparse_layout": layout,
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V49 Structural Validation",
        "",
        f"Overall: `{'PASS' if passed else 'FAIL'}`",
        "",
        f"ZIP SHA-256: `{report['zip_sha256']}`",
        "",
        f"Changed files versus official stock: `{', '.join(changed_vs_official)}`",
        "",
        "| Check | Result | Detail |",
        "| --- | --- | --- |",
    ]
    for name, item in checks.items():
        detail = json.dumps(item["detail"], sort_keys=True).replace("|", "\\|")
        lines.append(f"| `{name}` | `{'PASS' if item['passed'] else 'FAIL'}` | {detail} |")
    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(
        json.dumps(
            {
                "passed": passed,
                "check_count": len(checks),
                "zip_sha256": report["zip_sha256"],
                "boot_sha256": report["boot_sha256"],
                "system_sha256": report["system_sha256"],
                "changed_files_vs_official": changed_vs_official,
                "json": str(JSON_OUT.relative_to(ROOT)),
                "markdown": str(MD_OUT.relative_to(ROOT)),
            },
            indent=2,
        )
    )
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
