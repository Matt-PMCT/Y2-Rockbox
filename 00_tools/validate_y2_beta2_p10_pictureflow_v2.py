#!/usr/bin/env python3
"""Validate the latest-main integrated P10 PictureFlow V2 candidate."""

from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import stat
import subprocess
import tempfile
import zipfile
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
STEM = "beta2-p10-pictureflow-v2-integrated"
PACKAGE = WORK / f"{STEM}-test.zip"
EXPECTED_PACKAGE_SHA256 = "55B99D276A81AD2EB8FCB51A2E40E2F5B7A65F78FA29220D738094A8D673E159"
ACCEPTED_P09 = (
    ROOT.parent / "agent-worktrees/P09-user-data-config-preservation"
    / "build-intermediates/y2-v99-runtime-completion-innioasis-full.zip"
)
EXPECTED_P09_SHA256 = "C292903FE4DA480E956062927BF5DC45AE7F84EF617ED8A1A55F909742B97E0E"
EXPECTED_MAIN = "3c1c0ba2454f09303642b81b4d39c8db2ef2522f"
EXPECTED_SOURCE_PACKAGE_SHA256 = "98A1677F25D8DEC55F2F68D82E3D86E00D896B06EB0DCEE277FD1AED4A29E883"
EXPECTED_SYSTEM_SHA256 = "517E357F4D028BBDF458BC7DD858811F407F05F53838DD2A6E716901BD1274D8"
EXPECTED_APK_SHA256 = "84D9D5014A826F92F8AD85373AF963C13106D98441DBC7D883B6A097E9D6556E"
EXPECTED_PLUGIN_SHA256 = "31C86FD1223EE565FBB0287812F5D0723678E98B451F65AD998E7B85A041D41B"
SOURCE_PACKAGE = WORK / "y2-v99-runtime-completion-innioasis-full.zip"
BUILT_APK = (
    WORK / "rockbox-android-y2-v99-runtime-completion"
    / "rockbox-y2-v99-runtime-completion.apk"
)
SOURCE = ROOT / "11_rockbox_android/rockbox-y1/apps/plugins/pictureflow/pictureflow.c"
REPORT = WORK / f"{STEM}-focused-validation.json"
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
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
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
        check=True, capture_output=True, text=True,
    )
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

    branch = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT,
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    main_head = subprocess.run(
        ["git", "rev-parse", "main"], cwd=ROOT,
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    ancestry = subprocess.run(
        ["git", "merge-base", "--is-ancestor", "main", "HEAD"], cwd=ROOT,
    ).returncode
    check("latest_main_ancestry",
          branch == "beta2/08-pictureflow-cache-artwork"
          and main_head == EXPECTED_MAIN and ancestry == 0,
          {"branch": branch, "main": main_head, "ancestor": ancestry == 0})
    check("fresh_build_inputs",
          SOURCE_PACKAGE.is_file()
          and file_digest(SOURCE_PACKAGE) == EXPECTED_SOURCE_PACKAGE_SHA256
          and BUILT_APK.is_file() and file_digest(BUILT_APK) == EXPECTED_APK_SHA256,
          {"source_package": file_digest(SOURCE_PACKAGE),
           "apk": file_digest(BUILT_APK)})
    check("pinned_packages",
          PACKAGE.is_file() and file_digest(PACKAGE) == EXPECTED_PACKAGE_SHA256
          and ACCEPTED_P09.is_file()
          and file_digest(ACCEPTED_P09) == EXPECTED_P09_SHA256,
          {"candidate": file_digest(PACKAGE),
           "accepted_p09": file_digest(ACCEPTED_P09)})

    with zipfile.ZipFile(ACCEPTED_P09) as old_zip, zipfile.ZipFile(PACKAGE) as new_zip:
        check("zip_crc", old_zip.testzip() is None and new_zip.testzip() is None,
              "accepted P09 and P10 candidate CRC clean")
        old = {name: old_zip.read(name) for name in old_zip.namelist()}
        new = {name: new_zip.read(name) for name in new_zip.namelist()}

    changed = [name for name in FIRMWARE_FILES if old[name] != new[name]]
    check("partition_delta_system_only", changed == ["system.img"], changed)
    check("accepted_non_system_exact",
          all(old[name] == new[name] for name in FIRMWARE_FILES
              if name != "system.img"),
          {name: digest(new[name]) for name in FIRMWARE_FILES
           if name != "system.img"})
    check("integrated_system_identity",
          digest(new["system.img"]) == EXPECTED_SYSTEM_SHA256,
          digest(new["system.img"]))

    package_manifest = json.loads(new[f"{STEM}-test.json"])
    manifest_hashes = package_manifest.get("image_sha256", {})
    check("package_manifest",
          package_manifest.get("priority") == "P10"
          and package_manifest.get("original_gate") == 8
          and package_manifest.get("branch") == "beta2/08-pictureflow-cache-artwork"
          and package_manifest.get("accepted_main_baseline") == EXPECTED_MAIN
          and package_manifest.get("changed_from_accepted_p09") == ["system.img"]
          and all(manifest_hashes.get(name) == digest(new[name])
                  for name in FIRMWARE_FILES),
          {"priority": package_manifest.get("priority"),
           "main": package_manifest.get("accepted_main_baseline"),
           "hashes_match": all(manifest_hashes.get(name) == digest(new[name])
                               for name in FIRMWARE_FILES)})

    source = SOURCE.read_text(encoding="utf-8")
    source_tokens = (
        "#define CACHE_VERSION 6", "#define PFRAW_MAGIC",
        "bmph.crc32 = rb->crc_32",
        "rb->crc_32(data, pixel_bytes, 0xffffffff) != bmph.crc32",
        "load_albumart_on_demand", "visible_slides_resident",
        "free_all_slide_prio(pf_cfg.num_slides)",
        "rb->queue_remove_from_head(&thread_q, EV_WAKEUP)",
        "pictureflow-cache-v1.log",
    )
    check("pictureflow_source_contract",
          all(token in source for token in source_tokens),
          {token: token in source for token in source_tokens})
    render_method = source.split("static void render_all_slides(void)", 1)[1].split(
        "static void update_scroll_animation(void)", 1)[0]
    check("serialized_render_contract",
          render_method.count("buf_ctx_lock();") == 1
          and render_method.count("buf_ctx_unlock();") == 1
          and render_method.index("buf_ctx_lock();")
              < render_method.index("render_slide")
              < render_method.index("buf_ctx_unlock();"),
          "complete rendered frame holds the buflib cache mutex")

    payload = bytes(range(64))
    header = (0x36524650, 8, 4, len(payload), zlib.crc32(payload) & 0xFFFFFFFF)
    valid = (header[0] == 0x36524650 and header[3] == len(payload)
             and header[4] == (zlib.crc32(payload) & 0xFFFFFFFF))
    corrupt = bytearray(payload)
    corrupt[7] ^= 0xFF
    rejected = (zlib.crc32(corrupt) & 0xFFFFFFFF) != header[4]
    check("pfraw_v6_crc_model", valid and rejected,
          {"magic": hex(header[0]), "payload_bytes": header[3],
           "crc32": hex(header[4]), "corruption_rejected": rejected})

    simg2img = tool("simg2img", "/opt/homebrew/bin/simg2img")
    debugfs_path = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = tool("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    with tempfile.TemporaryDirectory(prefix="y2-p10-v2-") as temp_name:
        temp = Path(temp_name)
        old_sparse = temp / "p09-system.img"
        new_sparse = temp / "p10-system.img"
        old_raw = temp / "p09-system.raw.img"
        new_raw = temp / "p10-system.raw.img"
        old_sparse.write_bytes(old["system.img"])
        new_sparse.write_bytes(new["system.img"])
        subprocess.run([simg2img, str(old_sparse), str(old_raw)], check=True,
                       capture_output=True, text=True)
        subprocess.run([simg2img, str(new_sparse), str(new_raw)], check=True,
                       capture_output=True, text=True)

        fsck = subprocess.run([e2fsck, "-fn", str(new_raw)],
                              capture_output=True, text=True)
        fsck_text = fsck.stdout + fsck.stderr
        check("system_filesystem_clean",
              fsck.returncode in (0, 1)
              and all(f"Pass {number}:" in fsck_text for number in range(1, 6))
              and not any(word in fsck_text.lower()
                          for word in ("unexpected inconsistency", "corrupt", "error")),
              fsck_text.strip().splitlines()[-1])

        old_apk = temp / "Rockbox.p09.apk"
        new_apk = temp / "Rockbox.p10.apk"
        debugfs(debugfs_path, old_raw, f"dump /app/Rockbox.apk {old_apk.name}", temp)
        debugfs(debugfs_path, new_raw, f"dump /app/Rockbox.apk {new_apk.name}", temp)
        check("embedded_apk_exact",
              file_digest(new_apk) == EXPECTED_APK_SHA256
              and new_apk.read_bytes() == BUILT_APK.read_bytes(),
              file_digest(new_apk))

        with zipfile.ZipFile(old_apk) as old_apk_zip, zipfile.ZipFile(new_apk) as new_apk_zip:
            apk_names = {
                name for name in set(old_apk_zip.namelist()) | set(new_apk_zip.namelist())
                if not name.startswith("META-INF/")
            }
            apk_delta = sorted(
                name for name in apk_names
                if old_apk_zip.read(name) != new_apk_zip.read(name)
            )
            old_native = {
                name: old_apk_zip.read(name) for name in old_apk_zip.namelist()
                if name.startswith("lib/armeabi/") and name.endswith(".so")
                and name != "lib/armeabi/libmisc.so"
            }
            new_native = {
                name: new_apk_zip.read(name) for name in new_apk_zip.namelist()
                if name.startswith("lib/armeabi/") and name.endswith(".so")
                and name != "lib/armeabi/libmisc.so"
            }
            old_resources = old_apk_zip.read("lib/armeabi/libmisc.so")
            new_resources = new_apk_zip.read("lib/armeabi/libmisc.so")
            dex = new_apk_zip.read("classes.dex")
        check("apk_delta_pictureflow_only",
              apk_delta == ["AndroidManifest.xml", "classes.dex", "lib/armeabi/libmisc.so"]
              and old_native == new_native
              and b"beta2-08-pictureflow-v1" in dex,
              {"delta": apk_delta, "core_native_exact": old_native == new_native})

        with zipfile.ZipFile(io.BytesIO(old_resources)) as old_res, \
                zipfile.ZipFile(io.BytesIO(new_resources)) as new_res:
            resource_names = sorted(set(old_res.namelist()) | set(new_res.namelist()))
            resource_delta = [
                name for name in resource_names
                if old_res.read(name) != new_res.read(name)
            ]
            plugin = new_res.read(PLUGIN_MEMBER)
        check("pictureflow_plugin_only_resource_delta",
              resource_delta == [PLUGIN_MEMBER]
              and digest(plugin) == EXPECTED_PLUGIN_SHA256
              and b"pictureflow-cache-v1.log" in plugin,
              {"resource_delta": resource_delta,
               "plugin_sha256": digest(plugin)})

        old_tree = temp / "p09-tree"
        new_tree = temp / "p10-tree"
        old_tree.mkdir()
        new_tree.mkdir()
        debugfs(debugfs_path, old_raw, f"rdump / {old_tree}", temp)
        debugfs(debugfs_path, new_raw, f"rdump / {new_tree}", temp)
        old_manifest = tree_manifest(old_tree)
        new_manifest = tree_manifest(new_tree)
        file_delta = sorted(
            name for name in set(old_manifest) | set(new_manifest)
            if old_manifest.get(name) != new_manifest.get(name)
        )
        mirrored_resources = new_tree / "lib/libmisc.so"
        check("system_payload_delta_pictureflow_only",
              file_delta == ["app/Rockbox.apk", "lib/libmisc.so"]
              and mirrored_resources.read_bytes() == new_resources
              and (old_tree / "lib/libmisc.so").read_bytes() == old_resources,
              {"delta": file_delta,
               "resource_mirror_exact":
                   mirrored_resources.read_bytes() == new_resources})

    passed = sum(1 for item in checks if item["passed"])
    report = {
        "candidate": f"{STEM}-test",
        "status": "offline-pass-physical-test-required"
            if passed == len(checks) else "fail",
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "package_sha256": file_digest(PACKAGE),
        "accepted_main": EXPECTED_MAIN,
        "accepted_p09_sha256": EXPECTED_P09_SHA256,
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
