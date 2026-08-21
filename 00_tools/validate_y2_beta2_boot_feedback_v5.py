#!/usr/bin/env python3
"""Independent offline gate for Beta 2 boot-feedback v5."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RB = ROOT / "11_rockbox_android" / "rockbox-y1"
APP = RB / "android" / "src" / "org" / "rockbox"
WORK = ROOT / "build-intermediates"
V4 = WORK / "beta2-01-boot-feedback-v4-focused-test.zip"
PACKAGE = WORK / "beta2-01-boot-feedback-v5-focused-test.zip"
APK = WORK / "rockbox-android-y2-beta2-boot-v5" / "rockbox-y2-beta2-boot-v5.apk"
FULL = WORK / "rockbox-android-y2-beta2-boot-v5" / "rockbox-y2-beta2-boot-v5-full.zip"
SYSTEM_DIR = WORK / "y2-rockbox-system-prototype-beta2v5-native-wakelock"
SYSTEM = SYSTEM_DIR / "system.img"
LOG_DIR = ROOT / "Progress logs" / "beta2-01-boot-feedback-v5-validation"

EXPECTED = {
    V4: "E8CE2B5C7E0A4DDA6D5C773CA0318216156BEA58558C564CFA4F588D4B4FB59D",
    APK: "024A7A6F3600EA52CF2C65187BC81A41378DCC3B029B14EA711EACFB0AA97CB8",
    FULL: "4DFA7DE08EA8EF86147FEE0DF096E6E6C2C929EE0EDE2AA4FABEDA8E889A9F50",
    SYSTEM: "4FB5FD4639E7EBEFA4258B9E6A11347BB5E8A2774C1BA051FBD64B495F91FDBF",
    PACKAGE: "D357F22B7C2900DE98771D8FA5B85997998A37D287BF611152A5AC4B3D620D93",
}
KERNEL_SHA = "B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("beta2_boot_v5_validator_builder",
               ROOT / "00_tools" / "build_y2_beta2_boot_feedback_v5.py")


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
        raise SystemExit("Missing v5 artifacts")
    hashes = {str(path.relative_to(ROOT)): sha256(path) for path in EXPECTED}
    check("pinned_artifact_identities",
          all(sha256(path) == expected for path, expected in EXPECTED.items()), hashes)

    shield = (APP / "Y2RouteShieldService.java").read_text()
    manifest_source = (RB / "android" / "AndroidManifest.xml").read_text()
    check(
        "source_native_owner_normal_brightness_wakelock",
        "PowerManager.SCREEN_BRIGHT_WAKE_LOCK" in shield
        and "PowerManager.ACQUIRE_CAUSES_WAKEUP" in shield
        and "brightnessOverride=none" in shield
        and "BOOT_NATIVE_RELEASE_GRACE_MS = 1200L" in shield
        and "acquireBootPresentationWakeLock(\"rockbox\")" in shield
        and "acquireBootPresentationWakeLock(\"stock\")" in shield
        and "acquireBootPresentationWakeLock(\"settings\")" in shield
        and "releaseBootPresentationWakeLock(reason)" in shield
        and 'showShield("boot")' not in shield
        and 'android.permission.WAKE_LOCK' in manifest_source,
        "native surface retained; wake lock prevents dim through a 1.2-second release grace without a brightness override",
    )

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        apk_resources = archive.read("lib/armeabi/libmisc.so")
    compiled_tokens = (
        b"Y2:boot-presentation",
        b"brightnessOverride=none",
        b"normal-brightness wake lock",
        b"boot presentation wake lock released",
    )
    aapt = subprocess.run(
        ["docker", "run", "--rm", "--platform", "linux/amd64",
         "-v", f"{ROOT}:/workspace/y2-rbox", "-w", "/workspace/y2-rbox",
         "y2-legacy-android:20260804",
         "/opt/android/android-sdk/build-tools/19.1.0/aapt", "dump", "permissions",
         "/workspace/y2-rbox/build-intermediates/rockbox-android-y2-beta2-boot-v5/rockbox-y2-beta2-boot-v5.apk"],
        capture_output=True, text=True, timeout=120, check=True)
    check(
        "compiled_apk_wakelock_contract",
        apk_bad is None and all(token in dex for token in compiled_tokens)
        and "android.permission.WAKE_LOCK" in aapt.stdout,
        {"crc": apk_bad, "tokens": [token.decode() for token in compiled_tokens],
         "wake_lock_permission": "android.permission.WAKE_LOCK" in aapt.stdout},
    )
    check(
        "v99_functional_resources_preserved",
        sha256_bytes(apk_resources) == sha256(FULL),
        {"full_sha256": sha256(FULL),
         "apk_resource_sha256": sha256_bytes(apk_resources)},
    )

    exact_readbacks = {
        "apk": (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
        "libmisc": (SYSTEM_DIR / "libmisc.dump.so").read_bytes() == apk_resources,
        "bootanimation_unchanged":
            (SYSTEM_DIR / "bootanimation.preimage").read_bytes()
            == (SYSTEM_DIR / "bootanimation.dump").read_bytes(),
    }
    sparse = subprocess.run(
        ["python3", str(ROOT / "00_tools" / "y2_sparse_compat.py"), str(SYSTEM)],
        capture_output=True, text=True, timeout=60, check=True)
    sparse_report = json.loads(sparse.stdout)
    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text()
    fsck_passes = all(f"Pass {number}:" in fsck_text for number in range(1, 6))
    fsck_failures = (
        "FILE SYSTEM WAS MODIFIED", "UNEXPECTED INCONSISTENCY",
        "Multiply-claimed block", "Filesystem error",
    )
    fsck_ok = fsck_passes and not any(item in fsck_text for item in fsck_failures)
    check(
        "system_readback_sparse_and_filesystem",
        all(exact_readbacks.values()) and not sparse_report["has_fill_chunks"] and fsck_ok,
        {"readbacks": exact_readbacks, "sparse": sparse_report,
         "e2fsck_passes_1_to_5": fsck_passes},
    )

    with zipfile.ZipFile(V4) as archive:
        v4_bad = archive.testzip()
        v4 = {name: archive.read(name) for name in archive.namelist()}
    with zipfile.ZipFile(PACKAGE) as archive:
        package_bad = archive.testzip()
        names = archive.namelist()
        v5 = {name: archive.read(name) for name in names}
        package_manifest = json.loads(archive.read(
            "beta2-01-boot-feedback-v5-focused-test.json"))
    firmware = [name for name in v4 if name in v5 and not name.endswith(".txt")
                and not name.endswith(".json")]
    changed = [name for name in firmware if v4[name] != v5[name]]
    check(
        "package_scope_and_immutable_v4_components",
        v4_bad is None and package_bad is None
        and changed == ["boot.img", "recovery.img", "system.img"]
        and v5["lk.bin"] == v4["lk.bin"]
        and v5["logo.bin"] == v4["logo.bin"]
        and v5["preloader_eastaeon82_wet_kk.bin"]
        == v4["preloader_eastaeon82_wet_kk.bin"]
        and package_manifest["changed_from_v4"] == changed,
        {"v4_crc": v4_bad, "v5_crc": package_bad, "changed": changed,
         "lk_sha256": sha256_bytes(v5["lk.bin"]),
         "logo_sha256": sha256_bytes(v5["logo.bin"])},
    )

    route_ok = True
    route_details = {}
    for name in ("boot.img", "recovery.img"):
        before_entries, before_parts, _, before_label = builder.PATCHER.ramdisk(v4[name])
        after_entries, after_parts, _, after_label = builder.PATCHER.ramdisk(v5[name])
        before = {entry["name"]: entry["data"] for entry in before_entries}
        after = {entry["name"]: entry["data"] for entry in after_entries}
        changed_entries = sorted(key for key in after if after[key] != before.get(key))
        passed = (after_parts["kernel"] == before_parts["kernel"]
                  and sha256_bytes(after_parts["kernel"]) == KERNEL_SHA
                  and after_label == before_label
                  and after[builder.ROUTE_SCRIPT] == builder.patch_route(
                      before[builder.ROUTE_SCRIPT])
                  and after[builder.ROUTE_GUARD] == builder.patch_guard(
                      before[builder.ROUTE_GUARD])
                  and changed_entries == sorted([builder.ROUTE_GUARD,
                                                 builder.ROUTE_SCRIPT]))
        route_ok &= passed
        route_details[name] = {"passed": passed, "changed_entries": changed_entries,
                               "kernel_sha256": sha256_bytes(after_parts["kernel"])}
    check("boot_recovery_exact_scripts_and_immutable_kernels", route_ok, route_details)

    entries, *_ = builder.PATCHER.ramdisk(v5["boot.img"])
    payload = {entry["name"]: entry["data"] for entry in entries}
    route = payload[builder.ROUTE_SCRIPT]
    guard = payload[builder.ROUTE_GUARD]
    check(
        "early_coordinator_and_dedicated_release_watcher",
        b'rockbox)\n                ROUTE_READINESS=1' in route
        and b'route_storage_ready=$ROUTE_STORAGE_READY' in route
        and b'native_release_watcher()' in guard
        and b'start_native_release_watcher' in guard
        and b'poll_seconds=1' in guard
        and b'maximum_detection_seconds=1' in guard
        and b'rockbox-root-menu-ready' in guard
        and b'boot_id=$BOOT_ID' in guard
        and b'NATIVE_RELEASE_FAILSAFE_CYCLES=120' in guard
        and b'coordinate_native_bootanimation' not in guard,
        "early app storage gate plus independent one-second native release watcher",
    )

    passed = sum(int(item["passed"]) for item in checks.values())
    report = {
        "candidate": "beta2-01-boot-feedback-v5-focused-test",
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
    lines = ["Beta 2 issue 01 boot-feedback v5 offline validation",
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
