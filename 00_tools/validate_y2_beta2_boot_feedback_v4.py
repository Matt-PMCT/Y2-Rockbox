#!/usr/bin/env python3
"""Independent offline gate for Beta 2 boot-feedback v4."""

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
V3 = WORK / "beta2-01-boot-feedback-v3-focused-test.zip"
PACKAGE = WORK / "beta2-01-boot-feedback-v4-focused-test.zip"
APK = WORK / "rockbox-android-y2-beta2-boot-v4" / "rockbox-y2-beta2-boot-v4.apk"
FULL = WORK / "rockbox-android-y2-beta2-boot-v4" / "rockbox-y2-beta2-boot-v4-full.zip"
SYSTEM_DIR = WORK / "y2-rockbox-system-prototype-beta2v4-native-release"
SYSTEM = SYSTEM_DIR / "system.img"
LOG_DIR = ROOT / "Progress logs" / "beta2-01-boot-feedback-v4-validation"

EXPECTED = {
    V3: "359BCABF54482B49004AF6239769F8E2FD769F3065E191A86BE7D09B5FBD374B",
    APK: "0B930323BAF3241560F46C4CA54B5D4BF86846F6A40C28CAF4977E443B77EC50",
    FULL: "4DFA7DE08EA8EF86147FEE0DF096E6E6C2C929EE0EDE2AA4FABEDA8E889A9F50",
    SYSTEM: "08FC703956403A8E46C865F89A71DA3CD8A61BC5EDDC812F3C0C351E24D68BB7",
    PACKAGE: "E8CE2B5C7E0A4DDA6D5C773CA0318216156BEA58558C564CFA4F588D4B4FB59D",
}
STOCK_BOOTANIMATION_SHA = (
    "1BA592264E7193F6C178E3C03CACC7C9C1BFBC18C5438CC3E45D125C719BBEC9"
)
PATCHED_BOOTANIMATION_SHA = (
    "A404769E3E67FD852316B68F7A3C052ACFCB687C4AF7D5401BC7EA12EB1FDE45"
)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("beta2_boot_v4_validator_builder",
               ROOT / "00_tools" / "build_y2_beta2_boot_feedback_v4.py")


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
        raise SystemExit("Missing v4 artifacts")
    hashes = {str(path.relative_to(ROOT)): sha256(path) for path in EXPECTED}
    check("pinned_artifact_identities",
          all(sha256(path) == expected for path, expected in EXPECTED.items()), hashes)

    shield = (APP / "Y2RouteShieldService.java").read_text()
    service = (APP / "RockboxService.java").read_text()
    provider = (APP / "Y2BootRouteProvider.java").read_text()
    check(
        "source_native_animation_owner",
        "native bootanimation owns cold-boot surface" in shield
        and 'showShield("boot")' not in shield
        and 'showShield("settings")' not in shield
        and 'showShield("stock")' not in shield
        and "mode == MODE_BOOT && !storageReadyAndQuiet()" in shield
        and 'readProperty("sys.boot_completed")\n                            ||' not in shield,
        "native cold-boot surface; Rockbox launch storage-gated without boot-complete gate",
    )
    check(
        "source_authenticated_root_ready_contract",
        "publishBootAnimationRootReady" in service
        and "Y2BootRouteProvider.ROOT_READY_URI" in service
        and "root menu ready haptic and native release marker" in service
        and "ROOT_READY_SIGNAL" in provider
        and "requireAppCaller();" in provider
        and "requireBrokerCaller();" in provider
        and "isCurrentBootId(bootId)" in provider
        and "BOOT_ROCKBOX.equals(route)" in provider,
        "app-published, boot-ID-bound Rockbox readiness readable only by root/system/shell broker",
    )

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        apk_resources = archive.read("lib/armeabi/libmisc.so")
    required_dex = (
        b"content://org.rockbox.y2.bootroutes/root_ready",
        b"y2_bootanim_ready_ipc",
        b"native bootanimation owns cold-boot surface",
        b"root menu ready haptic and native release marker",
    )
    check(
        "compiled_apk_contract",
        apk_bad is None and all(token in dex for token in required_dex)
        and b"showShield(boot)" not in dex,
        {"crc": apk_bad, "required_tokens": [token.decode() for token in required_dex]},
    )
    check(
        "v99_functional_resources_preserved",
        sha256(FULL) == EXPECTED[FULL]
        and sha256_bytes(apk_resources) == sha256(FULL),
        {"full_sha256": sha256(FULL),
         "apk_resource_sha256": sha256_bytes(apk_resources)},
    )

    stock_bootanimation = (SYSTEM_DIR / "bootanimation.stock").read_bytes()
    patched_bootanimation = (SYSTEM_DIR / "bootanimation.beta2v4").read_bytes()
    differing_offsets = [index for index, pair in enumerate(
        zip(stock_bootanimation, patched_bootanimation)) if pair[0] != pair[1]]
    expected_offsets = [index for index, pair in enumerate(zip(
        b"service.bootanim.exit", b"y2.bootanim.rootready")) if pair[0] != pair[1]]
    property_offset = stock_bootanimation.index(b"service.bootanim.exit")
    check(
        "bootanimation_exact_property_patch",
        sha256_bytes(stock_bootanimation) == STOCK_BOOTANIMATION_SHA
        and sha256_bytes(patched_bootanimation) == PATCHED_BOOTANIMATION_SHA
        and len(stock_bootanimation) == len(patched_bootanimation) == 38312
        and stock_bootanimation.count(b"service.bootanim.exit") == 1
        and patched_bootanimation.count(b"y2.bootanim.rootready") == 1
        and differing_offsets == [property_offset + item for item in expected_offsets],
        {"bytes": len(patched_bootanimation), "property_offset": property_offset,
         "changed_byte_count": len(differing_offsets),
         "stock_sha256": sha256_bytes(stock_bootanimation),
         "patched_sha256": sha256_bytes(patched_bootanimation)},
    )

    exact_readbacks = {
        "apk": (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
        "libmisc": (SYSTEM_DIR / "libmisc.dump.so").read_bytes() == apk_resources,
        "bootanimation": (SYSTEM_DIR / "bootanimation.dump").read_bytes()
        == patched_bootanimation,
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
    boot_stat = (SYSTEM_DIR / "bin-bootanimation-stat.txt").read_text()
    boot_xattr = (SYSTEM_DIR / "bin-bootanimation-xattr.txt").read_text()
    check(
        "system_readback_permissions_sparse_and_filesystem",
        all(exact_readbacks.values()) and not sparse_report["has_fill_chunks"]
        and fsck_ok and "Mode:  0755" in boot_stat
        and "User:     0   Group:  2000" in boot_stat
        and "u:object_r:bootanimation_exec:s0" in boot_xattr,
        {"readbacks": exact_readbacks, "sparse": sparse_report,
         "bootanimation_mode_owner": "0755 root:shell",
         "bootanimation_selinux": "u:object_r:bootanimation_exec:s0",
         "e2fsck_passes_1_to_5": fsck_passes},
    )

    with zipfile.ZipFile(V3) as archive:
        v3_bad = archive.testzip()
        v3 = {name: archive.read(name) for name in archive.namelist()}
    with zipfile.ZipFile(PACKAGE) as archive:
        package_bad = archive.testzip()
        names = archive.namelist()
        v4 = {name: archive.read(name) for name in names}
        manifest = json.loads(archive.read(
            "beta2-01-boot-feedback-v4-focused-test.json"))
    firmware = [name for name in v3 if name in v4 and not name.endswith(".txt")
                and not name.endswith(".json")]
    changed = [name for name in firmware if v3[name] != v4[name]]
    check(
        "package_scope_and_immutable_v3_components",
        v3_bad is None and package_bad is None
        and changed == ["boot.img", "recovery.img", "system.img"]
        and v4["lk.bin"] == v3["lk.bin"]
        and v4["logo.bin"] == v3["logo.bin"]
        and v4["preloader_eastaeon82_wet_kk.bin"]
        == v3["preloader_eastaeon82_wet_kk.bin"]
        and manifest["changed_from_v3"] == changed,
        {"v3_crc": v3_bad, "v4_crc": package_bad, "changed": changed,
         "lk_sha256": sha256_bytes(v4["lk.bin"]),
         "logo_sha256": sha256_bytes(v4["logo.bin"])},
    )

    route_ok = True
    route_details = {}
    for name in ("boot.img", "recovery.img"):
        before_entries, before_parts, _, before_label = builder.PATCHER.ramdisk(v3[name])
        after_entries, after_parts, _, after_label = builder.PATCHER.ramdisk(v4[name])
        before = {entry["name"]: entry["data"] for entry in before_entries}
        after = {entry["name"]: entry["data"] for entry in after_entries}
        expected_route = builder.patch_route(before[builder.ROUTE_SCRIPT])
        expected_guard = builder.patch_guard(before[builder.ROUTE_GUARD])
        changed_entries = sorted(key for key in after if after[key] != before.get(key))
        passed = (after_parts["kernel"] == before_parts["kernel"]
                  and after_label == before_label
                  and after[builder.ROUTE_SCRIPT] == expected_route
                  and after[builder.ROUTE_GUARD] == expected_guard
                  and changed_entries == sorted([builder.ROUTE_GUARD,
                                                 builder.ROUTE_SCRIPT]))
        route_ok &= passed
        route_details[name] = {"passed": passed, "changed_entries": changed_entries,
                               "kernel_sha256": sha256_bytes(after_parts["kernel"])}
    check("boot_recovery_exact_route_and_release_patch", route_ok, route_details)

    guard = builder.patch_guard(
        {entry["name"]: entry["data"] for entry in
         builder.PATCHER.ramdisk(v3["boot.img"])[0]}[builder.ROUTE_GUARD])
    route = builder.patch_route(
        {entry["name"]: entry["data"] for entry in
         builder.PATCHER.ramdisk(v3["boot.img"])[0]}[builder.ROUTE_SCRIPT])
    check(
        "root_release_policy",
        b'y2.bootanim.rootready' in guard
        and b'content://org.rockbox.y2.bootroutes/root_ready' in guard
        and b'boot_id=$BOOT_ID' in guard
        and b'rockbox-root-menu-ready' in guard
        and b'NATIVE_RELEASE_FAILSAFE_CYCLES=120' in guard
        and b'android-framework-ready-$ROUTE' in guard
        and b'route_storage_ready=$ROUTE_STORAGE_READY' in route
        and b'[ "$ROUTE_STORAGE_READY" -eq 1 ]' in route,
        "Rockbox root-ready release, stock/settings framework release, 120-cycle fail-open",
    )

    passed = sum(int(item["passed"]) for item in checks.values())
    report = {
        "candidate": "beta2-01-boot-feedback-v4-focused-test",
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
    lines = ["Beta 2 issue 01 boot-feedback v4 offline validation",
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
