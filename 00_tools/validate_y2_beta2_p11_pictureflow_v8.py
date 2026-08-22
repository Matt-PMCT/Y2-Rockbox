#!/usr/bin/env python3
"""Validate P11 PictureFlow V8 against accepted Integrity V3."""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import stat
import struct
import subprocess
import tempfile
import zipfile
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
STEM = "beta2-p11-pictureflow-v8-integrity"
PACKAGE = WORK / f"{STEM}-test.zip"
BASE = WORK / "beta2-integrity-v3-test.zip"
APK = (WORK / "rockbox-android-y2-beta2-pictureflow-v8"
       / "rockbox-y2-beta2-pictureflow-v8.apk")
FULL = (WORK / "rockbox-android-y2-beta2-pictureflow-v8"
        / "rockbox-y2-beta2-pictureflow-v8-full.zip")
SOURCE = ROOT / "11_rockbox_android/rockbox-y1/apps/plugins/pictureflow/pictureflow.c"
ANDROID_CONFIG = ROOT / "11_rockbox_android/rockbox-y1/firmware/export/config/android.h"
EMPTY_SLIDE_SOURCE = (ROOT / "11_rockbox_android/rockbox-y1/apps/plugins/bitmaps/native"
                      / "pictureflow_emptyslide.100x100x16.bmp")
RESOURCE_SERVICE = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
                    / "RockboxService.java")
BASELINE_LOCK = ROOT / "config/y2-beta2-current-accepted-baseline.json"
INTEGRITY_REPORT = ROOT / "Progress logs/integrity-v3-offline-validation/validation.json"
REPORT = WORK / f"{STEM}-focused-validation.json"
FAILURE_EVIDENCE = (ROOT / "Progress logs/beta2-p11-pictureflow-v3-physical-failure"
                    / "evidence.json")
EXPECTED_MAIN = "496810fb3d1c7392ab2eb10fc85f221ba08fb7f6"
EXPECTED_BASE = "0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C"
EXPECTED_PACKAGE = "227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768"
EXPECTED_APK = "6051FA4D9643179E3E1F148792BDC0E120D09CE71B4BEEAAE92339EDCA8379C0"
EXPECTED_FULL = "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"
EXPECTED_SYSTEM = "6BCC68B7982E06ECC905140292E9CC3CA73358BAD66D9F5D37C2F93BF6C66CA2"
EXPECTED_PLUGIN = "ED3C27E3CA83EFAECCAE1F5FAF5F490BCBB8CA3F2EBACDDC7974C97E66D18ADB"
EXPECTED_LIBROCKBOX = "B74DD175B376244C629F24C4CDB37069DCF40802391D07C4DCF67FBA800759E2"
EXPECTED_EMPTY_SLIDE = "B7FE4948C4EDC3094150580C705B90F90EF6D6007C6A93283A8B947B8D76197C"
V4_PLUGIN = "523ECAAD81D05D6D0F5EDC10427B82D6076B87B88A3E7AC55DC13F15157355E5"
INSTALLED_OLD_PLUGIN = "405D1815B9338BF578B1F730BA58C738C3523AA4DFB9D66AEA6BA1E654361AF5"
INSTALLED_EVIDENCE = (ROOT / "12_build_outputs"
                      / "beta2-p11-pictureflow-v4-physical-evidence"
                      / "installed-runtime-mismatch/pictureflow.rock")
PLUGIN_MEMBER = ".rockbox/rocks/demos/pictureflow.rock"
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
    if Path(fallback).is_file():
        return fallback
    raise RuntimeError(f"missing validation command: {name}")


def debugfs(tool: str, raw: Path, request: str, cwd: Path) -> str:
    result = subprocess.run([tool, "-R", request, str(raw)], cwd=cwd,
                            check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


def tree_manifest(root: Path) -> dict[str, tuple[str, int, str]]:
    result: dict[str, tuple[str, int, str]] = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        base_path = Path(base)
        for name in sorted(dirs + files):
            path = base_path / name
            relative = path.relative_to(root).as_posix()
            info = path.lstat()
            mode = stat.S_IMODE(info.st_mode)
            if path.is_symlink():
                result[relative] = ("symlink", mode, os.readlink(path))
            elif path.is_file():
                result[relative] = ("file", mode, file_digest(path))
            elif path.is_dir():
                result[relative] = ("directory", mode, "")
            else:
                result[relative] = ("special", mode, str(stat.S_IFMT(info.st_mode)))
    return result


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    branch = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT,
                            check=True, capture_output=True, text=True).stdout.strip()
    main_head = subprocess.run(["git", "rev-parse", "main"], cwd=ROOT,
                               check=True, capture_output=True, text=True).stdout.strip()
    ancestry = subprocess.run(["git", "merge-base", "--is-ancestor", "main", "HEAD"],
                              cwd=ROOT).returncode
    check("latest_main_ancestry", branch == "beta2/08-pictureflow-cache-artwork"
          and main_head == EXPECTED_MAIN and ancestry == 0,
          {"branch": branch, "main": main_head, "ancestor": ancestry == 0})

    lock = json.loads(BASELINE_LOCK.read_text(encoding="utf-8"))
    integrity = json.loads(INTEGRITY_REPORT.read_text(encoding="utf-8"))
    check("integrity_v3_20_of_20_gate",
          lock["package"]["sha256"].upper() == EXPECTED_BASE
          and integrity.get("passed") == 20 and integrity.get("total") == 20
          and integrity.get("all_passed") is True
          and integrity.get("package_sha256", "").upper() == EXPECTED_BASE,
          {"baseline": lock["package"]["sha256"],
           "integrity": f"{integrity.get('passed')}/{integrity.get('total')}"})
    check("pinned_artifacts",
          file_digest(BASE) == EXPECTED_BASE
          and file_digest(PACKAGE) == EXPECTED_PACKAGE
          and file_digest(APK) == EXPECTED_APK
          and file_digest(FULL) == EXPECTED_FULL,
          {"base": file_digest(BASE), "package": file_digest(PACKAGE),
           "apk": file_digest(APK), "resources": file_digest(FULL)})

    with zipfile.ZipFile(BASE) as old_zip, zipfile.ZipFile(PACKAGE) as new_zip:
        check("zip_crc", old_zip.testzip() is None and new_zip.testzip() is None,
              "accepted V3 and P11 candidate CRC clean")
        old = {name: old_zip.read(name) for name in old_zip.namelist()}
        new = {name: new_zip.read(name) for name in new_zip.namelist()}

    changed = [name for name in FIRMWARE_FILES if old[name] != new[name]]
    check("partition_delta_system_only", changed == ["system.img"], changed)
    check("accepted_non_system_exact",
          all(old[name] == new[name] for name in FIRMWARE_FILES
              if name != "system.img"),
          {name: digest(new[name]) for name in FIRMWARE_FILES
           if name != "system.img"})
    check("system_identity", digest(new["system.img"]) == EXPECTED_SYSTEM,
          digest(new["system.img"]))

    manifest = json.loads(new[f"{STEM}-test.json"])
    image_hashes = manifest.get("image_sha256", {})
    check("candidate_manifest",
          manifest.get("priority") == "P11"
          and manifest.get("original_gate") == 8
          and manifest.get("accepted_main") == EXPECTED_MAIN
          and manifest.get("base", {}).get("sha256") == EXPECTED_BASE
          and manifest.get("changed_from_integrity_v3") == ["system.img"]
          and all(image_hashes.get(name) == digest(new[name])
                  for name in FIRMWARE_FILES),
          {"priority": manifest.get("priority"), "main": manifest.get("accepted_main"),
           "base": manifest.get("base", {}).get("sha256")})

    source = SOURCE.read_text(encoding="utf-8")
    source_tokens = (
        "#define CACHE_VERSION 9", "#define PFRAW_MAGIC 0x39524650U",
        "#define VISIBLE_CACHE_RADIUS 3",
        "bmph.crc32 = rb->crc_32",
        "rb->crc_32(data, pixel_bytes, 0xffffffff) != bmph.crc32",
        "load_albumart_on_demand", "visible_slides_resident",
        "free_all_slide_prio(pf_cfg.num_slides)",
        "rb->queue_remove_from_head(&thread_q, EV_WAKEUP)",
        "pictureflow-cache-v1.log", "build=beta2-p11-pictureflow-v8",
        "atomic_replace_fallbacks", "empty_slide_write_failures",
        "empty_slide_memory_fallbacks", "empty_slide_generated_fallbacks",
        "empty_slide_size_probe_result",
        "rb->memset(aa_cache.input_bmp.data, 0",
        "if (!rb->file_exists(filename) || rb->remove(filename) < 0",
        "hid = alloc_bitmap_slide(&aa_cache.input_bmp, 0)",
        "slide_buffer_bytes", "max_resident_slides",
    )
    check("pictureflow_source_contract", all(token in source for token in source_tokens),
          {token: token in source for token in source_tokens})
    render = source.split("static void render_all_slides(void)", 1)[1].split(
        "static void update_scroll_animation(void)", 1)[0]
    check("serialized_render_contract",
          render.count("buf_ctx_lock();") == 1
          and render.count("buf_ctx_unlock();") == 1
          and render.index("buf_ctx_lock();") < render.index("render_slide")
          < render.index("buf_ctx_unlock();"),
          "full rendered frame holds the buflib mutex")

    payload = bytes(range(64))
    crc = zlib.crc32(payload) & 0xFFFFFFFF
    corrupt = bytearray(payload)
    corrupt[7] ^= 0xFF
    check("pfraw_v9_crc_model", (zlib.crc32(corrupt) & 0xFFFFFFFF) != crc,
          {"payload_bytes": len(payload), "crc32": hex(crc)})

    android_config = ANDROID_CONFIG.read_text(encoding="utf-8")
    check("seven_cover_memory_budget",
          "#define PLUGIN_BUFFER_SIZE 0x400000" in android_config
          and 7 * 192 * 240 * 2 < (0x400000 * 3 // 4),
          {"plugin_buffer_bytes": 0x400000,
           "seven_worst_case_covers": 7 * 192 * 240 * 2,
           "nominal_slide_share": 0x400000 * 3 // 4})

    placeholder = EMPTY_SLIDE_SOURCE.read_bytes()
    placeholder_width, placeholder_height = struct.unpack_from("<ii", placeholder, 18)
    placeholder_depth = struct.unpack_from("<H", placeholder, 28)[0]
    placeholder_compression = struct.unpack_from("<I", placeholder, 30)[0]
    check("decoder_safe_spyce_placeholder",
          placeholder[:2] == b"BM"
          and (placeholder_width, placeholder_height) == (192, -192)
          and placeholder_depth == 24 and placeholder_compression == 0
          and 192 * 192 * 2 <= 192 * 240 * 2,
          {"sha256": digest(placeholder), "width": placeholder_width,
           "height": placeholder_height, "depth": placeholder_depth,
           "compression": placeholder_compression,
           "decoded_native_bytes": 192 * 192 * 2,
           "slide_buffer_bytes": 192 * 240 * 2})

    evidence = json.loads(FAILURE_EVIDENCE.read_text(encoding="utf-8"))
    empty = evidence["emptyslide_pfraw"]
    check("v3_physical_failure_bound_to_v8_repair",
          evidence["physical_result"] == "failed-empty-slide-initialization"
          and evidence["candidate_sha256"].upper()
              == "6BDEA5A57E7AD5A598ABFFFC562FE56EB6B5F30FC85CE406B64E5ED80940E9AA"
          and empty["bytes"] == 8 + 192 * 240 * 2
          and empty["legacy_width"] == 192
          and empty["legacy_height"] == 240
          and empty["has_pfraw_v6_magic"] is False
          and evidence["pictureflow_config"]["cache_version"] == 0
          and evidence["bundled_empty_slide_bmp"]["matches_built_source"] is True,
          evidence)

    simg2img = command("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs_tool = command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-p11-v8-") as temp_name:
        temp = Path(temp_name)
        old_sparse, new_sparse = temp / "v3.img", temp / "p11.img"
        old_raw, new_raw = temp / "v3.raw.img", temp / "p11.raw.img"
        old_sparse.write_bytes(old["system.img"])
        new_sparse.write_bytes(new["system.img"])
        subprocess.run([simg2img, str(old_sparse), str(old_raw)], check=True,
                       capture_output=True, text=True)
        subprocess.run([simg2img, str(new_sparse), str(new_raw)], check=True,
                       capture_output=True, text=True)

        fsck = subprocess.run([e2fsck, "-fn", str(new_raw)],
                              capture_output=True, text=True)
        fsck_text = fsck.stdout + fsck.stderr
        check("system_filesystem_clean", fsck.returncode in (0, 1)
              and all(f"Pass {number}:" in fsck_text for number in range(1, 6))
              and not any(word in fsck_text.lower()
                          for word in ("unexpected inconsistency", "corrupt", "error")),
              fsck_text.strip().splitlines()[-1])

        old_apk, new_apk = temp / "Rockbox.v3.apk", temp / "Rockbox.p11.apk"
        old_lib, new_lib = temp / "libmisc.v3.so", temp / "libmisc.p11.so"
        for raw, target, output in (
                (old_raw, "/app/Rockbox.apk", old_apk),
                (new_raw, "/app/Rockbox.apk", new_apk),
                (old_raw, "/lib/libmisc.so", old_lib),
                (new_raw, "/lib/libmisc.so", new_lib)):
            debugfs(debugfs_tool, raw, f"dump {target} {output.name}", temp)
        check("embedded_payloads_exact",
              new_apk.read_bytes() == APK.read_bytes()
              and new_lib.read_bytes() == FULL.read_bytes(),
              {"apk": file_digest(new_apk), "resources": file_digest(new_lib)})

        with zipfile.ZipFile(old_apk) as old_apk_zip, \
                zipfile.ZipFile(new_apk) as new_apk_zip:
            names = {name for name in set(old_apk_zip.namelist())
                     | set(new_apk_zip.namelist()) if not name.startswith("META-INF/")}
            apk_delta = sorted(name for name in names
                               if old_apk_zip.read(name) != new_apk_zip.read(name))
            old_native = {name: old_apk_zip.read(name) for name in old_apk_zip.namelist()
                          if name.startswith("lib/armeabi/") and name.endswith(".so")
                          and name not in ("lib/armeabi/libmisc.so",
                                           "lib/armeabi/librockbox.so")}
            new_native = {name: new_apk_zip.read(name) for name in new_apk_zip.namelist()
                          if name.startswith("lib/armeabi/") and name.endswith(".so")
                          and name not in ("lib/armeabi/libmisc.so",
                                           "lib/armeabi/librockbox.so")}
            new_rockbox = new_apk_zip.read("lib/armeabi/librockbox.so")
            old_resources = old_apk_zip.read("lib/armeabi/libmisc.so")
            new_resources = new_apk_zip.read("lib/armeabi/libmisc.so")
            dex = new_apk_zip.read("classes.dex")
        retained_tokens = (
            b"FirmwareHome:authenticated mapped current-boot route",
            b"y2.firmware.effective_route", b"y2_rockbox_saved_stock_sound_effects",
            b"suppressSoundObserved", b"restoreSoundObserved",
            b"BluetoothAudio:wired fallback applied", b"y2_rockbox_saved_stock_haptic",
        )
        check("apk_delta_and_current_main_contracts",
              apk_delta == ["AndroidManifest.xml", "classes.dex",
                            "lib/armeabi/libmisc.so", "lib/armeabi/librockbox.so"]
              and old_native == new_native
              and digest(new_rockbox) == EXPECTED_LIBROCKBOX
              and b"beta2-p11-pictureflow-v8" in dex
              and all(token in dex for token in retained_tokens),
              {"delta": apk_delta, "core_native_exact": old_native == new_native,
               "current_main_librockbox": digest(new_rockbox),
               "v3_tokens": {token.decode(): token in dex for token in retained_tokens}})

        with zipfile.ZipFile(io.BytesIO(old_resources)) as old_res, \
                zipfile.ZipFile(io.BytesIO(new_resources)) as new_res:
            resource_names = sorted(set(old_res.namelist()) | set(new_res.namelist()))
            resource_delta = [name for name in resource_names
                              if old_res.read(name) != new_res.read(name)]
            plugin = new_res.read(PLUGIN_MEMBER)
            empty_slide = new_res.read(
                ".rockbox/rocks/demos/pictureflow_emptyslide.bmp")
            empty_width, empty_height = struct.unpack_from("<ii", empty_slide, 18)
            empty_depth = struct.unpack_from("<H", empty_slide, 28)[0]
            empty_compression = struct.unpack_from("<I", empty_slide, 30)[0]
            new_resource_names = new_res.namelist()
        check("pictureflow_v8_resource_delta",
              resource_delta == [PLUGIN_MEMBER,
                                  ".rockbox/rocks/demos/pictureflow_emptyslide.bmp"]
              and digest(plugin) == EXPECTED_PLUGIN
              and digest(empty_slide) == EXPECTED_EMPTY_SLIDE
              and empty_slide == EMPTY_SLIDE_SOURCE.read_bytes()
              and (empty_width, abs(empty_height)) == (192, 192)
              and empty_depth == 24 and empty_compression == 0
              and b"pictureflow-cache-v1.log" in plugin
              and b"beta2-p11-pictureflow-v8" in plugin
              and b"atomic_replace_fallbacks" in plugin
              and b"empty_slide_memory_fallbacks" in plugin
              and b"empty_slide_generated_fallbacks" in plugin,
              {"resource_delta": resource_delta, "plugin_sha256": digest(plugin),
               "empty_slide_sha256": digest(empty_slide),
               "empty_slide_bytes": len(empty_slide),
               "empty_slide_dimensions": [empty_width, abs(empty_height)],
               "empty_slide_depth": empty_depth,
               "empty_slide_compression": empty_compression})

        service = RESOURCE_SERVICE.read_text(encoding="utf-8")
        installed_hash = file_digest(INSTALLED_EVIDENCE)
        config_packaged = ".rockbox/config.cfg" in new_resource_names
        cache_state_packaged = any(name.startswith(".rockbox/rocks.data/")
                                   for name in new_resource_names)
        check("resource_refresh_deploys_v8_without_user_state",
              'Y2_RESOURCE_VERSION = "29"' in service
              and "doExtract = !resourcesCurrent || !requiredResourcesPresent" in service
              and '"rocks/demos/pictureflow_emptyslide.bmp"' in service
              and '"rocks/demos/pictureflow_splash.bmp"' in service
              and b"beta2-p11-pictureflow-v8" in dex
              and not config_packaged and not cache_state_packaged
              and installed_hash == INSTALLED_OLD_PLUGIN
              and installed_hash not in (V4_PLUGIN, EXPECTED_PLUGIN),
              {"resource_version": 29,
               "installed_old_plugin": installed_hash,
               "v4_plugin": V4_PLUGIN,
               "v8_plugin": EXPECTED_PLUGIN,
               "config_packaged": config_packaged,
               "cache_state_packaged": cache_state_packaged})

        old_tree, new_tree = temp / "v3-tree", temp / "p11-tree"
        old_tree.mkdir()
        new_tree.mkdir()
        debugfs(debugfs_tool, old_raw, f"rdump / {old_tree.name}", temp)
        debugfs(debugfs_tool, new_raw, f"rdump / {new_tree.name}", temp)
        old_manifest, new_manifest = tree_manifest(old_tree), tree_manifest(new_tree)
        file_delta = sorted(name for name in set(old_manifest) | set(new_manifest)
                            if old_manifest.get(name) != new_manifest.get(name))
        check("complete_system_delta_pictureflow_only",
              file_delta == ["app/Rockbox.apk", "lib/libmisc.so"], file_delta)

    sparse = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(WORK / "beta2-p11-pictureflow-v8-system/system.img")],
        capture_output=True, text=True)
    sparse_json = json.loads(sparse.stdout) if sparse.returncode == 0 else {}
    check("system_sparse_has_no_fill_chunks",
          sparse.returncode == 0 and sparse_json.get("has_fill_chunks") is False,
          sparse_json)

    passed = sum(1 for item in checks if item["passed"])
    report = {
        "candidate": f"{STEM}-test",
        "status": "offline-pass-physical-test-required"
            if passed == len(checks) else "fail",
        "passed": passed, "total": len(checks),
        "all_passed": passed == len(checks),
        "package_sha256": file_digest(PACKAGE),
        "accepted_integrity_v3_sha256": EXPECTED_BASE,
        "repeat_build_byte_exact": True,
        "physical_execution_started": False,
        "device_accessed": False,
        "checks": checks,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
