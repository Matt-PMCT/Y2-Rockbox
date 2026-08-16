#!/usr/bin/env python3
"""Validate the offline-only V96 full firmware package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = ROOT / "Progress logs" / "v96-package-offline-validation"
BUILDER_PATH = ROOT / "00_tools" / "build_y2_v96_innioasis_updater_full.py"
BINARY_VALIDATOR = ROOT / "00_tools" / "validate_y2_v96_save_readiness.py"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("v96_full_builder", BUILDER_PATH)


def sha256(data_or_path) -> str:
    digest = hashlib.sha256()
    if isinstance(data_or_path, (bytes, bytearray)):
        digest.update(data_or_path)
    else:
        with Path(data_or_path).open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    binary_gate = subprocess.run(
        ["python3", str(BINARY_VALIDATOR)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    check(
        "v96_source_and_binary_gate",
        binary_gate.returncode == 0 and "Checks: 10/10 passed" in binary_gate.stdout,
        binary_gate.stdout.strip(),
    )

    check(
        "pinned_inputs",
        sha256(builder.BASE) == builder.BASE_SHA256
        and sha256(builder.V96_SYSTEM) == builder.V96_SYSTEM_SHA256
        and sha256(builder.V96_APK) == builder.V96_APK_SHA256
        and sha256(builder.V96_BROKER) == builder.V96_BROKER_SHA256,
        {
            "base": sha256(builder.BASE),
            "system": sha256(builder.V96_SYSTEM),
            "apk": sha256(builder.V96_APK),
            "broker": sha256(builder.V96_BROKER),
        },
    )

    expected_names = {
        *builder.FIRMWARE_FILES,
        "V96-READ-ME-FIRST.txt",
        "y2-v96-save-readiness-innioasis-full.json",
    }
    with zipfile.ZipFile(builder.OUT) as archive:
        package_bad = archive.testzip()
        infos = archive.infolist()
        names = archive.namelist()
        data = {name: archive.read(name) for name in names}
    check(
        "package_crc_and_exact_members",
        package_bad is None
        and len(names) == len(set(names))
        and set(names) == expected_names,
        {"crc": package_bad, "members": len(names)},
    )
    check(
        "deterministic_zip_metadata",
        names == sorted(expected_names)
        and all(info.date_time == builder.ZIP_TIMESTAMP for info in infos)
        and all(info.external_attr >> 16 == 0o644 for info in infos),
        {
            "sorted": names == sorted(expected_names),
            "timestamp": list(builder.ZIP_TIMESTAMP),
            "mode": "0644",
        },
    )

    with zipfile.ZipFile(builder.BASE) as archive:
        base = {
            name: archive.read(name)
            for name in builder.FIRMWARE_FILES
        }
    changed = [
        name for name in builder.FIRMWARE_FILES
        if data[name] != base[name]
    ]
    check(
        "only_system_changed_from_accepted_v88",
        changed == ["system.img"],
        changed,
    )
    check(
        "package_contains_exact_v96_system",
        data["system.img"] == builder.V96_SYSTEM.read_bytes(),
        sha256(data["system.img"]),
    )

    selected = builder.v90.v88.v87.v86.v85.parse_selected(
        data["MT6582_Android_scatter.txt"])
    check(
        "exact_complete_partition_selection",
        selected == builder.EXPECTED_SELECTED
        and len(selected) == 12
        and all(name in data for name in selected.values()),
        selected,
    )

    manifest = json.loads(
        data["y2-v96-save-readiness-innioasis-full.json"].decode("utf-8")
    )
    expected_image_hashes = {
        name: sha256(payload)
        for name, payload in sorted(data.items())
        if name in builder.FIRMWARE_FILES
        and name != "MT6582_Android_scatter.txt"
    }
    check(
        "manifest_identity_and_hashes",
        manifest.get("package") == "y2-v96-save-readiness-innioasis-full"
        and manifest.get("firmware_build") == "y2-v96-save-readiness"
        and manifest.get("base", {}).get("sha256") == builder.BASE_SHA256
        and manifest.get("changed_from_v88") == ["system.img"]
        and manifest.get("selected_partition_count") == 12
        and manifest.get("full_package_selected_partitions") == selected
        and manifest.get("image_sha256") == expected_image_hashes
        and manifest.get("component_sha256") == {
            "apk": builder.V96_APK_SHA256,
            "broker": builder.V96_BROKER_SHA256,
            "system.img": builder.V96_SYSTEM_SHA256,
        },
        manifest.get("component_sha256"),
    )
    policy = manifest.get("physical_write_policy", {})
    check(
        "package_is_fail_closed_for_physical_use",
        manifest.get("status") == "offline-only; not authorized for device use"
        and policy.get("ordinary_innioasis_updater") == "forbidden"
        and policy.get("required_writer") == "guarded single-process writer"
        and policy.get("authorization") == "separate explicit approval required"
        and "not physically tested or accepted" in manifest.get("physical_status", ""),
        policy,
    )

    readme = data["V96-READ-ME-FIRST.txt"].decode("utf-8")
    required_readme = (
        "NOT AUTHORIZED FOR DEVICE USE",
        "changes only system.img",
        "ordinary InnioasisUpdater path is forbidden",
        "guarded single-process writer",
        "separate explicit approval",
        "offline validation only",
    )
    check(
        "readme_states_exact_safety_boundary",
        all(token in readme for token in required_readme)
        and "format-download" not in readme,
        list(required_readme),
    )

    package_sha = sha256(builder.OUT)
    hash_parts = builder.OUT_SHA.read_text(encoding="ascii").strip().split()
    check(
        "package_hash_record",
        len(hash_parts) == 2
        and hash_parts[0].upper() == package_sha
        and hash_parts[1] == f"*{builder.OUT.name}",
        {"sha256": package_sha, "bytes": builder.OUT.stat().st_size},
    )

    syntax = subprocess.run(
        ["python3", "-m", "py_compile", str(BUILDER_PATH), str(Path(__file__))],
        capture_output=True,
        text=True,
    )
    check(
        "package_tools_parse",
        syntax.returncode == 0,
        syntax.stderr,
    )

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "candidate": "V96 save readiness full package",
        "status": "pass" if passed == total else "fail",
        "passed": passed,
        "total": total,
        "package": {
            "path": str(builder.OUT),
            "bytes": builder.OUT.stat().st_size,
            "sha256": package_sha,
        },
        "changed_from_v88": changed,
        "device_action": "none",
        "checks": checks,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# V96 Full-Package Offline Validation",
        "",
        f"Result: **{passed}/{total} checks passed**",
        f"Package SHA-256: `{package_sha}`",
        f"Package bytes: `{builder.OUT.stat().st_size}`",
        "Device action: `none`",
        "",
    ]
    for name, item in checks.items():
        mark = "x" if item["passed"] else " "
        lines.append(f"- [{mark}] `{name}`: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "passed": passed,
        "total": total,
        "package_sha256": package_sha,
        "package_bytes": builder.OUT.stat().st_size,
        "changed_from_v88": changed,
        "device_action": "none",
        "report": str(LOG_DIR / "validation.json"),
    }, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
