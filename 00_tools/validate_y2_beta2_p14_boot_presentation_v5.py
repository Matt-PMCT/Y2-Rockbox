#!/usr/bin/env python3
"""Focused offline validation for state-preserving P14 V5-V8 candidates."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
VARIANT = os.environ.get("Y2_P14_VALIDATION_VARIANT", "v5")
if VARIANT not in ("v5", "v6", "v7", "v8"):
    raise RuntimeError(f"unsupported P14 validation variant: {VARIANT}")
BUILD_ID = f"beta2-p14-boot-presentation-{VARIANT}"
P12_ROOT = ROOT.parent / "P05-volume-long-press-skip" / "build-intermediates"
BASE = P12_ROOT / "beta2-p12-volume-longpress-v5-p11-base-test.zip"
BASE_SHA = "1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491"
STEM = f"{BUILD_ID}-p12-base"
CANDIDATE = WORK / f"{STEM}-test.zip"
APK_DIR = WORK / f"rockbox-android-y2-{BUILD_ID}"
APK = APK_DIR / f"rockbox-y2-{BUILD_ID}.apk"
FULL = APK_DIR / f"rockbox-y2-{BUILD_ID}-full.zip"
MONITOR = APK_DIR / "y2_volume_hold"
ROUTE_SOURCE = ROOT / "00_tools/y2_p14_boot_route_v5.sh"
GUARD_SOURCE = ROOT / "00_tools/y2_p14_presentation_guard_v5.sh"
REPORT = WORK / f"{STEM}-focused-validation.json"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)
FOCUSED_SCATTER_SHA = (
    "DC2F0769ED4697FE16846FAB092A2D7FD91F6EA117957C9EC4B8EF5ECA83E658"
)
FOCUSED_ORDER = ("UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def command(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidate = Path(fallback)
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError(f"missing validation command: {name}")


def load_patcher():
    path = ROOT / "00_tools/build_y2_beta2_integrity_v3.py"
    spec = importlib.util.spec_from_file_location("p14_v5_validation", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PATCHER


def parse_downloads(scatter: bytes) -> tuple[str, ...]:
    names: list[str] = []
    for block in scatter.decode("utf-8").split("- partition_index: ")[1:]:
        fields: dict[str, str] = {}
        for raw in block.splitlines():
            if ":" in raw:
                key, value = raw.strip().split(":", 1)
                fields[key.strip()] = value.strip()
        if (fields.get("is_download", "").lower() == "true"
                and fields.get("file_name", "").upper() != "NONE"):
            names.append(fields["partition_name"].upper())
    return tuple(names)


def expected_script(path: Path) -> bytes:
    payload = path.read_bytes()
    if VARIANT in ("v6", "v7", "v8"):
        variant = VARIANT.encode("ascii")
        payload = payload.replace(b"p14-v5", b"p14-" + variant).replace(
            b"p14_v5", b"p14_" + variant).replace(
            b"presentation-v5", b"presentation-" + variant)
    if VARIANT in ("v7", "v8") and path.name == "y2_p14_presentation_guard_v5.sh":
        environment_anchor = b'ROCKBOX_MEDIA_RECEIVER=\'org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver\'\n'
        environment = b'''ROCKBOX_MEDIA_RECEIVER='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'\nCANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"\n\nBOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"\nBOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"\nANDROID_ROOT="/system"\nANDROID_DATA="/data"\nANDROID_STORAGE="/storage"\nexport BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE\n'''
        payload = payload.replace(environment_anchor, environment, 1)
        query_anchor = b'''    else\n        wait "$QUERY_PID" 2>/dev/null\n        QUERY=$(cat "$QUERY_FILE" 2>/dev/null)\n    fi\n'''
        query_diagnostic = b'''    else\n        wait "$QUERY_PID" 2>/dev/null\n        QUERY_EXIT=$?\n        QUERY=$(cat "$QUERY_FILE" 2>/dev/null)\n        echo "event=title-query-result exit=$QUERY_EXIT cycle=$CYCLE bytes=$(wc -c < \"$QUERY_FILE\" 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"\n        echo "$QUERY" >> "$LOG"\n    fi\n'''
        payload = payload.replace(query_anchor, query_diagnostic, 1)
    return payload


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    branch = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT, check=True,
        text=True, capture_output=True).stdout.strip()
    ancestry = subprocess.run(
        ["git", "merge-base", "--is-ancestor", "main", "HEAD"],
        cwd=ROOT).returncode
    check("branch_and_main_ancestry",
          branch == "beta2/01-boot-feedback-presentation-final"
          and ancestry == 0, {"branch": branch, "mainAncestor": ancestry == 0})
    check("exact_inputs_present",
          BASE.is_file() and file_digest(BASE) == BASE_SHA
          and all(path.is_file() for path in (CANDIDATE, APK, FULL, MONITOR)),
          {"base": file_digest(BASE), "candidate": file_digest(CANDIDATE),
           "apk": file_digest(APK)})

    with zipfile.ZipFile(BASE) as old_zip, zipfile.ZipFile(CANDIDATE) as new_zip:
        check("package_crc", old_zip.testzip() is None and new_zip.testzip() is None,
              {"base": old_zip.testzip(), "candidate": new_zip.testzip()})
        old = {name: old_zip.read(name) for name in old_zip.namelist()}
        new = {name: new_zip.read(name) for name in new_zip.namelist()}

    changed_images = [name for name in FIRMWARE_FILES
                      if name != "MT6582_Android_scatter.txt"
                      and old[name] != new[name]]
    check("minimal_partition_image_delta",
          changed_images == ["boot.img", "recovery.img", "system.img"],
          changed_images)
    preserved = ("EBR1", "EBR2", "MBR", "cache.img", "lk.bin", "logo.bin",
                 "preloader_eastaeon82_wet_kk.bin", "secro.img", "userdata.img")
    check("preserved_payloads_byte_exact",
          all(old[name] == new[name] for name in preserved), preserved)
    scatter = new["MT6582_Android_scatter.txt"]
    check("proven_five_target_scatter",
          digest(scatter) == FOCUSED_SCATTER_SHA
          and parse_downloads(scatter) == FOCUSED_ORDER,
          {"sha256": digest(scatter), "order": parse_downloads(scatter)})

    manifest = json.loads(new[f"{STEM}-test.json"])
    writer = manifest.get("writer", {})
    check("state_preserving_manifest",
          manifest.get("iteration") == {
              "v5": "v5-state-preserving-async-route",
              "v6": "v6-cross-process-route-race-repair",
              "v7": "v7-runtime-authenticated-title-release",
              "v8": "v8-benchmark-stable-visible-title-dwell",
          }[VARIANT]
          and manifest.get("base", {}).get("sha256") == BASE_SHA
          and manifest.get("changed_from_p12")
              == ["boot.img", "recovery.img", "system.img"]
          and writer.get("write_order") == list(FOCUSED_ORDER)
          and "CACHE" in writer.get("preserved", [])
          and "USRDATA" in writer.get("preserved", [])
          and writer.get("scatter_sha256") == FOCUSED_SCATTER_SHA,
          {"iteration": manifest.get("iteration"), "writer": writer})

    patcher = load_patcher()
    image_entries: dict[str, dict[str, bytes]] = {}
    kernels: dict[str, str] = {}
    for name in ("boot.img", "recovery.img"):
        entries, parts, *_ = patcher.ramdisk(new[name])
        image_entries[name] = {entry["name"]: entry["data"] for entry in entries}
        kernels[name] = digest(parts["kernel"])
    old_boot_entries, old_boot_parts, *_ = patcher.ramdisk(old["boot.img"])
    _, old_recovery_parts, *_ = patcher.ramdisk(old["recovery.img"])
    old_scripts = {entry["name"]: entry["data"] for entry in old_boot_entries}
    route = image_entries["boot.img"]["sbin/y2v36route.sh"]
    guard = image_entries["boot.img"]["sbin/y2v40routeguard.sh"]
    check("boot_recovery_scripts_and_kernels",
          route == image_entries["recovery.img"]["sbin/y2v36route.sh"]
          and guard == image_entries["recovery.img"]["sbin/y2v40routeguard.sh"]
          and kernels["boot.img"] == digest(old_boot_parts["kernel"])
          and kernels["recovery.img"] == digest(old_recovery_parts["kernel"]),
          kernels)
    check("embedded_variant_scripts_exact",
          route == expected_script(ROUTE_SOURCE)
          and guard == expected_script(GUARD_SOURCE),
          {"route": digest(route), "guard": digest(guard)})
    check("accepted_usb_and_earlydiag_exact",
          all(image_entries["boot.img"][name] == old_scripts[name]
              for name in ("sbin/y2v39usbguard.sh", "sbin/y2v54earlydiag.sh")),
          "P12 USB and early diagnostics retained")

    route_text = route.decode("ascii")
    route_tokens = (
        'bounded_command "$PACKAGE_RESULT" pm path "$REQUIRED_PACKAGE"',
        'am start -n "$ROUTER_HOME"',
        'setprop "$DISPATCH_PROPERTY" "$BOOT_ID"',
        "result=dispatch-accepted-nonblocking",
        "deferred_stock_isolation=begin",
    )
    start_index = route_text.index('am start -n "$ROUTER_HOME"')
    dispatch_index = route_text.index('setprop "$DISPATCH_PROPERTY" "$BOOT_ID"')
    check("real_readiness_and_nonblocking_dispatch",
          all(token in route_text for token in route_tokens)
          and "am start -W" not in route_text
          and 'pm path "$REQUIRED_PACKAGE"' in route_text
          and start_index < dispatch_index
          and route_text.index("deferred_stock_isolation=begin") > dispatch_index
          and "toolbox usleep" not in route_text,
          {token: token in route_text for token in route_tokens})
    rockbox_enables = (
        'pm enable "$ROCKBOX_ROUTE"', 'pm enable "$ROCKBOX_STORAGE"',
        'pm enable "$ROCKBOX_MEDIA"')
    check("rockbox_policy_prelaunch_only",
          all(route_text.count(token) == 1
                  and route_text.index(token) < start_index
                  for token in rockbox_enables), rockbox_enables)

    guard_text = guard.decode("ascii")
    check("authenticated_bounded_release",
          'TITLE_URI="content://org.rockbox.y2.bootroutes/title_ready"'
              in guard_text
          and 'QUERY_TICKS" -lt 3' in guard_text
          and "boot_id=$BOOT_ID" in guard_text
          and "rockbox-complete-final-title" in guard_text
          and "rockbox-root-ready-authenticated-fallback" in guard_text
          and 'setprop "$TITLE_PROPERTY" 1' in guard_text
          and "presentation-timeout" not in guard_text,
          {"queries": guard_text.count('$CONTENT" query'),
           "failOpen": "rockbox-foreground-transport-fail-open" in guard_text})
    if VARIANT in ("v7", "v8"):
        check("android_runtime_authenticated_title_query",
              'CANONICAL_BOOTCLASSPATH="/system/framework/core.jar:'
                  in guard_text
              and 'BOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"' in guard_text
              and 'BOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"'
                  in guard_text
              and 'ANDROID_ROOT="/system"' in guard_text
              and 'ANDROID_DATA="/data"' in guard_text
              and 'ANDROID_STORAGE="/storage"' in guard_text
              and "event=title-query-result" in guard_text,
              "content client receives the canonical KitKat runtime environment")
    with tempfile.TemporaryDirectory(prefix=f"y2-p14-{VARIANT}-shell-") as name:
        shell_results = {}
        for filename, payload in (("route.sh", route), ("guard.sh", guard)):
            path = Path(name) / filename
            path.write_bytes(payload)
            shell_results[filename] = subprocess.run(
                ["sh", "-n", str(path)], capture_output=True).returncode
    check("shell_scripts_parse",
          all(value == 0 for value in shell_results.values()), shell_results)

    source = ROOT / "11_rockbox_android/rockbox-y1"
    main_source = (source / "apps/main.c").read_text()
    service = (source / "android/src/org/rockbox/RockboxService.java").read_text()
    state = (source / "android/src/org/rockbox/Y2BootState.java").read_text()
    home = (source / "android/src/org/rockbox/Y2FirmwareHomeActivity.java").read_text()
    receiver = (source / "android/src/org/rockbox/Y2FirmwareRouteReceiver.java").read_text()
    shield = (source / "android/src/org/rockbox/Y2RouteShieldService.java").read_text()
    final_start = main_source.index("global_status.last_volume_change = 0;")
    final_end = main_source.index("root_menu();", final_start)
    final_block = main_source[final_start:final_end]
    title_sleep = ({
        "v5": "sleep(2 * HZ + HZ / 4);",
        "v6": "sleep(HZ + HZ / 4);",
        "v7": "sleep(HZ + HZ / 4);",
        "v8": "sleep(2 * HZ + HZ / 2);",
    }[VARIANT])
    check("clean_title_to_root_backing_store",
          final_block.index("show_logo_boot();")
              < final_block.index("android_rockbox_title_ready();")
              < final_block.index(title_sleep)
              < final_block.index("lcd_clear_display();")
          and "lcd_update" not in final_block[final_block.index(
              "lcd_clear_display();"):], final_block)
    if VARIANT in ("v7", "v8"):
        check("native_animation_brightness_owner",
              "PowerManager.PARTIAL_WAKE_LOCK" in shield
              and "PowerManager.SCREEN_BRIGHT_WAKE_LOCK" not in shield
              and "PowerManager.ACQUIRE_CAUSES_WAKEUP" not in shield
              and "brightnessOwner=native-animation" in shield
              and "bootPresentationWakeLock.acquire(BOOT_WAKE_LOCK_TIMEOUT_MS)"
                  in shield
              and "releaseBootPresentationWakeLock(reason)" in shield,
              "CPU continuity cannot change the panel brightness")
    else:
        check("bounded_brightness_owner",
              "PowerManager.SCREEN_BRIGHT_WAKE_LOCK" in shield
              and "BOOT_WAKE_LOCK_TIMEOUT_MS = 45000L" in shield
              and "bootPresentationWakeLock.acquire(BOOT_WAKE_LOCK_TIMEOUT_MS)" in shield
              and "releaseBootPresentationWakeLock(reason)" in shield,
              "wake lock is boot-only, bounded, and released by handoff cleanup")
    check("post_root_sleep_wake_contract",
          "markRockboxRootReady" in service
          and "KEY_ROCKBOX_ROOT_READY_BOOT_ID" in state
          and "isRockboxRootReadyThisBoot" in state
          and "holdForPostRootScreenLifecycle" in home
          and "owner=SCREEN_ON-receiver" in home
          and "screen-on reasserted existing Rockbox task ownership" in receiver,
          "HOME cannot turn the panel back on after root; SCREEN_ON restores singleTask")
    if VARIANT in ("v6", "v7", "v8"):
        check("cross_process_route_race_closed",
              "EXTRA_AUTHENTICATED_ROUTE" in shield
              and "EXTRA_AUTHENTICATED_BOOT_ID" in shield
              and "acceptAuthenticatedRouteStart" in shield
              and "route-shield-authenticated-intent" in shield
              and "addAuthenticatedRoute(coordinator, route);" in home
              and "addAuthenticatedRoute(coordinator, route, currentBootId);"
                  in receiver,
              "boot-ID-bound route is established inside :route before validation")
        check("endless_animation_watchdog",
              "ROCKBOX_SERVICE_FALLBACK_MS = 2000L" in home
              and "firmware-home-service-watchdog" in home
              and "fallback launched Rockbox" in home
              and "reject route start" in shield,
              "missing service authorization gets one bounded fallback launch")
    if VARIANT in ("v7", "v8"):
        framebuffer = (source / "android/src/org/rockbox/RockboxFramebuffer.java").read_text()
        guard_haptic_block = guard_text[guard_text.index('if [ -n "$RELEASE" ]'):]
        check("exactly_one_rockbox_destination_haptic",
              service.count("vibrator.vibrate(45L);") == 1
              and service.count("bootRootHapticPublished = true;") == 1
              and 'if { [ "$ROUTE" = "stock" ] || [ "$ROUTE" = "settings" ]; }'
                  in guard_haptic_block
              and 'echo 65 > /sys/class/timed_output/vibrator/enable'
                  in guard_haptic_block
              and "vibrate(total_ms)" in framebuffer,
              "boot haptic is one-shot; wheel haptics remain user-input-only")

    simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix=f"y2-p14-{VARIANT}-system-") as name:
        temp = Path(name)
        sparse, raw = temp / "system.img", temp / "system.raw"
        sparse.write_bytes(new["system.img"])
        subprocess.run([simg2img, str(sparse), str(raw)], check=True)

        def dump(target: str, filename: str) -> Path:
            output = temp / filename
            subprocess.run([debugfs, "-R", f"dump {target} {output.name}",
                            str(raw)], cwd=temp, check=True,
                           capture_output=True, text=True)
            return output

        system_apk = dump("/app/Rockbox.apk", "Rockbox.apk")
        system_native = dump("/lib/librockbox.so", "librockbox.so")
        animation = dump("/media/bootanimation.zip", "bootanimation.zip")
        binary = dump("/bin/bootanimation", "bootanimation")
        system_monitor = dump("/bin/y2_volume_hold", "y2_volume_hold")
        with zipfile.ZipFile(APK) as apk_zip:
            dex = apk_zip.read("classes.dex")
            apk_native = apk_zip.read("lib/armeabi/librockbox.so")
            resources = apk_zip.read("lib/armeabi/libmisc.so")
        check("system_embeds_exact_payloads",
              system_apk.read_bytes() == APK.read_bytes()
              and system_native.read_bytes() == apk_native
              and system_monitor.read_bytes() == MONITOR.read_bytes()
              and resources == FULL.read_bytes(),
              {"apk": file_digest(system_apk), "native": file_digest(system_native)})
        compiled_tokens = (
            BUILD_ID.encode(), b"rockbox_root_ready_boot_id",
            b"SCREEN_ON-receiver", b"boot presentation wake lock acquired",
            b"screen-on reasserted existing Rockbox task ownership",
            *((b"brightnessOwner=native-animation",)
              if VARIANT in ("v7", "v8") else ()))
        check("compiled_variant_contract",
              all(token in dex for token in compiled_tokens),
              {token.decode(): dex.count(token) for token in compiled_tokens})
        with zipfile.ZipFile(io.BytesIO(animation.read_bytes())) as archive:
            frames = [name for name in archive.namelist()
                      if name.startswith("part0/") and not name.endswith("/")]
            descriptor = archive.read("desc.txt")
        check("animation_single_cycle_and_custom_gate",
              len(frames) == 39
              and descriptor == b"480 360 20\np 0 0 part0\n"
              and binary.read_bytes().count(b"y2.bootanim.titlegate") == 1,
              {"frames": len(frames), "descriptor": descriptor.decode()})
        fsck = subprocess.run([e2fsck, "-fn", str(raw)],
                              capture_output=True, text=True)
        fsck_text = fsck.stdout + fsck.stderr
        check("system_filesystem_clean",
              fsck.returncode in (0, 1)
              and all(f"Pass {number}:" in fsck_text for number in range(1, 6))
              and not any(word in fsck_text.lower()
                          for word in ("unexpected inconsistency", "corrupt", "error")),
              fsck_text.strip().splitlines()[-1])

    check("no_device_action", manifest.get("device_action") == "none",
          manifest.get("device_action"))
    if VARIANT == "v8":
        android_manifest = (source / "android/AndroidManifest.xml").read_text()
        check("v8_benchmark_visible_title_budget",
              title_sleep in final_block
              and "android:versionCode=\"126\"" in android_manifest
              and "1.0-beta2-p14-boot-presentation-v8" in android_manifest
              and service.count(
                  "build=beta2-p14-boot-presentation-v8 versionCode=126") == 2
              and "build=beta2-p14-boot-presentation-v6 versionCode=124"
                  not in service,
              {"native_title_hold_seconds": 2.5,
               "measured_v7_guard_latency_seconds": 1.235,
               "predicted_visible_title_seconds": 1.265,
               "predicted_root_seconds": 27.73})
    passed = sum(1 for item in checks if item["passed"])
    report = {"status": "PASS" if passed == len(checks) else "FAIL",
              "passed": passed, "total": len(checks), "checks": checks,
              "candidate": str(CANDIDATE),
              "candidate_sha256": file_digest(CANDIDATE),
              "device_accessed": False}
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
