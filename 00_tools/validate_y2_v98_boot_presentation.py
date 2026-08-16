#!/usr/bin/env python3
"""Offline source, binary, boot-chain and package gate for Y2 V98."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RB = ROOT / "11_rockbox_android" / "rockbox-y1"
APP = RB / "android" / "src" / "org" / "rockbox"
APK = (
    ROOT / "build-intermediates" / "rockbox-android-y2-v98-boot-presentation"
    / "rockbox-y2-v98-boot-presentation.apk"
)
SYSTEM_DIR = (
    ROOT / "build-intermediates"
    / "y2-rockbox-system-prototype-v98-boot-presentation"
)
PACKAGE = (
    ROOT / "build-intermediates"
    / "y2-v98-boot-presentation-innioasis-full.zip"
)
BASE = (
    ROOT / "local-inputs" / "firmware" / "released-v88"
    / "Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip"
)
LOG_DIR = ROOT / "Progress logs" / "v98-offline-validation"
EXPECTED_APK = "ADCE6DC18BFF0B288BE76012D6E5823111971A0D8DE8458C7C68D175DEE761C7"
EXPECTED_SYSTEM = "27248737C177634C132B02E8ED46045D9A3CABA9459687379C184316F6FF171E"
EXPECTED_PACKAGE = "32500A9CAA3F86FBB02B68388F8CD3A20186EF8CDD5D4A0B6ED4B50D5D1C7237"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v98 = load("v98_validation_builder", ROOT / "00_tools" / "build_y2_v98_boot_presentation_full.py")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    required = (
        APK, SYSTEM_DIR / "system.img", SYSTEM_DIR / "Rockbox.v98.apk",
        SYSTEM_DIR / "Rockbox.dump.apk", SYSTEM_DIR / "librockbox.dump.so",
        PACKAGE, BASE,
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    check("required_artifacts", not missing, missing or "all present")
    if missing:
        raise SystemExit("Missing V98 artifacts")

    service = (APP / "Y2RouteShieldService.java").read_text()
    rockbox_service = (APP / "RockboxService.java").read_text()
    external_c = (
        RB / "firmware" / "target" / "hosted" / "android"
        / "external-apps-android.c"
    ).read_text()
    main_c = (RB / "apps" / "main.c").read_text()
    menu_c = (RB / "apps" / "menu.c").read_text()

    check(
        "root_menu_owned_handoff",
        "ACTION_ROOT_READY" in service
        and "first native frame retained" in service
        and "rockbox-root-menu-ready" in service
        and "notifyRockboxRootReady" in rockbox_service
        and "android_rockbox_root_ready" in external_c
        and "if (menu == &root_menu_)" in menu_c
        and "android_rockbox_root_ready();" in menu_c,
        "first framebuffer cannot expose the native title; root draw owns release",
    )
    check(
        "native_android_logo_suppressed",
        "#if (CONFIG_PLATFORM & PLATFORM_ANDROID)" in main_c
        and "Android route shield owns boot presentation" in main_c
        and main_c.index("Android route shield owns boot presentation")
            < main_c.index("unsigned char version[32]"),
        "show_logo_boot returns before rendering on Android",
    )
    check(
        "animation_preloaded_before_overlay",
        "pendingBootShieldReason = reason;" in service
        and "loadBootFrames();" in service
        and "showPreparedBootShield(pendingBootShieldReason);" in service
        and service.index("Expected 39 boot frames")
            < service.rindex("showPreparedBootShield(pendingBootShieldReason);")
        and "animation.setImageBitmap(bootFrames.get(0));" in service,
        "all 39 frames decode before the system window is added with frame zero",
    )

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
        librockbox = archive.read("lib/armeabi/librockbox.so")
    dex_tokens = (
        b"y2_rockbox_v98_boot_presentation_marker.txt",
        b"ROUTE_SHIELD_ROOT_READY",
        b"root menu ready signalled to route shield",
        b"first native frame retained",
        b"boot continuation ready",
    )
    absent = [token.decode() for token in dex_tokens if token not in dex]
    check(
        "apk_crc_identity_and_tokens",
        apk_bad is None and sha256(APK) == EXPECTED_APK and not absent
        and b"notifyRockboxRootReady" in librockbox,
        {"crc": apk_bad, "sha256": sha256(APK), "absent": absent},
    )
    check(
        "system_exact_apk_and_image",
        sha256(SYSTEM_DIR / "system.img") == EXPECTED_SYSTEM
        and (SYSTEM_DIR / "Rockbox.v98.apk").read_bytes() == APK.read_bytes()
        and (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
        {"system_sha256": sha256(SYSTEM_DIR / "system.img")},
    )

    with zipfile.ZipFile(BASE) as archive:
        base = {name: archive.read(name) for name in v98.FIRMWARE_FILES}
    with zipfile.ZipFile(PACKAGE) as archive:
        package_bad = archive.testzip()
        members = {name: archive.read(name) for name in v98.FIRMWARE_FILES}
        manifest = json.loads(archive.read(
            "y2-v98-boot-presentation-innioasis-full.json"))

    lk_diffs = [i for i, (old, new) in enumerate(zip(base["lk.bin"], members["lk.bin"]))
                if old != new]
    expected_lk_diffs = list(range(0x7A2, 0x7A6)) + list(range(0x84E, 0x852))
    check(
        "lk_exact_backlight_suppression",
        len(base["lk.bin"]) == len(members["lk.bin"])
        and lk_diffs == expected_lk_diffs
        and members["lk.bin"][0x7A2:0x7A6] == bytes.fromhex("00bf00bf")
        and members["lk.bin"][0x84E:0x852] == bytes.fromhex("00bf00bf"),
        {"changed_byte_offsets": [f"0x{x:x}" for x in lk_diffs]},
    )

    route_detail = {}
    route_ok = True
    for image_name in ("boot.img", "recovery.img"):
        before_entries, before_parts, _, before_label = v98.PATCHER.ramdisk(base[image_name])
        after_entries, after_parts, _, after_label = v98.PATCHER.ramdisk(members[image_name])
        before_route = next(entry["data"] for entry in before_entries
                            if entry["name"] == v98.ROUTE_SCRIPT)
        after_route = next(entry["data"] for entry in after_entries
                           if entry["name"] == v98.ROUTE_SCRIPT)
        expected_route = v98.patch_route_script(before_route)
        this_ok = (
            after_route == expected_route
            and after_parts["kernel"] == before_parts["kernel"]
            and after_label == before_label
            and b'if [ "$BOOT_COMPLETE" -eq 1 ] &&' not in after_route
            and b'if [ "$ROUTE_STORAGE_READY" -eq 1 ]; then' in after_route
        )
        route_ok = route_ok and this_ok
        route_detail[image_name] = {
            "passed": this_ok,
            "kernel_sha256": sha256_bytes(after_parts["kernel"]),
            "route_sha256": sha256_bytes(after_route),
        }
    check("early_route_animation_owner", route_ok, route_detail)

    changed = [name for name in v98.FIRMWARE_FILES
               if members[name] != base[name]]
    expected_changed = ["lk.bin", "boot.img", "recovery.img", "logo.bin", "system.img"]
    image_hashes_match = all(
        manifest["image_sha256"].get(name) == sha256_bytes(data)
        for name, data in members.items()
        if name != "MT6582_Android_scatter.txt"
    )
    check(
        "package_crc_scope_hashes_and_deferrals",
        package_bad is None and sha256(PACKAGE) == EXPECTED_PACKAGE
        and changed == expected_changed and image_hashes_match
        and manifest["deferred"] == [
            "power-button hold/lock and full-wheel unlock",
            "Wi-Fi",
            "public update-safe installer",
        ],
        {"crc": package_bad, "sha256": sha256(PACKAGE),
         "changed_from_v88": changed, "image_hashes_match": image_hashes_match,
         "deferred": manifest["deferred"]},
    )

    passed = sum(1 for item in checks.values() if item["passed"])
    summary = {
        "candidate": "y2-v98-boot-presentation",
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "apk_sha256": sha256(APK),
        "system_sha256": sha256(SYSTEM_DIR / "system.img"),
        "package_sha256": sha256(PACKAGE),
        "checks": checks,
        "device_action": "none",
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    lines = [
        "Y2 V98 boot-presentation offline validation",
        f"Result: {passed}/{len(checks)} passed",
        "",
    ]
    for name, item in checks.items():
        lines.append(f"{'PASS' if item['passed'] else 'FAIL'} {name}: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    if not summary["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
