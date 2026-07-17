#!/usr/bin/env python3
"""Structurally validate the V44 non-stopping route-guard package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V43 = ROOT / "12_build_outputs" / "y2-v43-stock-power-isolation"
OUT = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard"
ZIP = ROOT / "12_build_outputs" / "y2-v44-nonstopping-route-guard.zip"
LOG_DIR = ROOT / "Progress logs" / "v44-offline-validation"
JSON_OUT = LOG_DIR / "v44-structural-validation.json"
MD_OUT = LOG_DIR / "v44-structural-validation.md"
EXTRACTED_GUARD = LOG_DIR / "y2v44routeguard-extracted.sh"
PARTITION_SIZE = 16 * 1024 * 1024


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load_module(
    "v44_builder", ROOT / "00_tools" / "build_y2_v44_nonstopping_route_guard.py"
)
v43_validator = load_module(
    "v43_validator", ROOT / "00_tools" / "validate_y2_v43_stock_power_isolation.py"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def image_parts(path: Path) -> tuple[dict, dict[str, dict]]:
    data = path.read_bytes()
    parts = builder.boot_tools.parse_boot_image(data)
    _, cpio, label = builder.v40_builder.v39_builder.parse_mtk_ramdisk(parts["ramdisk"])
    entries = {
        entry["name"]: entry for entry in builder.boot_tools.parse_cpio_newc(cpio)
    }
    parts["mtk_label"] = label
    return parts, entries


def changed_entries(before: dict[str, dict], after: dict[str, dict]) -> list[str]:
    names = set(before) | set(after)
    changed = []
    for name in sorted(names):
        left = before.get(name)
        right = after.get(name)
        if left is None or right is None:
            changed.append(name)
            continue
        fields = ("mode", "uid", "gid", "nlink", "mtime", "data")
        if any(left[field] != right[field] for field in fields):
            changed.append(name)
    return changed


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_members = set(builder.FILES) | {
        "y2-v44-nonstopping-route-guard.json",
        "y2-v44-nonstopping-route-guard.md",
    }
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

    changed = [
        name for name in builder.FILES if sha256(OUT / name) != sha256(V43 / name)
    ]
    check("only_boot_and_recovery_changed_from_v43", changed == ["boot.img", "recovery.img"], changed)
    unchanged = set(builder.FILES) - {"boot.img", "recovery.img"}
    check(
        "all_other_firmware_exact_v43",
        all(sha256(OUT / name) == sha256(V43 / name) for name in unchanged),
        sorted(unchanged),
    )
    check(
        "v43_system_exact",
        sha256(OUT / "system.img") == sha256(V43 / "system.img"),
        sha256(OUT / "system.img"),
    )
    chunk_counts, block_size, total_chunks = (
        v43_validator.v42_validator.v41_validator.v40_validator.v39_validator.sparse_chunk_types(
            OUT / "system.img"
        )
    )
    check(
        "system_sparse_no_fill_chunks",
        0xCAC2 not in chunk_counts and set(chunk_counts).issubset({0xCAC1, 0xCAC3}),
        {
            "chunk_counts": {hex(key): value for key, value in chunk_counts.items()},
            "block_size": block_size,
            "total_chunks": total_chunks,
        },
    )
    check(
        "boot_recovery_fit_partitions",
        (OUT / "boot.img").stat().st_size <= PARTITION_SIZE
        and (OUT / "recovery.img").stat().st_size <= PARTITION_SIZE,
        {
            "boot": (OUT / "boot.img").stat().st_size,
            "recovery": (OUT / "recovery.img").stat().st_size,
            "partition": PARTITION_SIZE,
        },
    )

    image_reports = {}
    for image_name, rc_name, route_service in (
        ("boot.img", "factory_init.rc", "y2v38setroute"),
        ("recovery.img", "init.rc", "y2v38rbroute"),
    ):
        old_parts, old_entries = image_parts(V43 / image_name)
        new_parts, new_entries = image_parts(OUT / image_name)
        delta = changed_entries(old_entries, new_entries)
        guard = new_entries[builder.ROUTE_GUARD_PATH]["data"]
        hook = (
            f"on property:sys.boot_completed=1\n"
            f"    start y2v40routeguard\n"
            f"    start {route_service}"
        ).encode("ascii")
        image_reports[image_name] = {
            "changed_entries": delta,
            "kernel_unchanged": new_parts["kernel"] == old_parts["kernel"],
            "label": new_parts["mtk_label"],
        }
        check(
            f"{image_name}_only_guard_script_changed",
            delta == [builder.ROUTE_GUARD_PATH],
            delta,
        )
        check(
            f"{image_name}_kernel_and_route_hook_preserved",
            new_parts["kernel"] == old_parts["kernel"]
            and new_parts["mtk_label"] == old_parts["mtk_label"]
            and new_entries[rc_name]["data"].count(hook) == 1,
            image_reports[image_name],
        )
        check(
            f"{image_name}_nonstopping_guard_exact",
            guard == builder.NONSTOPPING_GUARD_SCRIPT.encode("ascii"),
            sha256_bytes(guard),
        )
        check(
            f"{image_name}_no_package_state_mutation",
            b"am force-stop" not in guard
            and b"force-stop" not in guard
            and b"pm disable" not in guard
            and b"set-stopped-state" not in guard,
            "guard contains no command that changes package stopped/enabled state",
        )
        check(
            f"{image_name}_exact_process_kill_scope",
            b'"$STOCK_PACKAGE"|"$STOCK_PACKAGE":*)' in guard
            and b'kill -9 "$PID"' in guard
            and b"ps | while read USER PID PPID VSIZE RSS WCHAN PC STATE NAME REST" in guard,
            "only the exact stock process name and its colon-suffixed child processes are killed",
        )
        check(
            f"{image_name}_fixed_route_guard",
            b"rockbox|settings" in guard
            and b'while [ "`getprop "$ROUTE_PROPERTY"`" = "$ROUTE" ]' in guard
            and b"guard=refused" in guard,
            "guard refuses stock/unknown routes and exits if the fixed route changes",
        )

    boot_parts, boot_entries = image_parts(OUT / "boot.img")
    stock_init = boot_entries["init.rc"]["data"]
    check(
        "normal_stock_init_has_no_route_guard",
        b"y2v40routeguard" not in stock_init
        and b"force-stop" not in stock_init
        and b"setprop y2.firmware.route stock" in stock_init,
        "normal no-key init publishes stock and never starts the alternate-route guard",
    )
    check(
        "extracted_guard_matches_both_images",
        EXTRACTED_GUARD.read_bytes() == builder.NONSTOPPING_GUARD_SCRIPT.encode("ascii")
        and boot_entries[builder.ROUTE_GUARD_PATH]["data"]
        == builder.NONSTOPPING_GUARD_SCRIPT.encode("ascii")
        and new_entries[builder.ROUTE_GUARD_PATH]["data"]
        == builder.NONSTOPPING_GUARD_SCRIPT.encode("ascii"),
        "reviewable extracted guard is exact; POSIX shell syntax check passed",
    )

    manifest = json.loads(
        (OUT / "y2-v44-nonstopping-route-guard.json").read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V44 manifest",
    )
    check(
        "manifest_requires_clean_stock_baseline",
        manifest["base"] == "y2-v43-stock-power-isolation"
        and "Restore official stock" in manifest["recovery_precondition"]
        and "does not attempt to repair" in manifest["recovery_precondition"],
        manifest["recovery_precondition"],
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v44-nonstopping-route-guard",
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
        "# Y2 V44 Structural Validation",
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
