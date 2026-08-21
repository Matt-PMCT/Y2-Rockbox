#!/usr/bin/env python3
"""Focused offline validation for Beta v1.2.0 item 4 Overlay V5."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-01-boot-feedback-v6-recovery-test.zip"
PACKAGE = WORK / "beta2-04-overlay-v5-test.zip"
APK = (WORK / "rockbox-android-y2-v99-runtime-completion"
       / "rockbox-y2-v99-runtime-completion.apk")
SYSTEM_DIR = WORK / "y2-rockbox-system-prototype-v99-runtime-completion"
SYSTEM = SYSTEM_DIR / "system.img"
SOURCE = ROOT / "11_rockbox_android" / "rockbox-y1"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    java = SOURCE / "android/src/org/rockbox"
    activity = (java / "RockboxActivity.java").read_text()
    state = (java / "Y2BootState.java").read_text()
    shield = (java / "Y2RouteShieldService.java").read_text()
    provider = (java / "Y2BootRouteProvider.java").read_text()
    authorization = (java / "Y2RockboxLaunchAuthorization.java").read_text()
    usb_authority = (java / "Y2RockboxUsbSessionAuthority.java").read_text()
    manifest_source = (SOURCE / "android/AndroidManifest.xml").read_text()
    usb_ready_method = state[
        state.index("public static boolean isRockboxUsbSessionReady"):
        state.index("public static void noteExpectedRockboxExit")]

    check("authorization_precedes_launch_guard",
          activity.index("Y2RockboxLaunchAuthorization.adopt")
          < activity.index("Y2BootState.canLaunchRockbox"),
          "main process adopts serialized authorization before launch guard")
    launch_method = shield.index("private void launchRockbox")
    check("authorization_precedes_activity_start",
          shield.index("Y2RockboxLaunchAuthorization.arm", launch_method)
          < shield.index("startActivity(activity)", launch_method),
          "route process commits Binder authorization before startActivity")
    check("single_owner_provider_mailbox",
          all(token in provider for token in (
              "ROCKBOX_LAUNCH_AUTHORIZATION",
              "rockboxLaunchStore.edit().clear()",
              "requireAppCaller()",
              "isCurrentBootId(bootId)",
              "AUTHORIZED_ELAPSED_MS")),
          "same-UID, boot-bound launch mailbox in :bootroutes provider")
    check("authorization_scope_and_freshness",
          all(token in authorization for token in (
              "AUTHORIZATION_MAX_AGE_MS = 15000L",
              "currentBootId.equals(bootId)",
              "Y2BootState.BOOT_ROCKBOX.equals(route)",
              "age <= AUTHORIZATION_MAX_AGE_MS",
              "transport=binder-provider")),
          "wrong boot, route, protocol, or stale authorization fails closed")
    check("process_state_isolation",
          'PROCESS_PREFS = "y2_rockbox_process_state"' in state
          and state.count("SharedPreferences p = processPrefs(context);") >= 3
          and "binderAuthorized || (BOOT_ROCKBOX.equals(selected)" in state,
          "PID/health bookkeeping cannot rewrite route/USB preferences")
    check("route_owned_usb_completion",
          "route process owns USB return" in activity
          and "Y2RouteShieldService:single-owner launch" in shield,
          "main process does not complete Binder-authorized USB return")
    check("fullscreen_and_live_mount_repairs_preserved",
          "Y2_FULLSCREEN_UI_FLAGS" in activity
          and "verifiedMountedReturn" in activity
          and "live mounted storage overrides" in activity
          and 'android:theme="@android:style/Theme.Black.NoTitleBar.Fullscreen"'
              in manifest_source,
          "Overlay V1/V2 behavior remains present")
    check("owned_usb_return_survives_stale_preferences",
          "retain owned USB return across" in shield
          and "boolean ownedUsbReturn = mode == MODE_USB_RETURN" in shield
          and "!ownedUsbReturn && !Y2BootState.isUsbReturnPending" in shield,
          "route-process ownership cannot be cancelled by a stale preference snapshot")
    check("fullscreen_lifecycle_and_shield_window",
          all(token in activity for token in (
              "onResume-after-visible", "scheduleFullscreenReasserts",
              "onPostResume", "observedFlags=", "FLAG_FORCE_NOT_FULLSCREEN"))
          and "params.systemUiVisibility = Y2_FULLSCREEN_UI_FLAGS" in shield,
          "activity and shield retain immersive ownership through vendor lifecycle resets")
    check("boot_bound_usb_session_provider",
          all(token in provider for token in (
              "ROCKBOX_USB_SESSION_AUTHORITY",
              "ROCKBOX_USB_SESSION_STORE",
              "rockboxUsbSessionStore.edit().clear()",
              "isCurrentBootId(bootId)",
              "Y2BootState.BOOT_ROCKBOX.equals(route)")),
          "single-owner provider stores only current-boot Rockbox USB readiness")
    check("usb_session_authority_transfer",
          all(token in usb_authority for token in (
              "ROCKBOX_USB_SESSION_URI", "currentBootId.equals(bootId)",
              "Y2BootState.BOOT_ROCKBOX.equals(route)",
              "transport=binder-provider"))
          and "Y2RockboxUsbSessionAuthority.markReady" in state
          and "Y2RockboxUsbSessionAuthority.isReady" in state
          and usb_ready_method.index("Y2RockboxUsbSessionAuthority.isReady")
              < usb_ready_method.index("KEY_ROCKBOX_USB_SESSION_READY, false"),
          "native-main readiness transfers to :route without launch-token age")

    with zipfile.ZipFile(APK) as archive:
        apk_bad = archive.testzip()
        dex = archive.read("classes.dex")
    dex_tokens = (
        b"beta2-04-overlay-v5",
        b"RockboxLaunchAuthorization:armed",
        b"RockboxLaunchAuthorization:adopt ",
        b"accepted",
        b"transport=binder-provider",
        b"y2_rockbox_process_state",
        b"binderAuthorized=",
        b"route process owns USB return completion after first framebuffer",
        b"retain owned USB return across stale preference state",
        b"RockboxActivity:fullscreen settle scheduled reason=",
        b"observedFlags=",
        b"rockbox_usb_session",
        b"y2_rockbox_usb_session_ipc",
        b"RockboxUsbSessionAuthority:mark ",
        b"owner=binder-session-authority",
    )
    missing = [token.decode() for token in dex_tokens if token not in dex]
    check("apk_identity_and_bytecode", apk_bad is None and not missing,
          {"crc": apk_bad, "missing": missing, "sha256": sha256(APK)})

    aapt = subprocess.run([
        "docker", "run", "--rm", "--platform", "linux/amd64",
        "-v", f"{ROOT}:/workspace/y2-rbox", "--entrypoint",
        "/opt/android/android-sdk/build-tools/19.1.0/aapt",
        "y2-legacy-android:20260804", "dump", "badging",
        "/workspace/y2-rbox/build-intermediates/rockbox-android-y2-v99-runtime-completion/rockbox-y2-v99-runtime-completion.apk",
    ], capture_output=True, text=True, timeout=60)
    check("apk_manifest_identity",
          aapt.returncode == 0
          and "versionCode='104'" in aapt.stdout
          and "versionName='1.0-beta2-04-overlay-v5'" in aapt.stdout,
          {"returncode": aapt.returncode})

    system_checks = [
        (SYSTEM_DIR / "Rockbox.v99.apk").read_bytes() == APK.read_bytes(),
        (SYSTEM_DIR / "Rockbox.dump.apk").read_bytes() == APK.read_bytes(),
    ]
    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    sparse = subprocess.run([
        sys.executable, str(ROOT / "00_tools/y2_sparse_compat.py"), str(SYSTEM)
    ], capture_output=True, text=True, timeout=60)
    sparse_json = json.loads(sparse.stdout) if sparse.returncode == 0 else {}
    check("system_exact_readback_and_filesystem",
          all(system_checks)
          and "filesystem error" not in fsck_text.lower()
          and sparse.returncode == 0
          and sparse_json.get("has_fill_chunks") is False,
          {"exact_apk_readbacks": system_checks, "system_sha256": sha256(SYSTEM),
           "sparse": sparse_json})

    with zipfile.ZipFile(BASE) as base_archive, zipfile.ZipFile(PACKAGE) as package:
        base = {name: base_archive.read(name) for name in FIRMWARE_FILES}
        current = {name: package.read(name) for name in FIRMWARE_FILES}
        package_bad = package.testzip()
        package_manifest = json.loads(
                package.read("beta2-04-overlay-v5-test.json"))
    changed = [name for name in FIRMWARE_FILES if base[name] != current[name]]
    hashes_match = all(package_manifest["image_sha256"].get(name)
                       == sha256_bytes(current[name]) for name in FIRMWARE_FILES)
    check("package_scope_and_integrity",
          package_bad is None and changed == ["system.img"] and hashes_match
          and current["system.img"] == SYSTEM.read_bytes(),
          {"crc": package_bad, "changed_from_v6": changed,
           "hashes_match": hashes_match, "package_sha256": sha256(PACKAGE)})

    preserved = [name for name in FIRMWARE_FILES if name != "system.img"
                 and base[name] == current[name]]
    check("accepted_boot_storage_and_userdata_preserved",
          len(preserved) == len(FIRMWARE_FILES) - 1
          and all(name in preserved for name in (
              "boot.img", "recovery.img", "lk.bin", "userdata.img", "cache.img")),
          preserved)

    passed = sum(1 for result in results if result["passed"])
    report = {"candidate": "beta2-04-overlay-v5-test",
              "passed": passed, "total": len(results), "checks": results,
              "device_action": "none"}
    (WORK / "beta2-04-overlay-v5-focused-validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if passed != len(results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
