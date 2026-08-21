#!/usr/bin/env python3
"""Offline package gate for Beta 2 P05 volume-long-press V1."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BUILDER_PATH = ROOT / "00_tools" / "build_beta2_p05_volume_longpress_v1.py"
LOG_DIR = ROOT / "Progress logs" / "beta2-p05-volume-longpress-v1-offline-validation"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("p05_v1_builder", BUILDER_PATH)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    system_dir = WORK / "y2-rockbox-system-prototype-v99-runtime-completion"
    required = (
        builder.APK, builder.OUT, builder.OUT_SHA, builder.BASE,
        builder.V99_SYSTEM, system_dir / "Rockbox.v99.apk",
        system_dir / "Rockbox.dump.apk", system_dir / "librockbox.dump.so",
        system_dir / "system.raw.img",
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    check("required_artifacts", not missing, missing or "all present")
    if missing:
        raise SystemExit("Missing P05 V1 artifacts")

    focused = subprocess.run(
        ["python3", str(ROOT / "00_tools" / "validate_beta2_p05_volume_longpress.py")],
        capture_output=True, text=True, timeout=60,
    )
    check(
        "focused_state_gate",
        focused.returncode == 0 and "P05 offline gate: 6/6 passed" in focused.stdout,
        focused.stdout.strip() or focused.stderr.strip(),
    )

    with zipfile.ZipFile(builder.APK) as archive:
        apk_bad = archive.testzip()
        librockbox = archive.read("lib/armeabi/librockbox.so")
    check(
        "apk_crc_arm_payload_and_p05_symbols",
        apk_bad is None and librockbox.startswith(b"\x7fELF")
        and b"volume_longpress_handle" in librockbox
        and b"volume_longpress_reset" in librockbox
        and b"Volume Long-Press Track Skip" in librockbox,
        {"crc": apk_bad, "apk_sha256": sha256(builder.APK),
         "librockbox_sha256": sha256_bytes(librockbox)},
    )

    readbacks = (
        (system_dir / "Rockbox.v99.apk").read_bytes() == builder.APK.read_bytes(),
        (system_dir / "Rockbox.dump.apk").read_bytes() == builder.APK.read_bytes(),
        (system_dir / "librockbox.dump.so").read_bytes() == librockbox,
    )
    fsck = subprocess.run(
        ["docker", "run", "--rm", "--platform", "linux/amd64",
         "-v", f"{ROOT}:/workspace/y2-rbox", "y2-legacy-android:20260804",
         "e2fsck", "-n", "-f",
         "/workspace/y2-rbox/build-intermediates/"
         "y2-rockbox-system-prototype-v99-runtime-completion/system.raw.img"],
        capture_output=True, text=True, timeout=120,
    )
    sparse = subprocess.run(
        ["python3", str(ROOT / "00_tools" / "y2_sparse_compat.py"),
         str(builder.V99_SYSTEM)], capture_output=True, text=True, timeout=60,
    )
    sparse_data = json.loads(sparse.stdout) if sparse.returncode == 0 else {}
    check(
        "system_exact_readback_filesystem_and_sparse",
        all(readbacks) and fsck.returncode in (0, 1)
        and "filesystem error" not in (fsck.stdout + fsck.stderr).lower()
        and sparse.returncode == 0 and sparse_data.get("has_fill_chunks") is False,
        {"system_sha256": sha256(builder.V99_SYSTEM),
         "exact_readbacks": list(readbacks), "e2fsck_returncode": fsck.returncode,
         "has_fill_chunks": sparse_data.get("has_fill_chunks")},
    )

    with zipfile.ZipFile(builder.BASE) as archive:
        base = {name: archive.read(name) for name in builder.FIRMWARE_FILES}
    with zipfile.ZipFile(builder.OUT) as archive:
        package_bad = archive.testzip()
        names = set(archive.namelist())
        members = {name: archive.read(name) for name in builder.FIRMWARE_FILES}
        manifest = json.loads(archive.read(builder.MANIFEST_NAME))
    changed = [name for name in builder.FIRMWARE_FILES if members[name] != base[name]]
    expected_names = set(builder.FIRMWARE_FILES) | {
        builder.MANIFEST_NAME, builder.README_NAME,
    }
    check(
        "package_identity_crc_and_scope",
        package_bad is None and names == expected_names
        and manifest["priority"] == "P05" and manifest["original_gate"] == 12
        and manifest["rockbox_source_commit"]
            == "a5a25dbee5ef4d0bbd6aecd5447cb8dafcf78ad4"
        and changed == ["boot.img", "recovery.img", "logo.bin", "system.img"]
        and members["lk.bin"] == base["lk.bin"]
        and members["system.img"] == builder.V99_SYSTEM.read_bytes(),
        {"crc": package_bad, "package_sha256": sha256(builder.OUT),
         "changed_from_v88": changed, "lk_preserved": members["lk.bin"] == base["lk.bin"]},
    )
    check(
        "manifest_image_hashes",
        all(manifest["image_sha256"].get(name) == sha256_bytes(data)
            for name, data in members.items()
            if name != "MT6582_Android_scatter.txt")
        and manifest["component_sha256"]["apk"] == sha256(builder.APK)
        and manifest["component_sha256"]["system.img"] == sha256(builder.V99_SYSTEM)
        and manifest["selected_partition_count"] == 12,
        {"selected_partition_count": manifest["selected_partition_count"],
         "component_sha256": manifest["component_sha256"]},
    )
    check(
        "recorded_package_hash",
        builder.OUT_SHA.read_text(encoding="ascii").strip()
            == f"{sha256(builder.OUT)} *{builder.OUT.name}",
        builder.OUT_SHA.read_text(encoding="ascii").strip(),
    )

    passed = sum(item["passed"] for item in checks.values())
    report = {
        "candidate": "y2-beta2-p05-volume-longpress-v1",
        "status": "ready-for-physical-test-provisional-behind-p01-p04"
        if passed == len(checks) else "fail",
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "apk_sha256": sha256(builder.APK),
        "system_sha256": sha256(builder.V99_SYSTEM),
        "package_sha256": sha256(builder.OUT),
        "checks": checks,
        "physical_execution_started": False,
        "device_accessed": False,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "Y2 Beta 2 P05 volume-long-press V1 offline validation",
        f"Result: {passed}/{len(checks)} passed",
        "",
    ]
    lines.extend(
        f"{'PASS' if item['passed'] else 'FAIL'} {name}: {item['detail']}"
        for name, item in checks.items()
    )
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(json.dumps({
        "status": report["status"],
        "passed": passed,
        "total": len(checks),
        "apk_sha256": report["apk_sha256"],
        "system_sha256": report["system_sha256"],
        "package_sha256": report["package_sha256"],
        "physical_execution_started": False,
        "device_accessed": False,
    }, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
