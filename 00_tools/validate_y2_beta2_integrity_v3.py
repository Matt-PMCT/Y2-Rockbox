#!/usr/bin/env python3
"""Focused offline gate for the light Y2 Integrity V3 candidate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "beta2-07-bluetooth-stock-v8-test.zip"
CANDIDATE = WORK / "beta2-integrity-v3-test.zip"
APK = WORK / "rockbox-android-y2-integrity-v3/rockbox-y2-integrity-v3.apk"
BASE_APK = (WORK / "rockbox-android-y2-beta2-bluetooth-v2"
            / "rockbox-y2-beta2-bluetooth-v2.apk")
FULL = WORK / "rockbox-android-y2-integrity-v3/rockbox-y2-integrity-v3-full.zip"
BASE_FULL = (WORK / "rockbox-android-y2-beta2-bluetooth-v2"
             / "rockbox-y2-beta2-bluetooth-v2-full.zip")
REPORT = ROOT / "Progress logs/integrity-v3-offline-validation/validation.json"
EXPECTED_BASE = "98c09f61598c1e4d39009d28f0b3cfee7fec80ce6928a4a84af1e59774a9504f"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def command(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    if Path(fallback).is_file():
        return fallback
    raise RuntimeError(f"missing command: {name}")


def load_builder():
    path = ROOT / "00_tools/build_y2_beta2_integrity_v3.py"
    spec = importlib.util.spec_from_file_location("integrity_v3_builder", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    required_files = (BASE, CANDIDATE, APK, BASE_APK, FULL, BASE_FULL)
    check("required_inputs_present", all(path.is_file() for path in required_files),
          [str(path) for path in required_files if not path.is_file()])
    if not all(path.is_file() for path in required_files):
        raise SystemExit(1)
    check("accepted_integrity_v2_base_locked", sha256(BASE) == EXPECTED_BASE,
          sha256(BASE))

    with zipfile.ZipFile(BASE) as old, zipfile.ZipFile(CANDIDATE) as new:
        check("candidate_zip_crc", new.testzip() is None, new.testzip())
        old_firmware = {name: old.read(name) for name in FIRMWARE_FILES}
        new_firmware = {name: new.read(name) for name in FIRMWARE_FILES}
        manifest = json.loads(new.read("beta2-integrity-v3-test.json"))
    changed = [name for name in FIRMWARE_FILES
               if old_firmware[name] != new_firmware[name]]
    check("minimal_partition_delta",
          changed == ["boot.img", "recovery.img", "system.img"], changed)
    unchanged = [name for name in FIRMWARE_FILES
                 if name not in ("boot.img", "recovery.img", "system.img")]
    check("all_other_integrity_v2_partitions_byte_exact",
          all(old_firmware[name] == new_firmware[name] for name in unchanged),
          {name: sha256_bytes(new_firmware[name]) for name in unchanged})
    check("candidate_manifest_matches_payloads_and_scope",
          manifest.get("changed_from_integrity_v2") == changed
          and manifest.get("fastboot_beta_feature") is False
          and all(manifest.get("image_sha256", {}).get(name, "").lower()
                  == sha256_bytes(new_firmware[name]) for name in FIRMWARE_FILES),
          manifest.get("changed_from_integrity_v2"))

    builder = load_builder()
    scripts: dict[str, dict[str, bytes]] = {}
    kernels: dict[str, str] = {}
    for image_name in ("boot.img", "recovery.img"):
        entries, parts, _, _ = builder.PATCHER.ramdisk(new_firmware[image_name])
        scripts[image_name] = {entry["name"]: entry["data"] for entry in entries}
        kernels[image_name] = sha256_bytes(parts["kernel"])
    route = scripts["boot.img"]["sbin/y2v36route.sh"]
    guard = scripts["boot.img"]["sbin/y2v40routeguard.sh"]
    usb_guard = scripts["boot.img"]["sbin/y2v39usbguard.sh"]
    route_text = route.decode("ascii")
    guard_text = guard.decode("ascii")
    check("boot_recovery_scripts_match_and_kernels_retained",
          route == scripts["recovery.img"]["sbin/y2v36route.sh"]
          and guard == scripts["recovery.img"]["sbin/y2v40routeguard.sh"]
          and usb_guard == scripts["recovery.img"]["sbin/y2v39usbguard.sh"]
          and len(set(kernels.values())) == 1,
          kernels)
    check("accepted_usb_guard_byte_exact",
          usb_guard == load_base_script(builder, old_firmware["boot.img"],
                                        "sbin/y2v39usbguard.sh"),
          sha256_bytes(usb_guard))

    route_tokens = (
        'BUILD="y2-beta2-integrity-v3-current-boot-route-proof"',
        '--es boot_id "$BOOT_ID"',
        "dispatch=bootstrap-submitted",
        "success_gate=actual-target-foreground",
        "dispatch=success",
        "target_foreground_validated=yes",
        "event=rockbox-cold-handoff-stock-cleanup-complete",
    )
    check("current_boot_route_and_target_proof_embedded",
          all(token in route_text for token in route_tokens)
          and route_text.index("dispatch=bootstrap-submitted")
          < route_text.index("event=target-first-foreground")
          < route_text.index("dispatch=success")
          < route_text.index("target_foreground_validated=yes"),
          {token: route_text.count(token) for token in route_tokens})
    check("guard_reassert_carries_current_boot_id",
          'BUILD="y2-beta2-integrity-v3-current-boot-route-proof"' in guard_text
          and '--es boot_id "$BOOT_ID"' in guard_text,
          guard_text.count('--es boot_id "$BOOT_ID"'))
    shell_results = {}
    with tempfile.TemporaryDirectory(prefix="y2-integrity-v3-shell-") as temp_name:
        for name, data in (("route.sh", route), ("guard.sh", guard),
                           ("usb.sh", usb_guard)):
            path = Path(temp_name) / name
            path.write_bytes(data)
            parsed = subprocess.run(["sh", "-n", str(path)], text=True,
                                    capture_output=True)
            shell_results[name] = parsed.returncode
    check("embedded_shell_scripts_parse",
          all(value == 0 for value in shell_results.values()), shell_results)

    with zipfile.ZipFile(BASE_APK) as old_apk, zipfile.ZipFile(APK) as new_apk:
        check("integrity_v3_apk_crc", new_apk.testzip() is None,
              new_apk.testzip())
        names = {name for name in set(old_apk.namelist()) | set(new_apk.namelist())
                 if not name.startswith("META-INF/")}
        apk_changed = sorted(name for name in names
                             if old_apk.read(name) != new_apk.read(name))
        dex = new_apk.read("classes.dex")
        old_native = {name: old_apk.read(name) for name in old_apk.namelist()
                      if name.startswith("lib/armeabi/")}
        new_native = {name: new_apk.read(name) for name in new_apk.namelist()
                      if name.startswith("lib/armeabi/")}
    check("apk_delta_java_and_manifest_only",
          apk_changed == ["AndroidManifest.xml", "classes.dex"]
          and old_native == new_native and FULL.read_bytes() == BASE_FULL.read_bytes(),
          apk_changed)
    dex_tokens = (
        b"beta2-integrity-v3",
        b"FirmwareHome:authenticated mapped current-boot route",
        b"y2.firmware.effective_route",
        b"y2_rockbox_saved_stock_sound_effects",
        b"suppressSoundObserved",
        b"restoreSoundObserved",
        b"BluetoothAudio:wired fallback applied",
        b"y2_rockbox_saved_stock_haptic",
    )
    check("route_feedback_bluetooth_wheel_contracts_in_dex",
          all(token in dex for token in dex_tokens),
          {token.decode(): dex.count(token) for token in dex_tokens})

    # Model the authorization contract independently of Android: exact physical
    # routes remain valid, a mapped route requires both current boot ID and the
    # root effective property, and stale/spoofed intents remain rejected.
    def authorized(early: str, physical: str, effective: str,
                   root_effective: str, intent_boot: str,
                   current_boot: str) -> bool:
        valid = effective in ("rockbox", "stock", "settings")
        direct = bool(early) and early == physical and valid
        mapped = (bool(current_boot) and current_boot == intent_boot
                  and valid and effective == root_effective)
        return direct or mapped

    auth_cases = {
        "normal-rockbox": authorized("stock", "stock", "rockbox", "rockbox",
                                     "boot-a", "boot-a"),
        "saved-stock-volume-up-rockbox": authorized(
            "stock", "settings", "rockbox", "rockbox", "boot-a", "boot-a"),
        "stale-boot-rejected": not authorized(
            "stock", "settings", "rockbox", "rockbox", "boot-old", "boot-a"),
        "wrong-effective-rejected": not authorized(
            "stock", "settings", "rockbox", "stock", "boot-a", "boot-a"),
        "empty-home-rejected": not authorized(
            "stock", "", "", "rockbox", "", "boot-a"),
    }
    check("modeled_route_authentication_matrix", all(auth_cases.values()),
          auth_cases)

    with tempfile.TemporaryDirectory(prefix="y2-integrity-v3-system-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(new_firmware["system.img"])
        simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
        debugfs = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
        e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
        subprocess.run([simg2img, str(sparse), str(raw)], check=True,
                       text=True, capture_output=True)

        def dump(target: str, name: str) -> tuple[Path, str, str]:
            output = temp / name
            subprocess.run([debugfs, "-R", f"dump {target} {output}", str(raw)],
                           check=True, text=True, capture_output=True)
            stat = subprocess.run([debugfs, "-R", f"stat {target}", str(raw)],
                                  check=True, text=True, capture_output=True)
            xattr = subprocess.run([debugfs, "-R", f"ea_list {target}", str(raw)],
                                   check=True, text=True, capture_output=True)
            return output, stat.stdout + stat.stderr, xattr.stdout + xattr.stderr

        embedded_apk, apk_stat, _ = dump("/app/Rockbox.apk", "Rockbox.apk")
        clock, clock_stat, clock_xattr = dump("/bin/y2_clock_set", "clock")
        broker, _, _ = dump("/etc/y2_boot_route_broker.sh", "broker")
        lib, _, _ = dump("/lib/librockbox.so", "librockbox.so")
        key_a, _, _ = dump("/usr/keylayout/mtk-tpd.kl", "mtk-tpd.kl")
        key_b, _, _ = dump("/usr/keylayout/mtk-tpd-kpd.kl", "mtk-tpd-kpd.kl")
        check("system_embeds_exact_integrity_v3_apk",
              embedded_apk.read_bytes() == APK.read_bytes()
              and "Mode:  0644" in apk_stat, sha256(embedded_apk))
        check("accepted_time_date_and_native_payloads_retained",
              sha256(clock) == "a5ea6c4c60d701ba357b4dbdb353bff5535bb92bf3a6e4bb856c5525bea36318"
              and "Mode:  0755" in clock_stat and "toolbox_exec:s0" in clock_xattr
              and sha256(broker) == "9068cd5ba653eab6ac7e46bbdeb399abbea457ddb3bd7c59508928096a02ede7"
              and sha256(lib) == "4d1d5dfaf0962cf95f124eed9e53f96ecd551487a31789b0b0d277a52f40d284",
              {"clock": sha256(clock), "broker": sha256(broker),
               "librockbox": sha256(lib)})
        check("centre_wake_keylayouts_retained",
              key_a.read_bytes() == key_b.read_bytes()
              and b"key 28    ENTER             WAKE_DROPPED" in key_a.read_bytes(),
              sha256(key_a))
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                              capture_output=True)
        fsck_text = fsck.stdout + fsck.stderr
        check("system_filesystem_clean",
              fsck.returncode in (0, 1)
              and "Pass 5" in fsck_text
              and all(token not in fsck_text.lower()
                      for token in ("unexpected inconsistency", "corrupt", "error")),
              fsck_text.strip().splitlines()[-1])
    sparse_check = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(WORK / "beta2-integrity-v3-system/system.img")],
        text=True, capture_output=True)
    sparse_json = json.loads(sparse_check.stdout) if sparse_check.returncode == 0 else {}
    check("system_sparse_image_has_no_fill_chunks",
          sparse_check.returncode == 0 and sparse_json.get("has_fill_chunks") is False,
          sparse_json)

    passed = sum(item["passed"] for item in results)
    report = {
        "candidate": "y2-beta2-integrity-baseline-v3",
        "package_sha256": sha256(CANDIDATE),
        "apk_sha256": sha256(APK),
        "passed": passed,
        "total": len(results),
        "all_passed": passed == len(results),
        "checks": results,
        "device_action": "none",
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


def load_base_script(builder, image: bytes, name: str) -> bytes:
    entries, *_ = builder.PATCHER.ramdisk(image)
    return {entry["name"]: entry["data"] for entry in entries}[name]


if __name__ == "__main__":
    main()
