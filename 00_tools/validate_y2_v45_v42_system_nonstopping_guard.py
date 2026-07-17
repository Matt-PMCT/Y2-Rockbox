#!/usr/bin/env python3
"""Validate the V45 V42-system/V44-guard regression-isolation package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V42 = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb"
V44 = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard"
OUT = ROOT / "12_build_outputs" / "y2-v45-v42-system-nonstopping-guard"
ZIP = ROOT / "12_build_outputs" / "y2-v45-v42-system-nonstopping-guard.zip"
LOG_DIR = ROOT / "Progress logs" / "v45-offline-validation"
JSON_OUT = LOG_DIR / "v45-structural-validation.json"
MD_OUT = LOG_DIR / "v45-structural-validation.md"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v45_builder",
    ROOT / "00_tools" / "build_y2_v45_v42_system_nonstopping_guard.py",
)
v44_validator = load_module(
    "v44_validator",
    ROOT / "00_tools" / "validate_y2_v44_nonstopping_route_guard.py",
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
    with zipfile.ZipFile(ZIP) as archive:
        members = set(archive.namelist())
        bad_member = archive.testzip()
        member_hashes = {
            name: sha256_bytes(archive.read(name)) for name in sorted(members)
        }
    check("zip_integrity", bad_member is None, {"bad_member": bad_member})
    check(
        "zip_members",
        members == expected_members,
        {
            "missing": sorted(expected_members - members),
            "extra": sorted(members - expected_members),
        },
    )
    check(
        "zip_members_match_output",
        all(member_hashes[name] == sha256(OUT / name) for name in members),
        "all ZIP members exactly match the output directory",
    )

    changed_from_v42 = [
        name for name in builder.FILES if sha256(OUT / name) != sha256(V42 / name)
    ]
    changed_from_v44 = [
        name for name in builder.FILES if sha256(OUT / name) != sha256(V44 / name)
    ]
    check(
        "only_boot_and_recovery_changed_from_v42",
        changed_from_v42 == ["boot.img", "recovery.img"],
        changed_from_v42,
    )
    check(
        "only_system_changed_from_v44",
        changed_from_v44 == ["system.img"],
        changed_from_v44,
    )
    check(
        "system_is_exact_v42",
        sha256(OUT / "system.img") == sha256(V42 / "system.img"),
        sha256(OUT / "system.img"),
    )
    check(
        "boot_and_recovery_are_exact_v44",
        all(sha256(OUT / name) == sha256(V44 / name) for name in ("boot.img", "recovery.img")),
        {
            name: sha256(OUT / name) for name in ("boot.img", "recovery.img")
        },
    )

    stable = set(builder.FILES) - {"boot.img", "recovery.img", "system.img"}
    check(
        "all_other_firmware_identical_across_v42_v44_v45",
        all(
            sha256(OUT / name) == sha256(V42 / name) == sha256(V44 / name)
            for name in stable
        ),
        sorted(stable),
    )

    chunk_counts, block_size, total_chunks = (
        v44_validator.v43_validator.v42_validator.v41_validator.v40_validator.v39_validator.sparse_chunk_types(
            OUT / "system.img"
        )
    )
    check(
        "v42_system_sparse_no_fill_chunks",
        0xCAC2 not in chunk_counts and set(chunk_counts).issubset({0xCAC1, 0xCAC3}),
        {
            "chunk_counts": {hex(key): value for key, value in chunk_counts.items()},
            "block_size": block_size,
            "total_chunks": total_chunks,
        },
    )

    image_reports = {}
    for image_name, rc_name, route_service in (
        ("boot.img", "factory_init.rc", "y2v38setroute"),
        ("recovery.img", "init.rc", "y2v38rbroute"),
    ):
        old_parts, old_entries = v44_validator.image_parts(V42 / image_name)
        new_parts, new_entries = v44_validator.image_parts(OUT / image_name)
        delta = v44_validator.changed_entries(old_entries, new_entries)
        guard = new_entries[builder.v44_builder.ROUTE_GUARD_PATH]["data"]
        hook = (
            f"on property:sys.boot_completed=1\n"
            f"    start y2v40routeguard\n"
            f"    start {route_service}"
        ).encode("ascii")
        image_reports[image_name] = {
            "changed_entries_from_v42": delta,
            "kernel_unchanged": new_parts["kernel"] == old_parts["kernel"],
            "label": new_parts["mtk_label"],
        }
        check(
            f"{image_name}_only_guard_changed_from_v42",
            delta == [builder.v44_builder.ROUTE_GUARD_PATH],
            delta,
        )
        check(
            f"{image_name}_exact_v44_nonstopping_guard",
            guard == builder.v44_builder.NONSTOPPING_GUARD_SCRIPT.encode("ascii")
            and b"force-stop" not in guard
            and b"set-stopped-state" not in guard,
            sha256_bytes(guard),
        )
        check(
            f"{image_name}_kernel_label_and_route_hook_preserved",
            new_parts["kernel"] == old_parts["kernel"]
            and new_parts["mtk_label"] == old_parts["mtk_label"]
            and new_entries[rc_name]["data"].count(hook) == 1,
            image_reports[image_name],
        )

    _, boot_entries = v44_validator.image_parts(OUT / "boot.img")
    stock_init = boot_entries["init.rc"]["data"]
    check(
        "normal_stock_init_never_starts_guard",
        b"y2v40routeguard" not in stock_init
        and b"force-stop" not in stock_init
        and b"setprop y2.firmware.route stock" in stock_init,
        "normal no-key init selects stock and contains no alternate-route guard hook",
    )

    manifest = json.loads((OUT / builder.REPORT_JSON).read_text(encoding="utf-8"))
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V45 manifest",
    )
    check(
        "manifest_encodes_physical_boundary",
        manifest["composition"]["system"] == "exact V42 system.img"
        and "official stock" in manifest["test_boundary"]
        and "Do not run Rockbox" in manifest["test_boundary"],
        manifest["test_boundary"],
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v45-v42-system-nonstopping-guard",
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": sha256(ZIP),
        "system_sha256": sha256(OUT / "system.img"),
        "boot_sha256": sha256(OUT / "boot.img"),
        "recovery_sha256": sha256(OUT / "recovery.img"),
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V45 Structural Validation",
        "",
        f"Overall: `{'PASS' if passed else 'FAIL'}`",
        "",
        f"ZIP SHA-256: `{report['zip_sha256']}`",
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
                "recovery_sha256": report["recovery_sha256"],
                "system_sha256": report["system_sha256"],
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
