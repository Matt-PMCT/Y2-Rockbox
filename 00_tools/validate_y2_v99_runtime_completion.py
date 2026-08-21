#!/usr/bin/env python3
"""Offline source, binary, boot-chain and package gate for Y2 V99."""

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
BUILD = (ROOT / ".toolchains" / "container-home" / "work" / "y2-rockbox"
         / "12_build_outputs" / "rockbox-android-y2-build-v99-480x360")
APK_DIR = ROOT / "build-intermediates" / "rockbox-android-y2-v99-runtime-completion"
APK = APK_DIR / "rockbox-y2-v99-runtime-completion.apk"
FULL = APK_DIR / "rockbox-y2-v99-full.zip"
SYSTEM_DIR = (ROOT / "build-intermediates"
              / "y2-rockbox-system-prototype-v99-runtime-completion")
PACKAGE = ROOT / "build-intermediates" / "y2-v99-runtime-completion-innioasis-full.zip"
BASE = (ROOT / "local-inputs" / "firmware" / "released-v88"
        / "Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip")
BROKER = ROOT / "00_tools" / "y2_v99_system_broker.sh"
LOG_DIR = ROOT / "Progress logs" / "v99-offline-validation"
EXPECTED_APK = "2A941913B350B8C38502197CED34BEE1A7410DC6C8905745A03514B56C1F9DB6"
EXPECTED_FULL = "4DFA7DE08EA8EF86147FEE0DF096E6E6C2C929EE0EDE2AA4FABEDA8E889A9F50"
EXPECTED_SYSTEM = "0D2C46320D36CEE5D26E93FC525313554B1DA02C492607A4A5AF62821BAF7406"
EXPECTED_PACKAGE = "C292903FE4DA480E956062927BF5DC45AE7F84EF617ED8A1A55F909742B97E0E"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("v99_validation_builder",
               ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    required = (
        APK, FULL, SYSTEM_DIR / "system.img", SYSTEM_DIR / "system.raw.img",
        SYSTEM_DIR / "Rockbox.v99.apk", SYSTEM_DIR / "Rockbox.dump.apk",
        SYSTEM_DIR / "libmisc.dump.so", SYSTEM_DIR / "librockbox.dump.so",
        SYSTEM_DIR / "broker.dump.sh", PACKAGE, BASE, BROKER,
        BUILD / "apps" / "lang" / "english.lng",
        BUILD / "apps" / "plugins" / "pictureflow" / "pictureflow.rock",
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    check("required_artifacts", not missing, missing or "all present")
    if missing:
        raise SystemExit("Missing V99 artifacts")

    main_menu = (RB / "apps" / "menus" / "main_menu.c").read_text()
    playback_menu = (RB / "apps" / "menus" / "playback_menu.c").read_text()
    framebuffer = (APP / "RockboxFramebuffer.java").read_text()
    external = (APP / "Helper" / "ExternalAppsManager.java").read_text()
    service = (APP / "RockboxService.java").read_text()
    provider = (APP / "Y2BootRouteProvider.java").read_text()
    storage = (APP / "Y2StorageReceiver.java").read_text()
    pictureflow = (RB / "apps" / "plugins" / "pictureflow" / "pictureflow.c").read_text()
    broker = BROKER.read_text()

    check(
        "settings_menu_and_resource_contract",
        "&volume_longpress_skip," in playback_menu
        and "&volume_longpress_skip," not in main_menu
        and "android_fm_radio_launch()" in main_menu
        and "android_bluetooth_settings_launch()" in main_menu
        and 'Y2_CONFIG_VERSION = "27"' in service
        and 'Y2_RESOURCE_VERSION = "25"' in service,
        "volume skip is under Playback; existing config is preserved; corrected resources refresh",
    )
    check(
        "haptic_and_external_activity_fixes",
        "vibrator.cancel();" in framebuffer
        and '"com.innioasis.y2", "com.innioasis.y1.fm.FMMainActivity"' in external
        and "postDelayed(new Runnable()" in external
        and "}, 250L);" in external,
        "zero cancels haptics; FM is explicit; launch waits for held input release",
    )
    check(
        "clock_broker_contract",
        "CLOCK_REQUEST_URI" in provider and "CLOCK_RESPONSE_URI" in provider
        and "using root clock broker" in service
        and 'CLOCK_SETTER="/system/bin/y2_clock_set"' in broker
        and 'CLOCK_OUTPUT=$("$CLOCK_SETTER" "$CLOCK_VALUE" 2>&1)' in broker
        and "verified-writer-missing" in broker
        and "EXPECTED_BOOT_ID" in broker and "request_id" in broker,
        "current-boot request/response mailbox, verified native clock setter and acknowledgement",
    )
    check(
        "pictureflow_and_usb_contract",
        "#define CACHE_VERSION 5" in pictureflow
        and "preload_visible_slides" in pictureflow
        and "rb->rename(temporary, filename)" in pictureflow
        and "return NULL;" in pictureflow
        and "clearUsbStorageWindow" in storage,
        "validated atomic art cache with visible preloads; duplicate unarmed USB recovery suppressed",
    )

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        libmisc = archive.read("lib/armeabi/libmisc.so")
        librockbox = archive.read("lib/armeabi/librockbox.so")
    with zipfile.ZipFile(io.BytesIO(libmisc)) as resources, zipfile.ZipFile(FULL) as full:
        apk_english = resources.read(".rockbox/langs/english.lng")
        apk_pf = resources.read(".rockbox/rocks/demos/pictureflow.rock")
        full_english = full.read(".rockbox/langs/english.lng")
    dex_tokens = (
        b"y2_rockbox_v99_runtime_completion_marker.txt",
        b"clock_request", b"clock_response", b"RockboxTime:clock broker",
        b"com.innioasis.y1.fm.FMMainActivity",
    )
    absent = [token.decode() for token in dex_tokens if token not in dex]
    check(
        "apk_identity_crc_and_payloads",
        apk_bad is None and sha256(APK) == EXPECTED_APK
        and sha256(FULL) == EXPECTED_FULL and not absent
        and apk_english == full_english == (BUILD / "apps/lang/english.lng").read_bytes()
        and apk_pf == (BUILD / "apps/plugins/pictureflow/pictureflow.rock").read_bytes(),
        {"crc": apk_bad, "apk_sha256": sha256(APK), "full_sha256": sha256(FULL),
         "missing_dex_tokens": absent, "english_sha256": sha256_bytes(apk_english),
         "pictureflow_sha256": sha256_bytes(apk_pf)},
    )

    system_checks = (
        (SYSTEM_DIR / "Rockbox.v99.apk").read_bytes() == APK.read_bytes(),
        (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
        (SYSTEM_DIR / "libmisc.dump.so").read_bytes() == libmisc,
        (SYSTEM_DIR / "librockbox.dump.so").read_bytes() == librockbox,
        (SYSTEM_DIR / "broker.dump.sh").read_bytes() == BROKER.read_bytes(),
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
        ["python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
         str(SYSTEM_DIR / "system.img")], capture_output=True, text=True, timeout=60)
    check(
        "system_exact_readback_and_filesystem",
        sha256(SYSTEM_DIR / "system.img") == EXPECTED_SYSTEM
        and all(system_checks) and fsck.returncode in (0, 1)
        and "filesystem error" not in (fsck.stdout + fsck.stderr).lower()
        and sparse.returncode == 0
        and json.loads(sparse.stdout).get("has_fill_chunks") is False,
        {"system_sha256": sha256(SYSTEM_DIR / "system.img"),
         "exact_readbacks": list(system_checks), "e2fsck_returncode": fsck.returncode,
         "sparse": sparse.stdout.strip()},
    )

    with zipfile.ZipFile(BASE) as archive:
        base = {name: archive.read(name) for name in builder.FIRMWARE_FILES}
    with zipfile.ZipFile(PACKAGE) as archive:
        package_bad = archive.testzip()
        members = {name: archive.read(name) for name in builder.FIRMWARE_FILES}
        manifest = json.loads(archive.read(
            "y2-v99-runtime-completion-innioasis-full.json"))
    changed = [name for name in builder.FIRMWARE_FILES if members[name] != base[name]]
    expected_changed = ["boot.img", "recovery.img", "logo.bin", "system.img"]
    check(
        "package_identity_scope_and_deferrals",
        package_bad is None and sha256(PACKAGE) == EXPECTED_PACKAGE
        and changed == expected_changed and members["lk.bin"] == base["lk.bin"]
        and manifest["deferred"] == [
            "power-button hold/lock and full-wheel unlock", "Wi-Fi",
            "public update-safe installer"]
        and all(manifest["image_sha256"].get(name) == sha256_bytes(data)
                for name, data in members.items()
                if name != "MT6582_Android_scatter.txt"),
        {"crc": package_bad, "package_sha256": sha256(PACKAGE),
         "changed_from_v88": changed, "lk_preserved": members["lk.bin"] == base["lk.bin"],
         "deferred": manifest["deferred"]},
    )

    route_ok = True
    route_detail = {}
    for image_name in ("boot.img", "recovery.img"):
        before_entries, before_parts, _, before_label = builder.PATCHER.ramdisk(base[image_name])
        after_entries, after_parts, _, after_label = builder.PATCHER.ramdisk(members[image_name])
        before = {entry["name"]: entry["data"] for entry in before_entries}
        after = {entry["name"]: entry["data"] for entry in after_entries}
        this_ok = (
            after_parts["kernel"] == before_parts["kernel"] and after_label == before_label
            and after[builder.ROUTE_SCRIPT] == builder.patch_route_script(before[builder.ROUTE_SCRIPT])
            and after[builder.ROUTE_GUARD] == builder.patch_route_guard(before[builder.ROUTE_GUARD])
            and after[builder.USB_GUARD] == builder.patch_usb_guard(before[builder.USB_GUARD])
            and b"timed_output/vibrator/enable" in after[builder.ROUTE_SCRIPT]
            and b"am force-stop com.innioasis.y2" in after[builder.USB_GUARD]
        )
        route_ok &= this_ok
        route_detail[image_name] = {"passed": this_ok,
                                    "kernel_sha256": sha256_bytes(after_parts["kernel"])}
    check("boot_recovery_exact_script_patches", route_ok, route_detail)

    passed = sum(item["passed"] for item in checks.values())
    report = {
        "candidate": "y2-v99-runtime-completion",
        "status": "offline-pass-explicit-physical-approval-required"
        if passed == len(checks) else "fail",
        "passed": passed, "total": len(checks), "all_passed": passed == len(checks),
        "apk_sha256": sha256(APK), "system_sha256": sha256(SYSTEM_DIR / "system.img"),
        "package_sha256": sha256(PACKAGE), "checks": checks,
        "physical_execution_started": False, "device_accessed": False,
    }
    text = json.dumps(report, indent=2) + "\n"
    (LOG_DIR / "validation.json").write_text(text, encoding="utf-8")
    lines = ["Y2 V99 runtime-completion offline validation",
             f"Result: {passed}/{len(checks)} passed", ""]
    lines.extend(f"{'PASS' if item['passed'] else 'FAIL'} {name}: {item['detail']}"
                 for name, item in checks.items())
    (LOG_DIR / "validation-summary.txt").write_text("\n".join(lines) + "\n",
                                                    encoding="utf-8")
    print(json.dumps({"status": report["status"], "passed": passed,
                      "total": len(checks), "package_sha256": sha256(PACKAGE),
                      "physical_execution_started": False, "device_accessed": False}, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
