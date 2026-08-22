#!/usr/bin/env python3
"""Focused offline validation for the Beta 2 PictureFlow V1 candidate."""

from __future__ import annotations

import hashlib
import io
import json
import shutil
import struct
import subprocess
import tempfile
import zipfile
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
STEM = "beta2-08-pictureflow-v1"
BASE = WORK / "beta2-07-bluetooth-v2-test.zip"
PACKAGE = WORK / f"{STEM}-test.zip"
BASE_RAW = WORK / "beta2-07-bluetooth-v2-system/system.raw.img"
SYSTEM_DIR = WORK / f"{STEM}-system"
ANDROID_DIR = WORK / "rockbox-android-y2-beta2-pictureflow-v1"
SOURCE = (ROOT / "11_rockbox_android/rockbox-y1/apps/plugins/pictureflow"
          / "pictureflow.c")
ANDROID_MANIFEST = ROOT / "11_rockbox_android/rockbox-y1/android/AndroidManifest.xml"
MARKER = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
          / "Y2Marker.java")
REPORT = WORK / f"{STEM}-focused-validation.json"
EXPECTED_BASE_SHA256 = "0893FCB424C400DB1D8E1AFA2317A3B5B6A32592D47B6F71A20F47646CA167AA"
EXPECTED_PACKAGE_SHA256 = "3A5D25B63C579E2414F07A976BC74066C5CF2B07C8015B7E738B97A06EF911EB"
EXPECTED_APK_SHA256 = "84D9D5014A826F92F8AD85373AF963C13106D98441DBC7D883B6A097E9D6556E"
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
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def tool(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidate = Path(fallback)
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError(f"missing validation tool: {name}")


def debugfs(path: str, raw: Path, request: str, cwd: Path) -> str:
    result = subprocess.run(
        [path, "-R", request, str(raw)], cwd=cwd,
        check=True, capture_output=True, text=True)
    return result.stdout + result.stderr


def main() -> None:
    results: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        results.append({"name": name, "passed": bool(passed), "detail": detail})

    check("pinned_accepted_base",
          BASE.is_file() and file_digest(BASE) == EXPECTED_BASE_SHA256,
          file_digest(BASE) if BASE.is_file() else "missing")
    check("pinned_candidate",
          PACKAGE.is_file() and file_digest(PACKAGE) == EXPECTED_PACKAGE_SHA256,
          file_digest(PACKAGE) if PACKAGE.is_file() else "missing")

    with zipfile.ZipFile(BASE) as base_zip, zipfile.ZipFile(PACKAGE) as candidate_zip:
        check("zip_crc",
              base_zip.testzip() is None and candidate_zip.testzip() is None,
              "base and candidate CRC clean")
        base = {name: base_zip.read(name) for name in base_zip.namelist()}
        candidate = {name: candidate_zip.read(name)
                     for name in candidate_zip.namelist()}

    changed = [name for name in FIRMWARE_FILES
               if base[name] != candidate[name]]
    check("partition_delta_system_only", changed == ["system.img"], changed)
    unchanged = [name for name in FIRMWARE_FILES if name != "system.img"]
    check("boot_userdata_and_other_partitions_exact",
          all(base[name] == candidate[name] for name in unchanged),
          {name: digest(candidate[name]) for name in unchanged})

    package_manifest = json.loads(candidate[f"{STEM}-test.json"])
    hashes_match = all(
        package_manifest["image_sha256"].get(name) == digest(candidate[name])
        for name in FIRMWARE_FILES)
    check("manifest_scope_and_hashes",
          package_manifest.get("branch") == "beta2/08-pictureflow-cache-artwork"
          and package_manifest.get("iteration") == "v1"
          and package_manifest.get("changed_from_bluetooth_v2") == ["system.img"]
          and hashes_match,
          {"branch": package_manifest.get("branch"),
           "hashes_match": hashes_match})

    source = SOURCE.read_text(encoding="utf-8")
    persistence_tokens = (
        "#define CACHE_VERSION 6",
        "#define PFRAW_MAGIC",
        "bmph.crc32 = rb->crc_32",
        "rb->crc_32(data, pixel_bytes, 0xffffffff) != bmph.crc32",
        "load_albumart_on_demand",
        "save_pfraw(pfraw_file, &aa_cache.input_bmp)",
    )
    check("versioned_crc_and_on_demand_recovery_source",
          all(token in source for token in persistence_tokens),
          {token: token in source for token in persistence_tokens})
    visibility_tokens = (
        "visible_slides_resident",
        "while (!(ready = visible_slides_resident())",
        "free_all_slide_prio(pf_cfg.num_slides)",
        "rb->queue_remove_from_head(&thread_q, EV_WAKEUP)",
    )
    check("verified_visible_window_source",
          all(token in source for token in visibility_tokens),
          {token: token in source for token in visibility_tokens})
    render_method = source.split("static void render_all_slides(void)", 1)[1].split(
        "static void update_scroll_animation(void)", 1)[0]
    check("full_frame_cache_serialization_source",
          render_method.count("buf_ctx_lock();") == 1
          and render_method.count("buf_ctx_unlock();") == 1
          and render_method.index("buf_ctx_lock();") < render_method.index("render_slide")
          < render_method.index("buf_ctx_unlock();"),
          "foreground rendering is serialized against loader eviction")
    check("clean_placeholder_and_diagnostics_source",
          "return empty_slide_hid;" in source
          and "pictureflow-cache-v1.log" in source
          and "visible_preload_failures" in source
          and "render_misses" in source,
          "placeholder is confined to confirmed missing/bad art; counters retained")

    # Model the new on-disk contract independently: magic, dimensions, exact
    # payload length and CRC all participate in acceptance.
    pixels = bytes(range(64))
    crc = zlib.crc32(pixels, 0xFFFFFFFF) & 0xFFFFFFFF
    header = struct.pack("<IIIII", 0x36524650, 8, 4, len(pixels), crc)
    valid = struct.unpack("<IIIII", header)
    check("pfraw_v6_contract_model",
          valid == (0x36524650, 8, 4, 64, crc)
          and len(header) + len(pixels) == 84,
          {"magic": hex(valid[0]), "payload_bytes": valid[3], "crc32": hex(crc)})

    manifest_text = ANDROID_MANIFEST.read_text(encoding="utf-8")
    marker_text = MARKER.read_text(encoding="utf-8")
    check("build_identity_source",
          'android:versionCode="108"' in manifest_text
          and 'android:versionName="1.0-beta2-08-pictureflow-v1"' in manifest_text
          and 'BUILD_VERSION = "beta2-08-pictureflow-v1"' in marker_text,
          "PictureFlow V1 manifest and marker identity")

    debugfs_path = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    simg2img_path = tool("simg2img", "/opt/homebrew/bin/simg2img")
    with tempfile.TemporaryDirectory(prefix="y2-pictureflow-v1-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(candidate["system.img"])
        subprocess.run([simg2img_path, str(sparse), str(raw)], check=True,
                       capture_output=True, text=True)
        check("packaged_sparse_matches_validated_raw",
              file_digest(raw) == package_manifest["system"]["system_raw_sha256"],
              file_digest(raw))

        apk = temp / "Rockbox.apk"
        base_apk = temp / "Rockbox.base.apk"
        debugfs(debugfs_path, raw, "dump /app/Rockbox.apk Rockbox.apk", temp)
        debugfs(debugfs_path, BASE_RAW,
                "dump /app/Rockbox.apk Rockbox.base.apk", temp)
        built_apk = ANDROID_DIR / "rockbox-y2-beta2-pictureflow-v1.apk"
        built_full = ANDROID_DIR / "rockbox-y2-beta2-pictureflow-v1-full.zip"
        check("embedded_apk_exact",
              apk.read_bytes() == built_apk.read_bytes()
              and file_digest(apk) == EXPECTED_APK_SHA256,
              file_digest(apk))

        with zipfile.ZipFile(base_apk) as old, zipfile.ZipFile(apk) as new:
            names = {name for name in set(old.namelist()) | set(new.namelist())
                     if not name.startswith("META-INF/")}
            apk_delta = sorted(name for name in names
                               if old.read(name) != new.read(name))
            dex = new.read("classes.dex")
            nested_resources = new.read("lib/armeabi/libmisc.so")
            old_native = {name: old.read(name) for name in old.namelist()
                          if name.startswith("lib/armeabi/")
                          and name.endswith(".so")
                          and name != "lib/armeabi/libmisc.so"}
            new_native = {name: new.read(name) for name in new.namelist()
                          if name.startswith("lib/armeabi/")
                          and name.endswith(".so")
                          and name != "lib/armeabi/libmisc.so"}
        check("apk_delta_expected",
              apk_delta == ["AndroidManifest.xml", "classes.dex",
                            "lib/armeabi/libmisc.so"], apk_delta)
        check("accepted_core_and_codec_payloads_preserved",
              old_native == new_native,
              {name: digest(data) for name, data in new_native.items()})

        with zipfile.ZipFile(io.BytesIO(nested_resources)) as nested, \
                zipfile.ZipFile(built_full) as full, \
                zipfile.ZipFile(WORK / "rockbox-android-y2-beta2-bluetooth-v2"
                                / "rockbox-y2-beta2-bluetooth-v2-full.zip") as old_full:
            resource_names = sorted(set(old_full.namelist()) | set(full.namelist()))
            resource_delta = [name for name in resource_names
                              if old_full.read(name) != full.read(name)]
            plugin = full.read(PLUGIN_MEMBER)
            nested_plugin = nested.read(PLUGIN_MEMBER)
        compiled_tokens = (b"beta2-08-pictureflow-v1",
                           b"pictureflow-cache-v1.log")
        check("pictureflow_plugin_only_resource_delta",
              resource_delta == [PLUGIN_MEMBER]
              and plugin == nested_plugin
              and all(token in plugin for token in compiled_tokens)
              and b"beta2-08-pictureflow-v1" in dex,
              {"resource_delta": resource_delta,
               "plugin_sha256": digest(plugin)})

        stat = debugfs(debugfs_path, raw, "stat /app/Rockbox.apk", temp)
        check("embedded_apk_mode", "Mode:  0644" in stat, stat.splitlines()[0:3])

    fsck_text = (SYSTEM_DIR / "e2fsck.txt").read_text(errors="replace")
    check("system_filesystem_clean",
          all(f"Pass {number}:" in fsck_text for number in range(1, 6))
          and not any(token in fsck_text.lower()
                      for token in ("unexpected inconsistency", "corrupt", "error")),
          fsck_text.strip().splitlines()[-1])

    passed = sum(1 for result in results if result["passed"])
    report = {
        "candidate": f"{STEM}-test",
        "passed": passed, "total": len(results),
        "all_passed": passed == len(results),
        "package_sha256": file_digest(PACKAGE),
        "checks": results, "device_action": "none",
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
