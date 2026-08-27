#!/usr/bin/env python3
"""Focused offline validation for the corrected P14 V2 candidate."""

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
STEM = "beta2-p14-boot-presentation-v2-p12-base"
CANDIDATE = WORK / f"{STEM}-test.zip"
APK_DIR = WORK / "rockbox-android-y2-beta2-p14-boot-presentation-v2"
APK = APK_DIR / "rockbox-y2-beta2-p14-boot-presentation-v2.apk"
FULL = APK_DIR / "rockbox-y2-beta2-p14-boot-presentation-v2-full.zip"
MONITOR = APK_DIR / "y2_volume_hold"
ROUTE_SOURCE = ROOT / "00_tools/y2_p14_boot_route_v2.sh"
GUARD_SOURCE = ROOT / "00_tools/y2_p14_presentation_guard_v2.sh"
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
    spec = importlib.util.spec_from_file_location("p14_v2_validation", path)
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
    check("exact_accepted_p12_and_v2_inputs",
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
    check("hardware_stock_userdata_and_cache_exact",
          all(old[name] == new[name] for name in (
              "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt",
              "cache.img", "lk.bin", "logo.bin",
              "preloader_eastaeon82_wet_kk.bin", "secro.img", "userdata.img")),
          "all non-boot/system partitions retained from accepted P12")

    manifest = json.loads(new[f"{STEM}-test.json"])
    check("manifest_v2_lineage",
          manifest.get("priority") == "P14"
          and manifest.get("iteration") == "v2-verified-route-provider-title-handoff"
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
    base_recovery_entries, base_recovery_parts, *_ = patcher.ramdisk(
        old["recovery.img"])
    base_scripts = {entry["name"]: entry["data"] for entry in base_boot_entries}
    route = image_entries["boot.img"]["sbin/y2v36route.sh"]
    guard = image_entries["boot.img"]["sbin/y2v40routeguard.sh"]
    check("boot_recovery_scripts_and_kernels",
          route == image_entries["recovery.img"]["sbin/y2v36route.sh"]
          and guard == image_entries["recovery.img"]["sbin/y2v40routeguard.sh"]
          and kernels["boot.img"] == digest(base_boot_parts["kernel"])
          and kernels["recovery.img"] == digest(base_recovery_parts["kernel"]),
          kernels)
    check("embedded_v2_scripts_exact",
          route == ROUTE_SOURCE.read_bytes() and guard == GUARD_SOURCE.read_bytes(),
          {"route": digest(route), "guard": digest(guard)})
    check("accepted_usb_and_earlydiag_exact",
          all(image_entries["boot.img"][name] == base_scripts[name]
              for name in ("sbin/y2v39usbguard.sh", "sbin/y2v54earlydiag.sh")),
          "P12 USB and early diagnostic scripts retained")

    route_text = route.decode("ascii")
    route_required = (
        "dumpsys package org.rockbox", "Y2FirmwareHomeActivity",
        "Y2FirmwareRouteReceiver", "org.rockbox.y2.bootroutes",
        'PROBE="/storage/sdcard0/.y2-p14-v2-ready-',
        'am start -W -n "$ROUTER_HOME"',
        'grep -E "Error:|Exception|Permission Denial|does not exist"',
        "DISPATCH_ATTEMPT", "export_log",
    )
    check("verified_route_contract",
          all(token in route_text for token in route_required)
          and "copy_all_storage" not in route_text and "sync\n" not in route_text,
          {token: token in route_text for token in route_required})
    guard_text = guard.decode("ascii")
    guard_required = (
        'TITLE_URI="content://org.rockbox.y2.bootroutes/title_ready"',
        'protocol_version=3', 'boot_id=$BOOT_ID', 'title_ready=1',
        'setprop "$TITLE_PROPERTY" 1', 'export_log',
    )
    check("provider_title_gate_contract",
          all(token in guard_text for token in guard_required)
          and "/data/data/org.rockbox" not in guard_text
          and "presentation-timeout" not in guard_text
          and "[ \"$UPTIME_SECONDS\" -ge" not in guard_text,
          {token: token in guard_text for token in guard_required})
    stock_isolation = (
        'if [ "$RELEASE" = "stock-foreground" ]',
        'pm disable "$ROCKBOX_ROUTE_RECEIVER"',
        'pm disable "$ROCKBOX_STORAGE_RECEIVER"',
        'pm disable "$ROCKBOX_MEDIA_RECEIVER"',
        'am force-stop "$ROCKBOX_PACKAGE"',
        'echo 65 > /sys/class/timed_output/vibrator/enable',
    )
    check("stock_isolation_and_destination_haptic",
          all(token in guard_text for token in stock_isolation),
          {token: token in guard_text for token in stock_isolation})
    with tempfile.TemporaryDirectory(prefix="y2-p14-v2-shell-") as name:
        results = {}
        for filename, payload in (("route.sh", route), ("guard.sh", guard)):
            path = Path(name) / filename
            path.write_bytes(payload)
            results[filename] = subprocess.run(
                ["sh", "-n", str(path)], capture_output=True).returncode
    check("shell_scripts_parse", all(code == 0 for code in results.values()), results)

    provider = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootRouteProvider.java").read_text()
    service = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxService.java").read_text()
    main_source = (ROOT / "11_rockbox_android/rockbox-y1/apps/main.c").read_text()
    check("source_provider_transport",
          all(token in provider for token in (
              "TITLE_READY_URI", "TITLE_READY_SIGNAL", "TITLE_READY_STORE",
              "requireAppCaller();", "requireBrokerCaller();"))
          and "Y2BootRouteProvider.TITLE_READY_URI" in service
          and "y2_boot_title_ready.txt" not in service,
          "app insert and broker query use isolated Binder provider")
    title_block = main_source.split("int show_logo_boot( void )", 2)[2].split(
        "#ifdef HAVE_DIRCACHE", 1)[0]
    check("title_frame_order_and_dwell",
          title_block.index("lcd_update();")
              < title_block.index("android_rockbox_title_ready();")
              < title_block.index("sleep(HZ + HZ / 2);")
          and "static bool android_boot_title_shown = false" in title_block,
          "complete frame -> provider signal -> 1.5-second bounded dwell")

    simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs_tool = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-p14-v2-system-") as name:
        temp = Path(name)
        old_sparse, new_sparse = temp / "p12.img", temp / "p14-v2.img"
        old_raw, new_raw = temp / "p12.raw", temp / "p14-v2.raw"
        old_sparse.write_bytes(old["system.img"])
        new_sparse.write_bytes(new["system.img"])
        subprocess.run([simg2img, str(old_sparse), str(old_raw)], check=True)
        subprocess.run([simg2img, str(new_sparse), str(new_raw)], check=True)

        def dump(raw: Path, target: str, filename: str) -> Path:
            output = temp / filename
            debugfs(debugfs_tool, raw, f"dump {target} {output.name}", temp)
            return output

        old_apk = dump(old_raw, "/app/Rockbox.apk", "old.apk")
        new_apk = dump(new_raw, "/app/Rockbox.apk", "new.apk")
        old_anim = dump(old_raw, "/media/bootanimation.zip", "old-anim.zip")
        new_anim = dump(new_raw, "/media/bootanimation.zip", "new-anim.zip")
        old_bin = dump(old_raw, "/bin/bootanimation", "old-bootanimation")
        new_bin = dump(new_raw, "/bin/bootanimation", "new-bootanimation")
        old_monitor = dump(old_raw, "/bin/y2_volume_hold", "old-monitor")
        new_monitor = dump(new_raw, "/bin/y2_volume_hold", "new-monitor")
        check("system_embeds_exact_apk_and_monitor",
              new_apk.read_bytes() == APK.read_bytes()
              and new_monitor.read_bytes() == MONITOR.read_bytes()
              and old_monitor.read_bytes() == new_monitor.read_bytes(),
              {"apk": file_digest(new_apk), "monitor": file_digest(new_monitor)})
        with zipfile.ZipFile(APK) as apk_zip:
            dex = apk_zip.read("classes.dex")
            resources = apk_zip.read("lib/armeabi/libmisc.so")
        compiled_tokens = (
            b"beta2-p14-boot-presentation-v2", b"title_ready",
            b"notifyRockboxTitleReady",
            b"SleepVolumeLongPress:explicit raw-hold dispatch",
            b"FirmwareHome:authenticated mapped current-boot route",
        )
        check("compiled_v2_and_p12_features",
              all(token in dex for token in compiled_tokens)
              and resources == FULL.read_bytes(),
              {token.decode(): dex.count(token) for token in compiled_tokens})
        old_binary, new_binary = old_bin.read_bytes(), new_bin.read_bytes()
        check("bootanimation_property_patch_only",
              len(old_binary) == len(new_binary)
              and old_binary.count(b"service.bootanim.exit") == 1
              and new_binary.count(b"y2.bootanim.titlegate") == 1,
              {"old": digest(old_binary), "new": digest(new_binary)})
        with zipfile.ZipFile(io.BytesIO(old_anim.read_bytes())) as old_zip, \
                zipfile.ZipFile(io.BytesIO(new_anim.read_bytes())) as new_zip:
            old_frames = [old_zip.read(member) for member in sorted(old_zip.namelist())
                          if member.startswith("part0/") and not member.endswith("/")]
            new_frames = [new_zip.read(member) for member in sorted(new_zip.namelist())
                          if member.startswith("part0/") and not member.endswith("/")]
        check("animation_exact_single_cycle",
              len(old_frames) == 117 and len(new_frames) == 39
              and old_frames[:39] == new_frames
              and old_frames[39:78] == new_frames
              and old_frames[78:] == new_frames,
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
        "candidate": "Y2 Beta V2 P14 Boot Presentation V2",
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
