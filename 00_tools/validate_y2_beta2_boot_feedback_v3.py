#!/usr/bin/env python3
"""Independent offline gate for Beta 2 boot-feedback v3."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RB = ROOT / "11_rockbox_android" / "rockbox-y1"
APP = RB / "android" / "src" / "org" / "rockbox"
WORK = ROOT / "build-intermediates"
V2 = WORK / "beta2-01-boot-feedback-v2-focused-test.zip"
PACKAGE = WORK / "beta2-01-boot-feedback-v3-focused-test.zip"
APK = WORK / "rockbox-android-y2-beta2-boot-v3" / "rockbox-y2-beta2-boot-v3.apk"
FULL = WORK / "rockbox-android-y2-beta2-boot-v3" / "rockbox-y2-beta2-boot-v3-full.zip"
SYSTEM_DIR = WORK / "y2-rockbox-system-prototype-beta2v3-beta2-boot-v3"
SYSTEM = SYSTEM_DIR / "system.img"
LOG_DIR = ROOT / "Progress logs" / "beta2-01-boot-feedback-v3-validation"

EXPECTED = {
    V2: "1129D68507E8B3947455FEC03683511632A7DF6DE242E460581F6AB7510D44BF",
    APK: "28127A0F8CED5A7920838E0AA637530983DDF454ED1D8BD42D83461AD1DCE873",
    FULL: "4DFA7DE08EA8EF86147FEE0DF096E6E6C2C929EE0EDE2AA4FABEDA8E889A9F50",
    SYSTEM: "F2A37D01B8975507DD447D9B76AB19B8243107A9515075B8C660C07496A99DE9",
    PACKAGE: "359BCABF54482B49004AF6239769F8E2FD769F3065E191A86BE7D09B5FBD374B",
}


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("beta2_boot_v3_validator_builder",
               ROOT / "00_tools" / "build_y2_beta2_boot_feedback_v3.py")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    missing = [str(path.relative_to(ROOT)) for path in EXPECTED if not path.is_file()]
    check("required_artifacts", not missing, missing or "all present")
    if missing:
        raise SystemExit("Missing v3 artifacts")
    hashes = {str(path.relative_to(ROOT)): sha256(path) for path in EXPECTED}
    check("pinned_artifact_identities",
          all(sha256(path) == expected for path, expected in EXPECTED.items()), hashes)

    shield = (APP / "Y2RouteShieldService.java").read_text()
    home = (APP / "Y2FirmwareHomeActivity.java").read_text()
    service = (APP / "RockboxService.java").read_text()
    check(
        "source_single_owner_animation",
        "BOOT_FRAME_COUNT = 117" in shield
        and "SYSTEM_ANIMATION_FIRST_FRAME_MS = 5967L" in shield
        and "animationElapsed / BOOT_FRAME_MS" in shield
        and "FLAG_KEEP_SCREEN_ON" in shield
        and "params.screenBrightness = 1.0f" in shield
        and "frame-timeout-retry" not in shield
        and "launchRockbox(\"frame-timeout-retry\")" not in shield,
        "117-frame elapsed-phase shield, full brightness, no timeout relaunch",
    )
    check(
        "source_launch_and_ready_contract",
        "startOwnedRoute(route);" in home
        and "hold rockbox until storage mounted" not in home
        and "!storageReadyAndQuiet()" in shield
        and "ACTION_ROOT_READY" in shield
        and "vibrator.vibrate(45L)" in service
        and "root menu ready haptic and shield signal" in service,
        "early shield; storage-gated Rockbox; root-ready haptic owns release",
    )

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        apk_resources = archive.read("lib/armeabi/libmisc.so")
    required_dex = (
        b"Expected 117 boot frames",
        b"readiness still pending; preserving",
        b"single animation owner",
        b"RockboxService:root menu ready haptic and shield signal",
    )
    check(
        "compiled_apk_contract",
        apk_bad is None and all(token in dex for token in required_dex)
        and b"frame-timeout-retry" not in dex,
        {"crc": apk_bad, "required_tokens": [token.decode() for token in required_dex],
         "timeout_relaunch_absent": b"frame-timeout-retry" not in dex},
    )
    check(
        "v99_functional_resources_preserved",
        sha256(FULL) == EXPECTED[FULL]
        and sha256_bytes(apk_resources) == sha256(FULL),
        {"full_sha256": sha256(FULL),
         "apk_resource_sha256": sha256_bytes(apk_resources)},
    )

    exact_readbacks = {
        "apk": (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
        "libmisc": (SYSTEM_DIR / "libmisc.dump.so").read_bytes() == apk_resources,
        "broker": (SYSTEM_DIR / "broker.dump.sh").read_bytes()
        == (ROOT / "00_tools" / "y2_v99_system_broker.sh").read_bytes(),
    }
    sparse = subprocess.run(
        ["python3", str(ROOT / "00_tools" / "y2_sparse_compat.py"), str(SYSTEM)],
        capture_output=True, text=True, timeout=60, check=True)
    sparse_report = json.loads(sparse.stdout)
    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text()
    fsck_passes = all(f"Pass {number}:" in fsck_text for number in range(1, 6))
    fsck_failures = (
        "FILE SYSTEM WAS MODIFIED",
        "UNEXPECTED INCONSISTENCY",
        "Multiply-claimed block",
        "Filesystem error",
    )
    fsck_ok = fsck_passes and not any(
        failure in fsck_text for failure in fsck_failures)
    check(
        "system_readback_sparse_and_filesystem",
        all(exact_readbacks.values()) and not sparse_report["has_fill_chunks"]
        and fsck_ok,
        {"readbacks": exact_readbacks, "sparse": sparse_report,
         "e2fsck_passes_1_to_5": fsck_passes,
         "e2fsck_failure_markers_absent": not any(
             failure in fsck_text for failure in fsck_failures),
         "e2fsck_tail": fsck_text.splitlines()[-5:]},
    )

    with zipfile.ZipFile(V2) as archive:
        v2_bad = archive.testzip()
        v2 = {name: archive.read(name) for name in archive.namelist()}
    with zipfile.ZipFile(PACKAGE) as archive:
        package_bad = archive.testzip()
        names = archive.namelist()
        v3 = {name: archive.read(name) for name in names}
        manifest = json.loads(archive.read(
            "beta2-01-boot-feedback-v3-focused-test.json"))
    firmware = [name for name in v2 if name in v3 and not name.endswith(".txt")
                and not name.endswith(".json")]
    changed = [name for name in firmware if v2[name] != v3[name]]
    check(
        "package_scope_and_immutable_v2_components",
        v2_bad is None and package_bad is None
        and changed == ["boot.img", "recovery.img", "system.img"]
        and v3["lk.bin"] == v2["lk.bin"]
        and v3["logo.bin"] == v2["logo.bin"]
        and v3["preloader_eastaeon82_wet_kk.bin"]
        == v2["preloader_eastaeon82_wet_kk.bin"]
        and manifest["changed_from_v2"] == changed,
        {"v2_crc": v2_bad, "v3_crc": package_bad, "changed": changed,
         "lk_sha256": sha256_bytes(v3["lk.bin"]),
         "logo_sha256": sha256_bytes(v3["logo.bin"])},
    )

    route_ok = True
    route_details = {}
    for name in ("boot.img", "recovery.img"):
        before_entries, before_parts, _, before_label = builder.PATCHER.ramdisk(v2[name])
        after_entries, after_parts, _, after_label = builder.PATCHER.ramdisk(v3[name])
        before = {entry["name"]: entry["data"] for entry in before_entries}
        after = {entry["name"]: entry["data"] for entry in after_entries}
        expected_route = builder.patch_route(before[builder.ROUTE_SCRIPT])
        changed_entries = sorted(key for key in after if after[key] != before.get(key))
        passed = (after_parts["kernel"] == before_parts["kernel"]
                  and after_label == before_label
                  and after[builder.ROUTE_SCRIPT] == expected_route
                  and changed_entries == [builder.ROUTE_SCRIPT])
        route_ok &= passed
        route_details[name] = {"passed": passed, "changed_entries": changed_entries,
                               "kernel_sha256": sha256_bytes(after_parts["kernel"])}
    check("boot_recovery_exact_route_patch", route_ok, route_details)

    passed = sum(int(item["passed"]) for item in checks.values())
    report = {
        "candidate": "beta2-01-boot-feedback-v3-focused-test",
        "status": "offline-pass-physical-test-required"
        if passed == len(checks) else "fail",
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "package_sha256": sha256(PACKAGE),
        "checks": checks,
        "device_accessed": False,
        "physical_execution_started": False,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["Beta 2 issue 01 boot-feedback v3 offline validation",
             f"Result: {passed}/{len(checks)} passed", ""]
    for name, item in checks.items():
        lines.append(f"{'PASS' if item['passed'] else 'FAIL'} {name}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
