#!/usr/bin/env python3
"""Focused offline validation for the integrated P14 V1 candidate."""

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
INTEGRITY_SHA = "0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C"
STEM = "beta2-p14-boot-presentation-v1-p12-base"
CANDIDATE = WORK / f"{STEM}-test.zip"
APK = (WORK / "rockbox-android-y2-beta2-p14-boot-presentation-v1"
       / "rockbox-y2-beta2-p14-boot-presentation-v1.apk")
FULL = (WORK / "rockbox-android-y2-beta2-p14-boot-presentation-v1"
        / "rockbox-y2-beta2-p14-boot-presentation-v1-full.zip")
MONITOR = (WORK / "rockbox-android-y2-beta2-p14-boot-presentation-v1"
           / "y2_volume_hold")
LOCK = ROOT / "config/y2-beta2-current-accepted-baseline.json"
INTEGRITY_REPORT = ROOT / "Progress logs/integrity-v3-offline-validation/validation.json"
REPORT = WORK / f"{STEM}-focused-validation.json"
ROUTE_SOURCE = ROOT / "00_tools/y2_p14_boot_route_v1.sh"
GUARD_SOURCE = ROOT / "00_tools/y2_p14_presentation_guard_v1.sh"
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
    spec = importlib.util.spec_from_file_location("p14_validation_tools", path)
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
    main_head = subprocess.run(
        ["git", "rev-parse", "main"], cwd=ROOT, check=True,
        text=True, capture_output=True).stdout.strip()
    check("branch_and_latest_main_ancestry",
          branch == "beta2/01-boot-feedback-presentation-final"
          and ancestry == 0,
          {"branch": branch, "main": main_head, "ancestor": ancestry == 0})

    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    integrity = json.loads(INTEGRITY_REPORT.read_text(encoding="utf-8"))
    check("integrity_v3_20_of_20_lock",
          lock["package"]["sha256"].upper() == INTEGRITY_SHA
          and integrity.get("package_sha256", "").upper() == INTEGRITY_SHA
          and integrity.get("passed") == 20 and integrity.get("total") == 20
          and integrity.get("all_passed") is True,
          {"lock": lock["package"]["sha256"],
           "regression": f"{integrity.get('passed')}/{integrity.get('total')}"})
    check("accepted_p12_and_fresh_payloads_present",
          BASE.is_file() and file_digest(BASE) == BASE_SHA
          and all(path.is_file() for path in (CANDIDATE, APK, FULL, MONITOR)),
          {"base": file_digest(BASE), "candidate": file_digest(CANDIDATE),
           "apk": file_digest(APK), "resources": file_digest(FULL),
           "monitor": file_digest(MONITOR)})

    with zipfile.ZipFile(BASE) as old_zip, zipfile.ZipFile(CANDIDATE) as new_zip:
        check("package_crc", old_zip.testzip() is None and new_zip.testzip() is None,
              {"base": old_zip.testzip(), "candidate": new_zip.testzip()})
        old = {name: old_zip.read(name) for name in old_zip.namelist()}
        new = {name: new_zip.read(name) for name in new_zip.namelist()}

    changed = [name for name in FIRMWARE_FILES if old[name] != new[name]]
    check("minimal_partition_delta",
          changed == ["boot.img", "recovery.img", "system.img"], changed)
    unchanged = [name for name in FIRMWARE_FILES if name not in changed]
    check("all_other_p12_partitions_byte_exact",
          all(old[name] == new[name] for name in unchanged),
          {name: digest(new[name]) for name in unchanged})
    check("stock_userdata_cache_and_hardware_exact",
          all(old[name] == new[name] for name in (
              "userdata.img", "cache.img", "lk.bin", "logo.bin",
              "preloader_eastaeon82_wet_kk.bin", "secro.img")),
          "Stock state/UI payloads and early-feedback hardware partitions retained")

    manifest = json.loads(new[f"{STEM}-test.json"])
    check("candidate_manifest_and_hashes",
          manifest.get("priority") == "P14"
          and manifest.get("original_gate") == 1
          and manifest.get("accepted_main") == main_head
          and manifest.get("accepted_integrity_v3_sha256") == INTEGRITY_SHA
          and manifest.get("base", {}).get("sha256") == BASE_SHA
          and manifest.get("changed_from_p12") == changed
          and all(manifest.get("image_sha256", {}).get(name) == digest(new[name])
                  for name in FIRMWARE_FILES),
          {"priority": manifest.get("priority"),
           "base": manifest.get("base", {}).get("sha256"),
           "changed": manifest.get("changed_from_p12")})
    goals = manifest.get("release_goals", {})
    check("release_goal_contract",
          goals.get("responsive_rockbox_root_seconds") == "under 30.000"
          and goals.get("visible_order")
              == "SPYCE animation -> Rockbox title -> Rockbox root"
          and goals.get("rockbox_title_dwell_seconds") == 1
          and goals.get("panel_lit_black_frames_after_spyce") == 0
          and goals.get("startup_haptics") == 2, goals)

    patcher = load_patcher()
    scripts: dict[str, dict[str, bytes]] = {}
    kernels: dict[str, str] = {}
    base_scripts: dict[str, bytes] = {}
    for image_name in ("boot.img", "recovery.img"):
        entries, parts, *_ = patcher.ramdisk(new[image_name])
        scripts[image_name] = {entry["name"]: entry["data"] for entry in entries}
        kernels[image_name] = digest(parts["kernel"])
    base_entries, *_ = patcher.ramdisk(old["boot.img"])
    base_scripts = {entry["name"]: entry["data"] for entry in base_entries}
    route = scripts["boot.img"]["sbin/y2v36route.sh"]
    guard = scripts["boot.img"]["sbin/y2v40routeguard.sh"]
    check("boot_recovery_match_and_kernels_retained",
          route == scripts["recovery.img"]["sbin/y2v36route.sh"]
          and guard == scripts["recovery.img"]["sbin/y2v40routeguard.sh"]
          and kernels["boot.img"] == digest(patcher.ramdisk(old["boot.img"])[1]["kernel"])
          and kernels["recovery.img"]
              == digest(patcher.ramdisk(old["recovery.img"])[1]["kernel"]), kernels)
    check("accepted_usb_and_earlydiag_guards_exact",
          all(scripts["boot.img"][name] == base_scripts[name]
              for name in ("sbin/y2v39usbguard.sh", "sbin/y2v54earlydiag.sh"))
          and scripts["boot.img"]["sbin/y2v39usbguard.sh"]
              == scripts["recovery.img"]["sbin/y2v39usbguard.sh"],
          {name: digest(scripts["boot.img"][name])
           for name in ("sbin/y2v39usbguard.sh", "sbin/y2v54earlydiag.sh")})
    check("embedded_p14_scripts_exact",
          route == ROUTE_SOURCE.read_bytes() and guard == GUARD_SOURCE.read_bytes(),
          {"route": digest(route), "guard": digest(guard)})

    route_text = route.decode("ascii")
    route_required = (
        'BUILD="y2-beta2-p14-boot-presentation-v1-fast-route"',
        'service check package', 'service check activity',
        'am start -n "$ROUTER_HOME"', '--es boot_id "$BOOT_ID"',
        'pm disable "$STOCK_HOME"', 'am force-stop "$STOCK_PACKAGE"',
    )
    route_forbidden = (
        "am start -W", "dumpsys package", "PRIMARY_PROBE",
        "copy_to_storage", "copy_all_storage", "sync\n",
    )
    check("fast_authenticated_route_contract",
          all(token in route_text for token in route_required)
          and all(token not in route_text for token in route_forbidden),
          {"required": {token: token in route_text for token in route_required},
           "forbidden": {token: token in route_text for token in route_forbidden}})

    guard_text = guard.decode("ascii")
    guard_required = (
        'TITLE_PROPERTY="y2.bootanim.titlegate"',
        'TITLE_FILE="/data/data/org.rockbox/files/y2_boot_title_ready.txt"',
        '[ "$FILE_BOOT_ID" = "$BOOT_ID" ]',
        'REASSERTED=1', '[ "$UPTIME_SECONDS" -ge 22 ]',
        '[ "$UPTIME_SECONDS" -ge 35 ]', '"$TOOLBOX" usleep 50000',
        'setprop "$TITLE_PROPERTY" 1',
    )
    check("title_gate_bounded_fail_open_contract",
          all(token in guard_text for token in guard_required)
          and "content query" not in guard_text
          and "y2.bootanim.rootready" not in guard_text,
          {token: token in guard_text for token in guard_required})
    stock_isolation_required = (
        'if [ "$RELEASE" = "stock-foreground" ]',
        'pm disable "$ROCKBOX_ROUTE_RECEIVER"',
        'pm disable "$ROCKBOX_STORAGE_RECEIVER"',
        'pm disable "$ROCKBOX_MEDIA_RECEIVER"',
        'am force-stop "$ROCKBOX_PACKAGE"',
        'event=stock-rockbox-isolation-complete',
    )
    isolation_block = guard_text.split(
        'if [ "$RELEASE" = "stock-foreground" ]', 1)[1].split(
            'setprop "$TITLE_PROPERTY" 1', 1)[0]
    check("accepted_stock_route_isolation_preserved",
          all(token in guard_text for token in stock_isolation_required)
          and isolation_block.index('pm disable "$ROCKBOX_ROUTE_RECEIVER"')
              < isolation_block.index('am force-stop "$ROCKBOX_PACKAGE"'),
          {token: token in guard_text for token in stock_isolation_required})
    with tempfile.TemporaryDirectory(prefix="y2-p14-shell-") as shell_temp:
        shell_results = {}
        for name, data in (("route.sh", route), ("guard.sh", guard)):
            path = Path(shell_temp) / name
            path.write_bytes(data)
            parsed = subprocess.run(["sh", "-n", str(path)], capture_output=True)
            shell_results[name] = parsed.returncode
    check("embedded_shell_scripts_parse",
          all(value == 0 for value in shell_results.values()), shell_results)

    source_main = (ROOT / "11_rockbox_android/rockbox-y1/apps/main.c").read_text()
    title_block = source_main.split("int show_logo_boot( void )", 2)[2].split(
        "#ifdef HAVE_DIRCACHE", 1)[0]
    check("one_shot_one_second_native_title",
          "static bool android_boot_title_shown = false" in title_block
          and "if (android_boot_title_shown)" in title_block
          and title_block.index("lcd_update();")
              < title_block.index("android_rockbox_title_ready();")
              < title_block.index("sleep(HZ);")
          and "return 0;\n#else" not in title_block,
          "lcd_update -> title-ready -> sleep(HZ), guarded once")
    source_service = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxService.java").read_text()
    check("atomic_boot_bound_title_marker",
          all(token in source_service for token in (
              "public synchronized void notifyRockboxTitleReady()",
              'new File(getFilesDir(), "y2_boot_title_ready.txt")',
              '"boot_id=" + bootId', '"route=" + Y2BootState.BOOT_ROCKBOX',
              '"title_ready=1', "output.getFD().sync()", "temporary.renameTo(ready)")),
          "app-private fsync plus rename, current boot ID and Rockbox route")
    shield_source = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2RouteShieldService.java").read_text()
    check("cold_boot_storage_gate_narrow_usb_unchanged",
          "mode == MODE_BOOT && !storageReady(false)" in shield_source
          and "mode == MODE_USB_RETURN || mode == MODE_NATIVE_EXIT" in shield_source
          and "!storageReady(true)" in shield_source,
          "primary-only cold launch; strict secondary/quiet USB recovery")

    simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs_tool = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-p14-system-") as temp_name:
        temp = Path(temp_name)
        old_sparse, new_sparse = temp / "p12.img", temp / "p14.img"
        old_raw, new_raw = temp / "p12.raw.img", temp / "p14.raw.img"
        old_sparse.write_bytes(old["system.img"])
        new_sparse.write_bytes(new["system.img"])
        subprocess.run([simg2img, str(old_sparse), str(old_raw)], check=True,
                       capture_output=True)
        subprocess.run([simg2img, str(new_sparse), str(new_raw)], check=True,
                       capture_output=True)

        def dump(raw: Path, target: str, name: str) -> tuple[Path, str, str]:
            output = temp / name
            debugfs(debugfs_tool, raw, f"dump {target} {output.name}", temp)
            stat_text = debugfs(debugfs_tool, raw, f"stat {target}", temp)
            xattr_text = debugfs(debugfs_tool, raw, f"ea_list {target}", temp)
            return output, stat_text, xattr_text

        old_apk, _, _ = dump(old_raw, "/app/Rockbox.apk", "Rockbox.p12.apk")
        new_apk, apk_stat, apk_xattr = dump(new_raw, "/app/Rockbox.apk", "Rockbox.p14.apk")
        old_native, _, _ = dump(old_raw, "/lib/librockbox.so", "librockbox.p12.so")
        new_native, native_stat, native_xattr = dump(new_raw, "/lib/librockbox.so", "librockbox.p14.so")
        old_anim, _, _ = dump(old_raw, "/media/bootanimation.zip", "bootanimation.p12.zip")
        new_anim, anim_stat, anim_xattr = dump(new_raw, "/media/bootanimation.zip", "bootanimation.p14.zip")
        old_bin, _, _ = dump(old_raw, "/bin/bootanimation", "bootanimation.p12")
        new_bin, bin_stat, bin_xattr = dump(new_raw, "/bin/bootanimation", "bootanimation.p14")
        old_monitor, _, _ = dump(old_raw, "/bin/y2_volume_hold", "monitor.p12")
        new_monitor, monitor_stat, monitor_xattr = dump(new_raw, "/bin/y2_volume_hold", "monitor.p14")
        old_clock, _, _ = dump(old_raw, "/bin/y2_clock_set", "clock.p12")
        new_clock, _, _ = dump(new_raw, "/bin/y2_clock_set", "clock.p14")
        old_broker, _, _ = dump(old_raw, "/etc/y2_boot_route_broker.sh", "broker.p12")
        new_broker, _, _ = dump(new_raw, "/etc/y2_boot_route_broker.sh", "broker.p14")
        old_keys, _, _ = dump(old_raw, "/usr/keylayout/mtk-tpd.kl", "keys.p12")
        new_keys, _, _ = dump(new_raw, "/usr/keylayout/mtk-tpd.kl", "keys.p14")

        check("embedded_apk_and_native_library_exact",
              new_apk.read_bytes() == APK.read_bytes()
              and new_native.read_bytes()
                  == zipfile.ZipFile(APK).read("lib/armeabi/librockbox.so"),
              {"apk": file_digest(new_apk), "native": file_digest(new_native)})
        with zipfile.ZipFile(APK) as apk_zip, zipfile.ZipFile(old_apk) as old_apk_zip:
            dex = apk_zip.read("classes.dex")
            resources = apk_zip.read("lib/armeabi/libmisc.so")
            old_other_native = {name: old_apk_zip.read(name)
                                for name in old_apk_zip.namelist()
                                if name.startswith("lib/armeabi/")
                                and name.endswith(".so")
                                and name not in ("lib/armeabi/librockbox.so",
                                                 "lib/armeabi/libmisc.so")}
            new_other_native = {name: apk_zip.read(name)
                                for name in apk_zip.namelist()
                                if name in old_other_native}
        retained = (
            b"SleepVolumeLongPress:explicit raw-hold dispatch",
            b"FirmwareHome:authenticated mapped current-boot route",
            b"BluetoothAudio:wired fallback applied",
            b"y2_rockbox_saved_stock_haptic",
            b"notifyRockboxTitleReady", b"y2_boot_title_ready.txt",
        )
        check("p12_features_and_p14_title_in_compiled_dex",
              all(token in dex for token in retained),
              {token.decode(): dex.count(token) for token in retained})
        check("resources_codecs_and_monitor_retained",
              resources == FULL.read_bytes()
              and file_digest(FULL)
                  == "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"
              and old_other_native == new_other_native
              and new_monitor.read_bytes() == MONITOR.read_bytes()
              and old_monitor.read_bytes() == new_monitor.read_bytes(),
              {"resources": digest(resources), "monitor": file_digest(new_monitor),
               "other_native_exact": old_other_native == new_other_native})
        check("clock_broker_keylayout_byte_exact",
              old_clock.read_bytes() == new_clock.read_bytes()
              and old_broker.read_bytes() == new_broker.read_bytes()
              and old_keys.read_bytes() == new_keys.read_bytes(),
              {"clock": file_digest(new_clock), "broker": file_digest(new_broker),
               "keylayout": file_digest(new_keys)})

        old_binary = old_bin.read_bytes()
        new_binary = new_bin.read_bytes()
        old_property = b"service.bootanim.exit"
        new_property = b"y2.bootanim.titlegate"
        differing = [index for index, pair in enumerate(zip(old_binary, new_binary))
                     if pair[0] != pair[1]]
        check("bootanimation_binary_exact_property_patch",
              len(old_binary) == len(new_binary)
              and old_binary.count(old_property) == 1
              and new_binary.count(new_property) == 1
              and old_property not in new_binary
              and bool(differing)
              and differing == list(range(differing[0], differing[-1] + 1))
              and len(differing) <= len(old_property),
              {"old": digest(old_binary), "new": digest(new_binary),
               "differing_bytes": len(differing)})
        with zipfile.ZipFile(io.BytesIO(old_anim.read_bytes())) as old_animation, \
                zipfile.ZipFile(io.BytesIO(new_anim.read_bytes())) as new_animation:
            old_frames = [old_animation.read(name)
                          for name in sorted(old_animation.namelist())
                          if name.startswith("part0/") and not name.endswith("/")]
            new_frames = [new_animation.read(name)
                          for name in sorted(new_animation.namelist())
                          if name.startswith("part0/") and not name.endswith("/")]
            new_desc = new_animation.read("desc.txt")
        check("animation_exact_cycle_deduplication",
              len(old_frames) == 117 and len(new_frames) == 39
              and old_frames[:39] == new_frames
              and old_frames[39:78] == new_frames
              and old_frames[78:117] == new_frames
              and new_desc == b"480 360 20\np 0 0 part0\n",
              {"source_frames": len(old_frames), "new_frames": len(new_frames),
               "new_sha256": file_digest(new_anim)})
        mode_contexts = (
            (apk_stat, apk_xattr, "0644", "system_file:s0"),
            (native_stat, native_xattr, "0644", "system_file:s0"),
            (anim_stat, anim_xattr, "0644", "system_file:s0"),
            (bin_stat, bin_xattr, "0755", "system_file:s0"),
            (monitor_stat, monitor_xattr, "0755", "toolbox_exec:s0"),
        )
        check("system_payload_modes_and_selinux_contexts",
              all(f"Mode:  {mode}" in stat and context in xattr
                  for stat, xattr, mode, context in mode_contexts),
              [{"mode": mode, "context": context,
                "passed": f"Mode:  {mode}" in stat and context in xattr}
               for stat, xattr, mode, context in mode_contexts])
        fsck = subprocess.run([e2fsck, "-fn", str(new_raw)],
                              capture_output=True, text=True)
        fsck_text = fsck.stdout + fsck.stderr
        check("system_filesystem_clean",
              fsck.returncode in (0, 1)
              and all(f"Pass {number}:" in fsck_text for number in range(1, 6))
              and not any(token in fsck_text.lower()
                          for token in ("unexpected inconsistency", "corrupt", "error")),
              fsck_text.strip().splitlines()[-1])

    sparse = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(WORK / "beta2-p14-boot-presentation-v1-system/system.img")],
        capture_output=True, text=True)
    sparse_json = json.loads(sparse.stdout) if sparse.returncode == 0 else {}
    check("system_sparse_has_no_fill_chunks",
          sparse.returncode == 0 and sparse_json.get("has_fill_chunks") is False,
          sparse_json)
    check("no_device_action", manifest.get("device_action") == "none",
          {"device_action": manifest.get("device_action"),
           "physical_status": manifest.get("physical_status")})

    passed = sum(item["passed"] for item in checks)
    report = {
        "candidate": "Y2 Beta V2 P14 Boot Presentation V1",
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
