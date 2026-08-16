#!/usr/bin/env python3
"""Offline source and binary gate for the V97 integrated physical candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RB = ROOT / "11_rockbox_android" / "rockbox-y1"
APP = RB / "android" / "src" / "org" / "rockbox"
APK = (
    ROOT / "build-intermediates" / "rockbox-android-y2-v97-integrated-fixes"
    / "rockbox-y2-v97-integrated-fixes.apk"
)
SYSTEM = (
    ROOT / "build-intermediates"
    / "y2-rockbox-system-prototype-v97-integrated-fixes"
)
LOGO = (
    ROOT / "build-intermediates" / "y2-v97-integrated-fixes-branding"
    / "logo.bin"
)
V88 = (
    ROOT / "local-inputs" / "firmware" / "released-v88"
    / "Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip"
)
BROKER = ROOT / "00_tools" / "y2_v96_boot_save_broker.sh"
AUTOCONF = (
    ROOT / ".toolchains" / "container-home" / "work" / "y2-rockbox"
    / "12_build_outputs" / "rockbox-android-y2-build-v97-480x360"
    / "autoconf.h"
)
LOG_DIR = ROOT / "Progress logs" / "v97-offline-validation"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def load_branding():
    path = ROOT / "00_tools" / "build_y2_v97_branding.py"
    spec = importlib.util.spec_from_file_location("v97_branding", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    required = (
        APK, LOGO, AUTOCONF, SYSTEM / "system.img",
        SYSTEM / "Rockbox.v97.apk", SYSTEM / "Rockbox.dump.apk",
        SYSTEM / "libmisc.dump.so", SYSTEM / "librockbox.dump.so",
        SYSTEM / "broker.dump.sh", SYSTEM / "e2fsck.txt",
        SYSTEM / "sparse_analysis.txt", SYSTEM / "system.img.sha256.txt",
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    check("required_artifacts", not missing, missing or "all present")
    if missing:
        raise SystemExit("Missing V97 artifacts: " + ", ".join(missing))

    manifest_source = (RB / "android" / "AndroidManifest.xml").read_text()
    storage = (APP / "Y2StorageReceiver.java").read_text()
    shield = (APP / "Y2RouteShieldService.java").read_text()
    route_receiver = (APP / "Y2FirmwareRouteReceiver.java").read_text()
    home = (APP / "Y2FirmwareHomeActivity.java").read_text()
    service = (APP / "RockboxService.java").read_text()
    pcm = (APP / "RockboxPCM.java").read_text()
    external_java = (APP / "Helper" / "ExternalAppsManager.java").read_text()
    keymap = (RB / "apps" / "keymaps" / "keymap-android.c").read_text()
    settings_h = (RB / "apps" / "settings.h").read_text()
    settings_list = (RB / "apps" / "settings_list.c").read_text()
    button = (
        RB / "firmware" / "target" / "hosted" / "android"
        / "button-android.c"
    ).read_text()
    external_c = (
        RB / "firmware" / "target" / "hosted" / "android"
        / "external-apps-android.c"
    ).read_text()
    fm_menu = (RB / "apps" / "menus" / "fm_radio_app_menu.c").read_text()

    check(
        "stock_first_usb_activity_without_rockbox_state",
        'Y2BootState.BOOT_STOCK.equals(route)' in storage
        and "Stock USB activity requested" in storage
        and "launchUsbStorageUi(context)" in storage
        and storage.index("Stock USB activity requested")
            < storage.index("Y2BootState.noteUsbStorageWindow(context, action)"),
        "Stock requests SystemUI then returns before Rockbox USB state",
    )
    check(
        "continuous_route_animation_handoff",
        'new ZipFile("/system/media/bootanimation.zip")' in shield
        and "Expected 39 boot frames" in shield
        and "BOOT_FRAME_MS = 50L" in shield
        and "ACTION_BEGIN_STOCK" in shield
        and "stock-first-window" in shield
        and "ACTION_BEGIN_STOCK" in route_receiver
        and "ACTION_BEGIN_STOCK" in home,
        "39-frame 20-fps continuation covers Rockbox, Settings and Stock",
    )
    check(
        "wps_direct_root_and_deliberate_context",
        "ACTION_WPS_MENU,          BUTTON_BACK|BUTTON_REL" in keymap
        and "ACTION_WPS_BROWSE,        BUTTON_BACK|BUTTON_REPEAT" in keymap
        and "ACTION_WPS_MENU,          BUTTON_MENU|BUTTON_REL" in keymap
        and "ACTION_WPS_CONTEXT,       BUTTON_MENU|BUTTON_REPEAT" in keymap,
        "short Back/Menu=root; long Back=browser; long Menu=context",
    )
    check(
        "optional_volume_longpress_skip",
        "bool volume_longpress_skip" in settings_h
        and "OFFON_SETTING(0, volume_longpress_skip" in settings_list
        and "volume_longpress_pending" in button
        and "BUTTON_MEDIA_NEXT : BUTTON_MEDIA_PREV" in button
        and "button_queue_post(volume_button | BUTTON_REL" in button,
        "off by default; short release is volume; one held action is skip",
    )
    check(
        "fm_component_probe_bridge",
        "public boolean launchFMRadio()" in external_java
        and "public boolean launchFMRadio()" in service
        and "int android_fm_radio_launch(void)" in external_c
        and "android_fm_radio_launch()" in fm_menu
        and "com.innioasis.y1.fm.FMMainActivity" in external_java,
        "root menu uses Java component/package probing through JNI",
    )
    check(
        "retained_runtime_features",
        "setSystemTime(final String dateString)" in service
        and "wheel_vibration_intensity" in button
        and "launchBluetoothSettings" in service
        and "refreshBluetoothRoute" in pcm
        and "pictureflow.rock" in service,
        "time/date, haptics, Bluetooth/A2DP and PictureFlow retained",
    )

    with zipfile.ZipFile(APK) as archive:
        bad = archive.testzip()
        dex = archive.read("classes.dex")
        binary_manifest = archive.read("AndroidManifest.xml")
        apk_libmisc = archive.read("lib/armeabi/libmisc.so")
        apk_librockbox = archive.read("lib/armeabi/librockbox.so")
    dex_tokens = (
        b"y2_rockbox_v97_integrated_fixes_marker.txt",
        b"97-integrated-fixes",
        b"Stock USB activity requested",
        b"boot continuation ready",
        b"FMRadio:request source=rockbox-root-menu",
        b"Finishing startup...",
        b"y2.boot_save.ready",
    )
    absent = [token.decode() for token in dex_tokens if token not in dex]
    check("apk_crc_and_compiled_tokens",
          bad is None and not absent
          and b"Volume Long-Press Track Skip" in apk_librockbox,
          {"crc": bad, "absent": absent,
           "settings_label_in_resources":
               b"Volume Long-Press Track Skip" in apk_librockbox})
    manifest_tokens = (
        "android.intent.category.HOME", "org.rockbox.y2.bootroutes",
        "android.permission.GET_TASKS", "android.permission.SET_TIME",
    )
    absent_manifest = [
        token for token in manifest_tokens
        if token.encode("utf-16le") not in binary_manifest
    ]
    check(
        "compiled_manifest_contract",
        not absent_manifest
        and 'android:versionCode="97"' in manifest_source
        and 'android:versionName="1.0-v97"' in manifest_source,
        absent_manifest or "V97 HOME/system-app permissions present",
    )

    sdk = os.environ.get("ANDROID_SDK_PATH", "")
    aapt = Path(sdk) / "build-tools" / "19.1.0" / "aapt"
    badging = subprocess.run(
        [str(aapt), "dump", "badging", str(APK)],
        capture_output=True, text=True, timeout=30,
    ) if aapt.is_file() else None
    package_line = "" if badging is None else next(
        (line for line in badging.stdout.splitlines() if line.startswith("package: ")),
        "",
    )
    check(
        "apk_identity_and_geometry",
        badging is not None and badging.returncode == 0
        and "name='org.rockbox'" in package_line
        and "versionCode='97'" in package_line
        and "versionName='1.0-v97'" in package_line
        and "#define LCD_WIDTH 480" in AUTOCONF.read_text()
        and "#define LCD_HEIGHT 360" in AUTOCONF.read_text(),
        package_line or "aapt unavailable",
    )

    apk_bytes = APK.read_bytes()
    embedded_ok = (
        (SYSTEM / "Rockbox.v97.apk").read_bytes() == apk_bytes
        and (SYSTEM / "Rockbox.dump.apk").read_bytes() == apk_bytes
        and (SYSTEM / "libmisc.dump.so").read_bytes() == apk_libmisc
        and (SYSTEM / "librockbox.dump.so").read_bytes() == apk_librockbox
        and (SYSTEM / "broker.dump.sh").read_bytes() == BROKER.read_bytes()
    )
    check("system_embeds_exact_components", embedded_ok,
          {"apk": sha256(APK), "broker": sha256(BROKER)})

    e2fsck = (SYSTEM / "e2fsck.txt").read_text()
    sparse = json.loads((SYSTEM / "sparse_analysis.txt").read_text())
    system_hash = sha256(SYSTEM / "system.img")
    record_hash = (SYSTEM / "system.img.sha256.txt").read_text().split()[0].upper()
    check(
        "system_filesystem_and_sparse_image",
        all(f"Pass {number}:" in e2fsck for number in range(1, 6))
        and not any(token in e2fsck.lower()
                    for token in ("error", "corrupt", "inconsisten"))
        and sparse.get("header", {}).get("magic") == 0xED26FF3A
        and sparse.get("has_fill_chunks") is False
        and sparse.get("sha256", "").upper() == system_hash
        and record_hash == system_hash,
        {"sha256": system_hash, "bytes": (SYSTEM / "system.img").stat().st_size},
    )

    branding = load_branding()
    with zipfile.ZipFile(V88) as archive:
        base_logo = archive.read("logo.bin")
    _, original = branding.unpack_logo(base_logo)
    _, built = branding.unpack_logo(LOGO.read_bytes())
    black = bytes(branding.WIDTH * branding.HEIGHT * 2)
    check(
        "pre_animation_static_logo_suppressed",
        built[0] == black and built[38] == black
        and all(built[index] == original[index] for index in range(1, 38)),
        {"sha256": sha256(LOGO), "black_slots": [0, 38],
         "preserved_slots": "1-37"},
    )

    syntax = subprocess.run(
        ["python3", "-m", "py_compile",
         str(ROOT / "00_tools" / "build_y2_v97_branding.py"), str(Path(__file__))],
        capture_output=True, text=True,
    )
    check("tools_parse", syntax.returncode == 0, syntax.stderr)

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "candidate": "V97 integrated fixes",
        "status": "pass" if passed == total else "fail",
        "passed": passed,
        "total": total,
        "apk_sha256": sha256(APK),
        "system_sha256": system_hash,
        "logo_sha256": sha256(LOGO),
        "device_action": "none",
        "checks": checks,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# V97 Integrated-Fixes Offline Validation", "",
        f"Result: **{passed}/{total} checks passed**", "Device action: `none`", "",
    ]
    for name, item in checks.items():
        lines.append(f"- [{'x' if item['passed'] else ' '}] `{name}`: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    print(f"Checks: {passed}/{total} passed")
    print(json.dumps({
        "status": report["status"], "apk_sha256": report["apk_sha256"],
        "system_sha256": report["system_sha256"],
        "logo_sha256": report["logo_sha256"], "device_action": "none",
    }, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
