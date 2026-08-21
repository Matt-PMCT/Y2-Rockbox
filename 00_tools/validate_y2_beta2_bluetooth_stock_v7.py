#!/usr/bin/env python3
"""Focused offline validation for Stock-UI Bluetooth V7."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-stock-v6-test.zip"
PACKAGE = WORK / "beta2-07-bluetooth-stock-v7-test.zip"
REPORT = WORK / "beta2-07-bluetooth-stock-v7-focused-validation.json"
EXPECTED_BASE_SHA256 = "D729B48953235E5BA1E248CDE8D32469059675418B575541AFCE7DDF232220A3"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load(
    "bluetooth_stock_v7_builder",
    ROOT / "00_tools" / "build_y2_beta2_bluetooth_stock_v7.py",
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def ramdisk(image: bytes) -> tuple[dict[str, bytes], bytes, str]:
    entries, parts, _, label = builder.PATCHER.ramdisk(image)
    return {entry["name"]: entry["data"] for entry in entries}, parts["kernel"], label


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check(
        "pinned_stock_v6_base",
        BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
        file_digest(BASE) if BASE.is_file() else "missing",
    )
    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(PACKAGE) as candidate_zip:
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name) for name in candidate_zip.namelist()}
        check("zip_crc", base_zip.testzip() is None and candidate_zip.testzip() is None,
              "base and candidate CRC clean")

    changed = [name for name in FIRMWARE_FILES if base[name] != candidate[name]]
    check("partition_delta_boot_and_recovery_only", changed == ["boot.img", "recovery.img"], changed)
    check(
        "bluetooth_system_lk_userdata_and_other_partitions_exact",
        all(base[name] == candidate[name]
            for name in FIRMWARE_FILES if name not in {"boot.img", "recovery.img"}),
        {name: digest(candidate[name]) for name in FIRMWARE_FILES
         if name not in {"boot.img", "recovery.img"}},
    )

    route_scripts: list[bytes] = []
    guard_scripts: list[bytes] = []
    image_details: dict[str, object] = {}
    image_scope_ok = True
    exact_transform_ok = True
    for image_name in ("boot.img", "recovery.img"):
        old_entries, old_kernel, old_label = ramdisk(base[image_name])
        new_entries, new_kernel, new_label = ramdisk(candidate[image_name])
        changed_entries = sorted(name for name in set(old_entries) | set(new_entries)
                                 if old_entries.get(name) != new_entries.get(name))
        route_script = new_entries[builder.ROUTE_SCRIPT]
        guard_script = new_entries[builder.GUARD_SCRIPT]
        route_scripts.append(route_script)
        guard_scripts.append(guard_script)
        image_ok = (changed_entries == sorted([builder.ROUTE_SCRIPT, builder.GUARD_SCRIPT])
                    and old_kernel == new_kernel and old_label == new_label)
        image_scope_ok &= image_ok
        exact_transform_ok &= (
            route_script == builder.patch_route_script(old_entries[builder.ROUTE_SCRIPT])
            and guard_script == builder.patch_guard_script(old_entries[builder.GUARD_SCRIPT])
        )
        image_details[image_name] = {
            "passed": image_ok, "changed_ramdisk_entries": changed_entries,
            "kernel_sha256": digest(new_kernel), "label": new_label,
        }
    check("two_scripts_only_kernels_exact",
          image_scope_ok and route_scripts[0] == route_scripts[1]
          and guard_scripts[0] == guard_scripts[1], image_details)
    check("embedded_scripts_are_exact_builder_transforms", exact_transform_ok,
          "both images contain deterministic transforms of pinned Stock V6")

    route_text = route_scripts[0].decode("ascii")
    required_route = (
        'BUILD="y2-beta2-bluetooth-stock-v7-clean-presentation-handoff"',
        'if [ "$ROUTE" = "rockbox" ]; then',
        'event=rockbox-cold-handoff-stock-cleanup-begin',
        'am force-stop "$STOCK_PACKAGE"',
        'event=rockbox-cold-handoff-stock-cleanup-complete',
        'finish_capture fail-safe rockbox-hidden-stock-cleanup-failed',
        'stock_handoff=success',
        'event=stock-ready-haptic-after-foreground-quiescence',
    )
    forbidden_route = ('action=observe-only-single-owner-coordinator',)
    check("rockbox_hidden_stock_cleanup_before_reveal",
          all(token in route_text for token in required_route)
          and all(token not in route_text for token in forbidden_route)
          and route_text.index('event=rockbox-cold-handoff-stock-cleanup-complete')
              < route_text.index('finish_capture foreground-ready runtime-diagnostics-quiesced'),
          {token: route_text.count(token) for token in required_route + forbidden_route})

    guard_text = guard_scripts[0].decode("ascii")
    required_guard = (
        'BUILD="y2-beta2-bluetooth-stock-v7-clean-presentation-handoff"',
        'stock-main-foreground-quiesced',
        'if [ -f "$STOCK_QUIESCED" ]; then',
        'setprop "$NATIVE_RELEASE_PROPERTY" 1',
        'guard=exit reason=stock-runtime-isolated',
    )
    check("stock_animation_release_is_foreground_bound",
          all(token in guard_text for token in required_guard)
          and '            stock|settings)' not in guard_text
          and 'RELEASE_REASON="android-framework-ready-stock"' not in guard_text,
          {token: guard_text.count(token) for token in required_guard})

    shell_results: dict[str, object] = {}
    with tempfile.TemporaryDirectory(prefix="y2-bt-stock-v7-") as temp:
        for name, payload in (("route.sh", route_scripts[0]), ("guard.sh", guard_scripts[0])):
            script = Path(temp) / name
            script.write_bytes(payload)
            shell = subprocess.run(["sh", "-n", str(script)], capture_output=True, text=True)
            shell_results[name] = {"returncode": shell.returncode, "stderr": shell.stderr.strip()}
    check("embedded_shell_scripts_parse",
          all(item["returncode"] == 0 for item in shell_results.values()), shell_results)

    manifest = json.loads(candidate["beta2-07-bluetooth-stock-v7-test.json"])
    hashes_match = all(manifest["image_sha256"].get(name) == digest(candidate[name])
                       for name in FIRMWARE_FILES)
    check("manifest_scope_and_hashes",
          manifest.get("branch") == "beta2/07-bluetooth-stock-ui"
          and manifest.get("iteration") == "v7"
          and manifest.get("changed_from_stock_v6") == ["boot.img", "recovery.img"]
          and hashes_match,
          {"branch": manifest.get("branch"), "iteration": manifest.get("iteration"),
           "changed": manifest.get("changed_from_stock_v6"), "hashes_match": hashes_match})

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": "beta2-07-bluetooth-stock-v7-test",
        "passed": passed, "total": len(results), "all_passed": passed == len(results),
        "package_sha256": file_digest(PACKAGE), "checks": results, "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
