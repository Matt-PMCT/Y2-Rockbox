#!/usr/bin/env python3
"""Focused offline validation for the P14 V4 boot handoff candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
P12_ROOT = ROOT.parent / "P05-volume-long-press-skip" / "build-intermediates"
BASE = P12_ROOT / "beta2-p12-volume-longpress-v5-p11-base-test.zip"
BASE_SHA = "1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491"
STEM = "beta2-p14-boot-presentation-v4-p12-base"
CANDIDATE = WORK / f"{STEM}-test.zip"
APK_DIR = WORK / "rockbox-android-y2-beta2-p14-boot-presentation-v4"
APK = APK_DIR / "rockbox-y2-beta2-p14-boot-presentation-v4.apk"
FULL = APK_DIR / "rockbox-y2-beta2-p14-boot-presentation-v4-full.zip"
MONITOR = APK_DIR / "y2_volume_hold"
ROUTE_SOURCE = ROOT / "00_tools/y2_p14_boot_route_v4.sh"
GUARD_SOURCE = ROOT / "00_tools/y2_p14_presentation_guard_v3.sh"
REPORT = WORK / f"{STEM}-focused-validation.json"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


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
    spec = importlib.util.spec_from_file_location("p14_v4_validation", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.PATCHER


def debugfs(tool: str, raw: Path, request: str, cwd: Path) -> str:
    result = subprocess.run([tool, "-R", request, str(raw)], cwd=cwd,
                            check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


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
          and ancestry == 0, {"branch": branch, "ancestor": ancestry == 0})
    check("exact_accepted_p12_and_v4_inputs",
          BASE.is_file() and file_digest(BASE) == BASE_SHA
          and all(path.is_file() for path in (CANDIDATE, APK, FULL, MONITOR)),
          {"base": file_digest(BASE), "candidate": file_digest(CANDIDATE),
           "apk": file_digest(APK)})

    with zipfile.ZipFile(BASE) as old_zip, zipfile.ZipFile(CANDIDATE) as new_zip:
        check("package_crc", old_zip.testzip() is None and new_zip.testzip() is None,
              {"base": old_zip.testzip(), "candidate": new_zip.testzip()})
        old = {name: old_zip.read(name) for name in old_zip.namelist()}
        new = {name: new_zip.read(name) for name in new_zip.namelist()}

    changed = [name for name in FIRMWARE_FILES if old[name] != new[name]]
    check("minimal_partition_delta",
          changed == ["boot.img", "recovery.img", "system.img"], changed)
    unchanged = tuple(name for name in FIRMWARE_FILES if name not in changed)
    check("hardware_userdata_and_cache_exact",
          all(old[name] == new[name] for name in unchanged), unchanged)

    manifest = json.loads(new[f"{STEM}-test.json"])
    check("manifest_v4_lineage",
          manifest.get("iteration") == "v4-prelaunch-package-settle"
          and manifest.get("base", {}).get("sha256") == BASE_SHA
          and manifest.get("changed_from_p12") == changed
          and all(manifest.get("image_sha256", {}).get(name) == digest(new[name])
                  for name in FIRMWARE_FILES),
          {"iteration": manifest.get("iteration"),
           "base": manifest.get("base", {}).get("sha256")})
    goals = manifest.get("release_goals", {})
    check("physical_goal_contract",
          goals.get("responsive_rockbox_root_seconds") == "under 30.000"
          and goals.get("visible_order")
              == "SPYCE animation -> Rockbox title -> Rockbox root"
          and goals.get("panel_lit_black_frames_after_spyce") == 0
          and goals.get("startup_haptics") == 2, goals)

    patcher = load_patcher()
    image_entries: dict[str, dict[str, bytes]] = {}
    kernels: dict[str, str] = {}
    for name in ("boot.img", "recovery.img"):
        entries, parts, *_ = patcher.ramdisk(new[name])
        image_entries[name] = {entry["name"]: entry["data"] for entry in entries}
        kernels[name] = digest(parts["kernel"])
    base_boot_entries, base_boot_parts, *_ = patcher.ramdisk(old["boot.img"])
    _, base_recovery_parts, *_ = patcher.ramdisk(old["recovery.img"])
    base_scripts = {entry["name"]: entry["data"] for entry in base_boot_entries}
    route = image_entries["boot.img"]["sbin/y2v36route.sh"]
    guard = image_entries["boot.img"]["sbin/y2v40routeguard.sh"]
    check("boot_recovery_scripts_and_kernels",
          route == image_entries["recovery.img"]["sbin/y2v36route.sh"]
          and guard == image_entries["recovery.img"]["sbin/y2v40routeguard.sh"]
          and kernels["boot.img"] == digest(base_boot_parts["kernel"])
          and kernels["recovery.img"] == digest(base_recovery_parts["kernel"]),
          kernels)
    check("embedded_v4_scripts_exact",
          route == ROUTE_SOURCE.read_bytes() and guard == GUARD_SOURCE.read_bytes(),
          {"route": digest(route), "guard": digest(guard)})
    check("accepted_usb_and_earlydiag_exact",
          all(image_entries["boot.img"][name] == base_scripts[name]
              for name in ("sbin/y2v39usbguard.sh", "sbin/y2v54earlydiag.sh")),
          "P12 USB and early diagnostics retained")

    route_text = route.decode("ascii")
    check("kitkat_supported_retry_cadence",
          '"$TOOLBOX" sleep 1' in route_text
          and '"$TOOLBOX" usleep' not in route_text
          and "dumpsys package" not in route_text,
          {"sleep": route_text.count('"$TOOLBOX" sleep 1'),
           "usleep_commands": route_text.count('"$TOOLBOX" usleep'),
           "package_dumps": route_text.count("dumpsys package")})
    direct_tokens = (
        'am start -W -n "$ROUTER_HOME"', "Status: ok",
        "Activity: org.rockbox/.Y2FirmwareHomeActivity",
        'setprop "$DISPATCH_PROPERTY" "$BOOT_ID"',
        "pre_dispatch_rockbox_policy=begin",
        "pre_dispatch_rockbox_policy=settled",
        "post_dispatch_stock_policy=begin",
    )
    dispatch_index = route_text.index('am start -W -n "$ROUTER_HOME"')
    acknowledged_index = route_text.index(
        'setprop "$DISPATCH_PROPERTY" "$BOOT_ID"')
    rockbox_enables = (
        'pm enable "$ROCKBOX_ROUTE"',
        'pm enable "$ROCKBOX_STORAGE"',
        'pm enable "$ROCKBOX_MEDIA"',
    )
    check("prelaunch_package_settle_and_acknowledged_dispatch",
          all(token in route_text for token in direct_tokens)
          and all(route_text.count(token) == 1
                  and route_text.index(token) < dispatch_index
                  for token in rockbox_enables)
          and dispatch_index < acknowledged_index
          and not any(token in route_text[acknowledged_index:]
                      for token in rockbox_enables)
          and acknowledged_index
              < route_text.index("post_dispatch_stock_policy=begin")
          and ".y2-p14-v4-ready" not in route_text,
          {**{token: token in route_text for token in direct_tokens},
           "rockbox_enables_before_dispatch":
               all(route_text.index(token) < dispatch_index
                   for token in rockbox_enables),
           "rockbox_enables_after_ack":
               [token for token in rockbox_enables
                if token in route_text[acknowledged_index:]]})

    guard_text = guard.decode("ascii")
    check("bounded_single_provider_poll",
          'TITLE_URI="content://org.rockbox.y2.bootroutes/title_ready"'
              in guard_text
          and 'kill -0 "$QUERY_PID"' in guard_text
          and 'kill "$QUERY_PID"' in guard_text
          and guard_text.count("$CONTENT\" query") == 1
          and '"$TOOLBOX" usleep' not in guard_text,
          {"content_queries": guard_text.count("$CONTENT\" query"),
           "unsupported_usleep": '"$TOOLBOX" usleep' in guard_text})
    handoff_tokens = (
        "title_ready=1", "root_ready=1", "rockbox-complete-final-title",
        "rockbox-root-ready-fail-open",
        "rockbox-foreground-transport-fail-open",
        'setprop "$TITLE_PROPERTY" 1',
    )
    check("late_title_and_functional_fail_open",
          all(token in guard_text for token in handoff_tokens)
          and "presentation-timeout" not in guard_text,
          {token: token in guard_text for token in handoff_tokens})
    check("stock_release_precedes_isolation",
          guard_text.index('setprop "$TITLE_PROPERTY" 1')
              < guard_text.index('pm disable "$ROCKBOX_ROUTE_RECEIVER"')
          and 'echo 65 > /sys/class/timed_output/vibrator/enable' in guard_text,
          "visible Stock release and haptic precede noncritical isolation")
    with tempfile.TemporaryDirectory(prefix="y2-p14-v4-shell-") as name:
        results = {}
        for filename, payload in (("route.sh", route), ("guard.sh", guard)):
            path = Path(name) / filename
            path.write_bytes(payload)
            results[filename] = subprocess.run(
                ["sh", "-n", str(path)], capture_output=True).returncode
    check("shell_scripts_parse", all(code == 0 for code in results.values()), results)

    source_root = ROOT / "11_rockbox_android/rockbox-y1"
    main_source = (source_root / "apps/main.c").read_text()
    service = (source_root / "android/src/org/rockbox/RockboxService.java").read_text()
    provider = (source_root / "android/src/org/rockbox/Y2BootRouteProvider.java").read_text()
    shield = (source_root / "android/src/org/rockbox/Y2RouteShieldService.java").read_text()
    final_start = main_source.index("global_status.last_volume_change = 0;")
    final_end = main_source.index("root_menu();", final_start)
    final_block = main_source[final_start:final_end]
    logo_start = main_source.index("int show_logo_boot( void )\n{")
    logo_end = main_source.index("#ifdef HAVE_DIRCACHE", logo_start)
    logo_block = main_source[logo_start:logo_end]
    check("final_pre_root_title_order",
          final_block.index("show_logo_boot();")
              < final_block.index("android_rockbox_title_ready();")
              < final_block.index("sleep(2 * HZ + HZ / 4);")
          and "android_rockbox_title_ready" not in logo_block,
          "all init -> final title draw -> publish -> dwell -> root menu")
    check("one_shot_root_haptic",
          "private static boolean bootRootHapticPublished;" in service
          and "if (!bootRootHapticPublished)" in service
          and service.count("vibrator.vibrate(45L)") == 1
          and "oneShotHapticEmitted" in service,
          "root readiness remains repeatable; physical haptic emits once")
    check("title_query_includes_root_fallback",
          "PROTOCOL_VERSION, BOOT_ID, ROUTE, TITLE_READY, ROOT_READY" in provider
          and "boolean titleReady" in provider
          and "boolean rootReady" in provider,
          "one Binder query reports final title or already-drawn root")
    check("animation_loader_matches_archive",
          "private static final int BOOT_FRAME_COUNT = 39;" in shield,
          "Java continuation loader expects the packaged 39-frame cycle")

    simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs_tool = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-p14-v4-system-") as name:
        temp = Path(name)
        old_sparse, new_sparse = temp / "p12.img", temp / "p14-v4.img"
        old_raw, new_raw = temp / "p12.raw", temp / "p14-v4.raw"
        old_sparse.write_bytes(old["system.img"])
        new_sparse.write_bytes(new["system.img"])
        subprocess.run([simg2img, str(old_sparse), str(old_raw)], check=True)
        subprocess.run([simg2img, str(new_sparse), str(new_raw)], check=True)

        def dump(raw: Path, target: str, filename: str) -> Path:
            output = temp / filename
            debugfs(debugfs_tool, raw, f"dump {target} {output.name}", temp)
            return output

        new_apk = dump(new_raw, "/app/Rockbox.apk", "new.apk")
        old_anim = dump(old_raw, "/media/bootanimation.zip", "old-anim.zip")
        new_anim = dump(new_raw, "/media/bootanimation.zip", "new-anim.zip")
        old_bin = dump(old_raw, "/bin/bootanimation", "old-bootanimation")
        new_bin = dump(new_raw, "/bin/bootanimation", "new-bootanimation")
        old_monitor = dump(old_raw, "/bin/y2_volume_hold", "old-monitor")
        new_monitor = dump(new_raw, "/bin/y2_volume_hold", "new-monitor")
        system_native = dump(new_raw, "/lib/librockbox.so", "system-native.so")
        with zipfile.ZipFile(APK) as apk_zip:
            dex = apk_zip.read("classes.dex")
            apk_native = apk_zip.read("lib/armeabi/librockbox.so")
            resources = apk_zip.read("lib/armeabi/libmisc.so")
        check("system_embeds_exact_apk_native_and_monitor",
              new_apk.read_bytes() == APK.read_bytes()
              and system_native.read_bytes() == apk_native
              and new_monitor.read_bytes() == MONITOR.read_bytes()
              and old_monitor.read_bytes() == new_monitor.read_bytes()
              and resources == FULL.read_bytes(),
              {"apk": file_digest(new_apk), "native": file_digest(system_native),
               "monitor": file_digest(new_monitor)})
        compiled_tokens = (
            b"beta2-p14-boot-presentation-v4", b"title_ready",
            b"root_ready", b"oneShotHapticEmitted",
            b"SleepVolumeLongPress:explicit raw-hold dispatch",
        )
        check("compiled_v4_and_p12_features",
              all(token in dex for token in compiled_tokens),
              {token.decode(): dex.count(token) for token in compiled_tokens})
        old_binary, new_binary = old_bin.read_bytes(), new_bin.read_bytes()
        check("bootanimation_property_patch_only",
              len(old_binary) == len(new_binary)
              and old_binary.count(b"service.bootanim.exit") == 1
              and new_binary.count(b"y2.bootanim.titlegate") == 1
              and sum(a != b for a, b in zip(old_binary, new_binary)) == 21,
              {"old": digest(old_binary), "new": digest(new_binary)})
        with zipfile.ZipFile(io.BytesIO(old_anim.read_bytes())) as old_zip, \
                zipfile.ZipFile(io.BytesIO(new_anim.read_bytes())) as new_zip:
            old_frames = [old_zip.read(member) for member in sorted(old_zip.namelist())
                          if member.startswith("part0/") and not member.endswith("/")]
            new_frames = [new_zip.read(member) for member in sorted(new_zip.namelist())
                          if member.startswith("part0/") and not member.endswith("/")]
            descriptor = new_zip.read("desc.txt")
        check("animation_exact_single_cycle",
              len(old_frames) == 117 and len(new_frames) == 39
              and old_frames[:39] == new_frames
              and old_frames[39:78] == new_frames
              and old_frames[78:] == new_frames
              and descriptor == b"480 360 20\np 0 0 part0\n",
              {"old_frames": len(old_frames), "new_frames": len(new_frames)})
        fsck = subprocess.run([e2fsck, "-fn", str(new_raw)],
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
    passed = sum(item["passed"] for item in checks)
    report = {
        "candidate": "Y2 Beta V2 P14 Boot Presentation V4",
        "package_sha256": file_digest(CANDIDATE),
        "apk_sha256": file_digest(APK),
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "checks": checks,
        "physical_execution_started": False,
        "device_accessed": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "candidate", "package_sha256", "apk_sha256", "passed", "total",
        "all_passed", "physical_execution_started", "device_accessed")}, indent=2))
    if not report["all_passed"]:
        for item in checks:
            if not item["passed"]:
                print(json.dumps(item, indent=2))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
