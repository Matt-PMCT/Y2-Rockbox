#!/usr/bin/env python3
"""Validate the offline-only V97 integrated full firmware package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BUILDER_PATH = ROOT / "00_tools" / "build_y2_v97_innioasis_updater_full.py"
BINARY_VALIDATOR = ROOT / "00_tools" / "validate_y2_v97_integrated_fixes.py"
LOG_DIR = ROOT / "Progress logs" / "v97-package-offline-validation"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("v97_full_builder", BUILDER_PATH)


def sha256(value) -> str:
    digest = hashlib.sha256()
    if isinstance(value, (bytes, bytearray)):
        digest.update(value)
    else:
        with Path(value).open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    binary = subprocess.run(
        ["python3", str(BINARY_VALIDATOR)], capture_output=True, text=True,
        timeout=90,
    )
    check("v97_source_binary_gate",
          binary.returncode == 0 and "Checks: 14/14 passed" in binary.stdout,
          binary.stdout.strip())

    pins = {
        "base": sha256(builder.BASE), "system": sha256(builder.V97_SYSTEM),
        "apk": sha256(builder.V97_APK), "logo": sha256(builder.V97_LOGO),
        "broker": sha256(builder.V97_BROKER),
    }
    check(
        "pinned_inputs",
        pins == {
            "base": builder.BASE_SHA256, "system": builder.V97_SYSTEM_SHA256,
            "apk": builder.V97_APK_SHA256, "logo": builder.V97_LOGO_SHA256,
            "broker": builder.V97_BROKER_SHA256,
        }, pins,
    )

    expected_names = {
        *builder.FIRMWARE_FILES, "V97-READ-ME-FIRST.txt",
        "y2-v97-integrated-fixes-innioasis-full.json",
    }
    with zipfile.ZipFile(builder.OUT) as archive:
        bad = archive.testzip()
        infos = archive.infolist()
        names = archive.namelist()
        data = {name: archive.read(name) for name in names}
    check(
        "crc_and_exact_members",
        bad is None and len(names) == len(set(names))
        and set(names) == expected_names,
        {"crc": bad, "members": len(names)},
    )
    check(
        "deterministic_metadata",
        names == sorted(expected_names)
        and all(info.date_time == builder.ZIP_TIMESTAMP for info in infos)
        and all(info.external_attr >> 16 == 0o644 for info in infos),
        {"sorted": names == sorted(expected_names),
         "timestamp": list(builder.ZIP_TIMESTAMP), "mode": "0644"},
    )

    with zipfile.ZipFile(builder.BASE) as archive:
        base = {name: archive.read(name) for name in builder.FIRMWARE_FILES}
    changed = [name for name in builder.FIRMWARE_FILES if data[name] != base[name]]
    check("only_logo_and_system_changed_from_v88",
          changed == ["logo.bin", "system.img"], changed)
    check(
        "exact_v97_partition_payloads",
        data["logo.bin"] == builder.V97_LOGO.read_bytes()
        and data["system.img"] == builder.V97_SYSTEM.read_bytes(),
        {"logo": sha256(data["logo.bin"]),
         "system": sha256(data["system.img"])},
    )

    selected = builder.v90.v88.v87.v86.v85.parse_selected(
        data["MT6582_Android_scatter.txt"])
    check(
        "complete_partition_selection",
        selected == builder.EXPECTED_SELECTED and len(selected) == 12
        and all(name in data for name in selected.values()), selected,
    )

    manifest = json.loads(
        data["y2-v97-integrated-fixes-innioasis-full.json"].decode("utf-8"))
    expected_hashes = {
        name: sha256(payload) for name, payload in sorted(data.items())
        if name in builder.FIRMWARE_FILES
        and name != "MT6582_Android_scatter.txt"
    }
    check(
        "manifest_identity_and_hashes",
        manifest.get("package") == "y2-v97-integrated-fixes-innioasis-full"
        and manifest.get("firmware_build") == "y2-v97-integrated-fixes"
        and manifest.get("changed_from_v88") == ["logo.bin", "system.img"]
        and manifest.get("selected_partition_count") == 12
        and manifest.get("full_package_selected_partitions") == selected
        and manifest.get("image_sha256") == expected_hashes
        and manifest.get("component_sha256") == {
            "apk": builder.V97_APK_SHA256,
            "broker": builder.V97_BROKER_SHA256,
            "logo.bin": builder.V97_LOGO_SHA256,
            "system.img": builder.V97_SYSTEM_SHA256,
        }, manifest.get("component_sha256"),
    )
    changes = manifest.get("changes", {})
    check(
        "scope_and_deferred_items_recorded",
        changes.get("deferred") == [
            "power-button hold/lock and full-wheel unlock",
            "Wi-Fi",
            "public update-safe installer",
        ]
        and "black" in changes.get("boot_presentation", "")
        and "first-connect" in changes.get("usb", "")
        and "optional volume long-press track skip" in changes.get("runtime", []),
        changes,
    )

    policy = manifest.get("physical_write_policy", {})
    check(
        "fail_closed_physical_policy",
        manifest.get("status") == "offline-only; not authorized for device use"
        and policy.get("ordinary_innioasis_updater") == "forbidden"
        and policy.get("required_writer") == "guarded single-process writer"
        and policy.get("authorization") == "separate explicit approval required"
        and manifest.get("physical_status") == "not physically tested or accepted",
        policy,
    )
    readme = data["V97-READ-ME-FIRST.txt"].decode("utf-8")
    check(
        "readme_safety_boundary",
        all(token in readme for token in (
            "NOT AUTHORIZED FOR DEVICE USE", "only logo.bin and system.img",
            "charging and error logo assets remain exact",
            "ordinary InnioasisUpdater path is forbidden",
            "guarded single-process writer", "separate explicit operator approval",
        )), "explicit offline/write boundary",
    )

    package_hash = sha256(builder.OUT)
    record = builder.OUT_SHA.read_text(encoding="ascii").strip().split()
    check(
        "package_hash_record",
        len(record) == 2 and record[0].upper() == package_hash
        and record[1] == f"*{builder.OUT.name}",
        {"sha256": package_hash, "bytes": builder.OUT.stat().st_size},
    )
    syntax = subprocess.run(
        ["python3", "-m", "py_compile", str(BUILDER_PATH), str(Path(__file__))],
        capture_output=True, text=True,
    )
    check("package_tools_parse", syntax.returncode == 0, syntax.stderr)

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "candidate": "V97 integrated full package",
        "status": "pass" if passed == total else "fail",
        "passed": passed, "total": total,
        "package": {"path": str(builder.OUT),
                    "bytes": builder.OUT.stat().st_size,
                    "sha256": package_hash},
        "changed_from_v88": changed, "device_action": "none", "checks": checks,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# V97 Full-Package Offline Validation", "",
        f"Result: **{passed}/{total} checks passed**",
        f"Package SHA-256: `{package_hash}`",
        f"Package bytes: `{builder.OUT.stat().st_size}`",
        "Device action: `none`", "",
    ]
    for name, item in checks.items():
        lines.append(f"- [{'x' if item['passed'] else ' '}] `{name}`: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    print(f"Checks: {passed}/{total} passed")
    print(json.dumps({
        "status": report["status"], "package_sha256": package_hash,
        "package_bytes": builder.OUT.stat().st_size,
        "changed_from_v88": changed, "device_action": "none",
    }, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
