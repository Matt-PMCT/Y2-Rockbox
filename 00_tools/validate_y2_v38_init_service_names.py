#!/usr/bin/env python3
"""Validate the V38 Android 4.4 init service-name correction."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import re
import struct
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V37 = ROOT / "12_build_outputs" / "y2-v37-recovery-container-fix"
OUT = ROOT / "12_build_outputs" / "y2-v38-init-service-name-fix"
ZIP = ROOT / "12_build_outputs" / "y2-v38-init-service-name-fix.zip"
LOG_DIR = ROOT / "Progress logs" / "v38-offline-validation"
JSON_OUT = LOG_DIR / "v38-structural-validation.json"
MD_OUT = LOG_DIR / "v38-structural-validation.md"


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
    "v38_builder", ROOT / "00_tools" / "build_y2_v38_init_service_names.py"
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def image_details(path: Path) -> tuple[dict, dict[str, dict], str, bytes]:
    parts = boot_tools.parse_boot_image(path.read_bytes())
    ramdisk = parts["ramdisk"]
    if len(ramdisk) < 512 or ramdisk[:4] != b"\x88\x16\x88\x58":
        raise RuntimeError(f"Invalid MTK ramdisk: {path}")
    payload_size = struct.unpack_from("<I", ramdisk, 4)[0]
    payload = ramdisk[512 : 512 + payload_size]
    cpio = gzip.decompress(payload)
    entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(cpio)
    }
    label = ramdisk[8:40].split(b"\0", 1)[0].decode("ascii")
    return parts, entries, label, cpio


def changed_entry_names(before: dict[str, dict], after: dict[str, dict]) -> list[str]:
    names = set(before) | set(after)
    return sorted(
        name
        for name in names
        if name not in before
        or name not in after
        or before[name]["data"] != after[name]["data"]
        or before[name]["mode"] != after[name]["mode"]
    )


def service_names(rc: bytes) -> list[str]:
    text = rc.decode("utf-8")
    return re.findall(r"^service\s+(\S+)", text, flags=re.MULTILINE)


def main() -> None:
    checks: dict[str, dict] = {}

    def check(name: str, passed: bool, detail) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    expected_members = set(builder.FILES) | {
        "y2-v38-init-service-name-fix.json",
        "y2-v38-init-service-name-fix.md",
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

    changed = [
        name
        for name in builder.FILES
        if (OUT / name).read_bytes() != (V37 / name).read_bytes()
    ]
    check("only_boot_and_recovery_changed", changed == ["boot.img", "recovery.img"], changed)
    unchanged = set(builder.FILES) - {"boot.img", "recovery.img"}
    check(
        "all_other_firmware_exact_v37",
        all(sha256(OUT / name) == sha256(V37 / name) for name in unchanged),
        sorted(unchanged),
    )

    v37_boot, v37_boot_entries, v37_boot_label, _ = image_details(V37 / "boot.img")
    v38_boot, v38_boot_entries, v38_boot_label, _ = image_details(OUT / "boot.img")
    v37_recovery, v37_recovery_entries, v37_recovery_label, _ = image_details(
        V37 / "recovery.img"
    )
    v38_recovery, v38_recovery_entries, v38_recovery_label, _ = image_details(
        OUT / "recovery.img"
    )

    check(
        "mtk_labels_preserved",
        v37_boot_label == v38_boot_label == "ROOTFS"
        and v37_recovery_label == v38_recovery_label == "RECOVERY",
        {"boot": v38_boot_label, "recovery": v38_recovery_label},
    )
    check(
        "kernels_preserved",
        v38_boot["kernel"] == v37_boot["kernel"]
        and v38_recovery["kernel"] == v37_recovery["kernel"],
        {
            "boot": sha256_bytes(v38_boot["kernel"]),
            "recovery": sha256_bytes(v38_recovery["kernel"]),
        },
    )
    check(
        "outer_headers_preserved",
        all(
            v38_boot[key] == v37_boot[key]
            and v38_recovery[key] == v37_recovery[key]
            for key in (
                "kernel_addr",
                "ramdisk_addr",
                "second_addr",
                "tags_addr",
                "page_size",
                "name",
                "cmdline",
            )
        ),
        "addresses, names, command lines, and page sizes match V37",
    )
    check(
        "boot_cpio_scope",
        changed_entry_names(v37_boot_entries, v38_boot_entries) == ["factory_init.rc"],
        changed_entry_names(v37_boot_entries, v38_boot_entries),
    )
    check(
        "recovery_cpio_scope",
        changed_entry_names(v37_recovery_entries, v38_recovery_entries) == ["init.rc"],
        changed_entry_names(v37_recovery_entries, v38_recovery_entries),
    )
    check(
        "normal_stock_init_unchanged",
        v38_boot_entries["init.rc"]["data"] == v37_boot_entries["init.rc"]["data"],
        sha256_bytes(v38_boot_entries["init.rc"]["data"]),
    )
    check(
        "route_script_unchanged",
        v38_boot_entries["sbin/y2v36route.sh"]["data"]
        == v37_boot_entries["sbin/y2v36route.sh"]["data"]
        == v38_recovery_entries["sbin/y2v36route.sh"]["data"]
        == v37_recovery_entries["sbin/y2v36route.sh"]["data"],
        sha256_bytes(v38_recovery_entries["sbin/y2v36route.sh"]["data"]),
    )

    factory_rc = v38_boot_entries["factory_init.rc"]["data"]
    recovery_rc = v38_recovery_entries["init.rc"]["data"]
    check(
        "short_settings_service_exact",
        factory_rc.count(builder.NEW_SETTINGS_SERVICE.encode("ascii")) == 2
        and builder.OLD_SETTINGS_SERVICE.encode("ascii") not in factory_rc,
        {"name": builder.NEW_SETTINGS_SERVICE, "length": len(builder.NEW_SETTINGS_SERVICE)},
    )
    check(
        "short_rockbox_service_exact",
        recovery_rc.count(builder.NEW_ROCKBOX_SERVICE.encode("ascii")) == 2
        and builder.OLD_ROCKBOX_SERVICE.encode("ascii") not in recovery_rc,
        {"name": builder.NEW_ROCKBOX_SERVICE, "length": len(builder.NEW_ROCKBOX_SERVICE)},
    )
    targeted_names = service_names(factory_rc) + service_names(recovery_rc)
    check(
        "all_target_service_names_within_android44_limit",
        all(len(name) <= builder.ANDROID_44_SERVICE_NAME_MAX for name in targeted_names),
        {
            "limit": builder.ANDROID_44_SERVICE_NAME_MAX,
            "maximum_seen": max(map(len, targeted_names)),
            "v38_names": [
                name for name in targeted_names if name.startswith("y2v3")
            ],
        },
    )
    check(
        "rockbox_route_semantics_preserved",
        b"/sbin/y2v36route.sh rockbox" in recovery_rc
        and b"start y2v38rbroute" in recovery_rc,
        "recovery init starts the fixed Rockbox route",
    )
    check(
        "settings_route_semantics_preserved",
        b"/sbin/y2v36route.sh settings" in factory_rc
        and b"start y2v38setroute" in factory_rc,
        "factory init starts the fixed Settings route",
    )
    check(
        "images_fit_partitions",
        (OUT / "boot.img").stat().st_size <= builder.PARTITION_SIZE
        and (OUT / "recovery.img").stat().st_size <= builder.PARTITION_SIZE,
        {
            "boot": (OUT / "boot.img").stat().st_size,
            "recovery": (OUT / "recovery.img").stat().st_size,
            "partition": builder.PARTITION_SIZE,
        },
    )
    manifest = json.loads(
        (OUT / "y2-v38-init-service-name-fix.json").read_text(encoding="utf-8")
    )
    check(
        "manifest_hashes_match",
        all(
            manifest["files"][name]["sha256"] == sha256(OUT / name)
            for name in builder.FILES
        ),
        "all firmware hashes match the V38 manifest",
    )

    passed = all(item["passed"] for item in checks.values())
    report = {
        "build": "y2-v38-init-service-name-fix",
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": sha256(ZIP),
        "boot_sha256": sha256(OUT / "boot.img"),
        "recovery_sha256": sha256(OUT / "recovery.img"),
        "checks": checks,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    JSON_OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Y2 V38 Structural Validation",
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
    print(json.dumps({
        "passed": passed,
        "check_count": len(checks),
        "zip_sha256": report["zip_sha256"],
        "boot_sha256": report["boot_sha256"],
        "recovery_sha256": report["recovery_sha256"],
        "json": str(JSON_OUT.relative_to(ROOT)),
        "markdown": str(MD_OUT.relative_to(ROOT)),
    }, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
