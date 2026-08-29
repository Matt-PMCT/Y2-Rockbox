#!/usr/bin/env python3
"""Build P14 V1 on the exact physically accepted P12 package."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
P14_VARIANT = os.environ.get("Y2_P14_VARIANT", "v1")
if P14_VARIANT not in ("v1", "v2", "v3", "v4", "v5", "v6", "v7", "v8"):
    raise RuntimeError(f"unsupported P14 variant: {P14_VARIANT}")
BUILD_ID = f"beta2-p14-boot-presentation-{P14_VARIANT}"
P12_ROOT = (ROOT.parent / "P05-volume-long-press-skip" / "build-intermediates")
BASE = P12_ROOT / "beta2-p12-volume-longpress-v5-p11-base-test.zip"
BASE_SHA256 = "1127A6E7B9009EC31B37C080F914B5E433848CC7A579B926D7E4CB16AE1BC491"
INTEGRITY_V3_SHA256 = "0E800FDBC28231DBF3DEA3B64580CD3799B03CE290396EB7B8098D21F3E9F35C"
BASELINE_LOCK = ROOT / "config/y2-beta2-current-accepted-baseline.json"
APK_DIR = WORK / f"rockbox-android-y2-{BUILD_ID}"
APK = APK_DIR / f"rockbox-y2-{BUILD_ID}.apk"
FULL = APK_DIR / f"rockbox-y2-{BUILD_ID}-full.zip"
MONITOR = APK_DIR / "y2_volume_hold"
IMAGE_WORK = WORK / f"{BUILD_ID}-images"
SYSTEM_WORK = WORK / f"{BUILD_ID}-system"
STEM = f"{BUILD_ID}-p12-base"
OUT = WORK / f"{STEM}-test.zip"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
REPORT = WORK / f"{STEM}-build.json"
ROUTE_SOURCE = ROOT / f"00_tools/y2_p14_boot_route_{P14_VARIANT}.sh"
GUARD_SOURCE = ROOT / (
    "00_tools/y2_p14_presentation_guard_v5.sh"
    if P14_VARIANT in ("v5", "v6", "v7", "v8")
    else "00_tools/y2_p14_presentation_guard_v3.sh"
    if P14_VARIANT == "v4"
    else f"00_tools/y2_p14_presentation_guard_{P14_VARIANT}.sh")
ZIP_TIMESTAMP = (2026, 8, 27, 9, 0, 0)
CPIO_MTIME = 1787814000
FS_TIMESTAMP = "1787814000"
FIRMWARE_FILES = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)
ROUTE_SCRIPT = "sbin/y2v36route.sh"
GUARD_SCRIPT = "sbin/y2v40routeguard.sh"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


INTEGRITY_TOOLS = load(
    "p14_integrity_tools", ROOT / "00_tools/build_y2_beta2_integrity_v3.py")
PATCHER = INTEGRITY_TOOLS.PATCHER


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def command_path(name: str, fallback: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    candidate = Path(fallback)
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError(f"required command is unavailable: {name}")


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("P14 package failed CRC")


def deterministic_animation(source: bytes) -> tuple[bytes, dict[str, object]]:
    with zipfile.ZipFile(io.BytesIO(source)) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted P12 boot animation failed CRC")
        descriptor = archive.read("desc.txt").decode("ascii").strip().splitlines()
        names = sorted(name for name in archive.namelist()
                       if name.startswith("part0/") and not name.endswith("/"))
        frames = [archive.read(name) for name in names]
    if descriptor != ["480 360 20", "p 0 0 part0"] or len(frames) != 117:
        raise RuntimeError(
            f"accepted P12 boot animation drifted: {descriptor} frames={len(frames)}")
    cycle = frames[:39]
    if frames[39:78] != cycle or frames[78:117] != cycle \
            or len({sha256_bytes(frame) for frame in frames}) != 39:
        raise RuntimeError("accepted P12 animation is not three exact 39-frame cycles")
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_STORED) as archive:
        for name, data in [("desc.txt", b"480 360 20\np 0 0 part0\n"),
                           ("part0/", b"")]:
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = (0o755 if name.endswith("/") else 0o644) << 16
            archive.writestr(info, data)
        for name, frame in zip(names[:39], cycle):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o644 << 16
            archive.writestr(info, frame)
    result = output.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("optimized P14 boot animation failed CRC")
    return result, {
        "source_sha256": sha256_bytes(source),
        "output_sha256": sha256_bytes(result),
        "source_frames": 117,
        "unique_motion_frames": 39,
        "decoded_first_pass_reduction_percent": 66.7,
        "descriptor": ["480 360 20", "p 0 0 part0"],
    }


def patch_bootanimation_binary(source: bytes) -> bytes:
    old = b"service.bootanim.exit"
    new = b"y2.bootanim.titlegate"
    if len(old) != len(new) or source.count(old) != 1 or new in source:
        raise RuntimeError("accepted P12 bootanimation binary anchor drifted")
    result = source.replace(old, new, 1)
    if len(result) != len(source) or result.count(new) != 1 or old in result:
        raise RuntimeError("P14 bootanimation binary patch failed")
    return result


def focused_five_target_scatter(source: bytes) -> bytes:
    """Retain only the historically proven state-preserving P14 targets."""
    text = source.decode("utf-8")
    keep = {"UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"}
    pieces = text.split("- partition_index: ")
    output = pieces[0]
    seen: set[str] = set()
    for block in pieces[1:]:
        partition = ""
        for line in block.splitlines():
            if line.startswith("  partition_name: "):
                partition = line.split(":", 1)[1].strip()
                break
        if partition in keep:
            seen.add(partition)
        elif partition:
            anchor = "  is_download: true\n"
            if anchor in block:
                block = block.replace(anchor, "  is_download: false\n", 1)
        output += "- partition_index: " + block
    if seen != keep:
        raise RuntimeError(f"focused scatter target drift: {sorted(seen)}")
    result = output.encode("utf-8")
    expected = "DC2F0769ED4697FE16846FAB092A2D7FD91F6EA117957C9EC4B8EF5ECA83E658"
    if sha256_bytes(result) != expected:
        raise RuntimeError("focused five-target scatter differs from proven V10-V17")
    return result


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe P14 image path: {IMAGE_WORK}")
    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    route_source = (ROOT / "00_tools/y2_p14_boot_route_v5.sh"
                    if P14_VARIANT in ("v6", "v7", "v8") else ROUTE_SOURCE)
    route = route_source.read_bytes()
    guard = GUARD_SOURCE.read_bytes()
    if P14_VARIANT in ("v6", "v7", "v8"):
        variant = P14_VARIANT.encode("ascii")
        route = route.replace(b"p14-v5", b"p14-" + variant).replace(
                b"p14_v5", b"p14_" + variant).replace(
                b"presentation-v5", b"presentation-" + variant)
        guard = guard.replace(b"p14-v5", b"p14-" + variant).replace(
                b"p14_v5", b"p14_" + variant).replace(
                b"presentation-v5", b"presentation-" + variant)
    if P14_VARIANT in ("v7", "v8"):
        environment_anchor = b'ROCKBOX_MEDIA_RECEIVER=\'org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver\'\n'
        environment = b'''ROCKBOX_MEDIA_RECEIVER='org.rockbox/org.rockbox.Helper.MediaButtonReceiver$MediaReceiver'\nCANONICAL_BOOTCLASSPATH="/system/framework/core.jar:/system/framework/conscrypt.jar:/system/framework/okhttp.jar:/system/framework/core-junit.jar:/system/framework/bouncycastle.jar:/system/framework/ext.jar:/system/framework/framework.jar:/system/framework/framework2.jar:/system/framework/telephony-common.jar:/system/framework/voip-common.jar:/system/framework/mms-common.jar:/system/framework/android.policy.jar:/system/framework/services.jar:/system/framework/apache-xml.jar:/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:/system/framework/mediatek-telephony-common.jar:/system/framework/mediatek-tablet.jar"\n\nBOOTCLASSPATH="$CANONICAL_BOOTCLASSPATH"\nBOOTCLASSPATH_EX="/system/framework/mediatek-op.jar"\nANDROID_ROOT="/system"\nANDROID_DATA="/data"\nANDROID_STORAGE="/storage"\nexport BOOTCLASSPATH BOOTCLASSPATH_EX ANDROID_ROOT ANDROID_DATA ANDROID_STORAGE\n'''
        if guard.count(environment_anchor) != 1:
            raise RuntimeError("P14 V7/V8 guard environment anchor drifted")
        guard = guard.replace(environment_anchor, environment, 1)
        query_anchor = b'''    else\n        wait "$QUERY_PID" 2>/dev/null\n        QUERY=$(cat "$QUERY_FILE" 2>/dev/null)\n    fi\n'''
        query_diagnostic = b'''    else\n        wait "$QUERY_PID" 2>/dev/null\n        QUERY_EXIT=$?\n        QUERY=$(cat "$QUERY_FILE" 2>/dev/null)\n        echo "event=title-query-result exit=$QUERY_EXIT cycle=$CYCLE bytes=$(wc -c < \"$QUERY_FILE\" 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)" >> "$LOG"\n        echo "$QUERY" >> "$LOG"\n    fi\n'''
        if guard.count(query_anchor) != 1:
            raise RuntimeError("P14 V7/V8 guard query anchor drifted")
        guard = guard.replace(query_anchor, query_diagnostic, 1)
    if not route.startswith(b"#!/system/bin/sh\n") \
            or not guard.startswith(b"#!/system/bin/sh\n"):
        raise RuntimeError("P14 init scripts have invalid shebangs")
    reports: dict[str, object] = {}
    for name in ("boot.img", "recovery.img"):
        path = IMAGE_WORK / name
        path.write_bytes(members[name])
        entries, *_ = PATCHER.ramdisk(path.read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        for required in (ROUTE_SCRIPT, GUARD_SCRIPT):
            if required not in source:
                raise RuntimeError(f"P14 {name} missing {required}")
        reports[name] = PATCHER.patch_image(name, {
            ROUTE_SCRIPT: route,
            GUARD_SCRIPT: guard,
        })
        members[name] = path.read_bytes()
    return reports


def mutate(debugfs: str, raw: Path, request: str,
           environment: dict[str, str]) -> None:
    subprocess.run(
        [debugfs, "-w", "-R", request, str(raw)], check=True,
        text=True, capture_output=True, cwd=SYSTEM_WORK, env=environment)


def dump(debugfs: str, raw: Path, target: str, output: str) -> Path:
    destination = SYSTEM_WORK / output
    subprocess.run(
        [debugfs, "-R", f"dump {target} {destination.name}", str(raw)],
        check=True, text=True, capture_output=True, cwd=SYSTEM_WORK)
    return destination


def build_system(base_sparse: bytes) -> dict[str, object]:
    if SYSTEM_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"unsafe P14 system path: {SYSTEM_WORK}")
    if SYSTEM_WORK.exists():
        shutil.rmtree(SYSTEM_WORK)
    SYSTEM_WORK.mkdir(parents=True)
    sparse_base = SYSTEM_WORK / "system.base.img"
    raw = SYSTEM_WORK / "system.raw.img"
    sparse_fill = SYSTEM_WORK / "system.fill.img"
    sparse = SYSTEM_WORK / "system.img"
    sparse_base.write_bytes(base_sparse)

    simg2img = command_path("simg2img", "/opt/homebrew/bin/simg2img")
    img2simg = command_path("img2simg", "/opt/homebrew/bin/img2simg")
    debugfs = command_path("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = command_path("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    subprocess.run([simg2img, str(sparse_base), str(raw)], check=True,
                   text=True, capture_output=True)
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP)

    accepted_animation = dump(
        debugfs, raw, "/media/bootanimation.zip", "bootanimation.p12.zip")
    accepted_binary = dump(
        debugfs, raw, "/bin/bootanimation", "bootanimation.p12.bin")
    animation, animation_report = deterministic_animation(
        accepted_animation.read_bytes())
    binary = patch_bootanimation_binary(accepted_binary.read_bytes())
    animation_path = SYSTEM_WORK / "bootanimation.p14.zip"
    binary_path = SYSTEM_WORK / "bootanimation.p14.bin"
    native_path = SYSTEM_WORK / "librockbox.p14.so"
    apk_path = SYSTEM_WORK / "Rockbox.p14.apk"
    monitor_path = SYSTEM_WORK / "y2_volume_hold.p14"
    animation_path.write_bytes(animation)
    binary_path.write_bytes(binary)
    shutil.copyfile(APK, apk_path)
    shutil.copyfile(MONITOR, monitor_path)
    with zipfile.ZipFile(APK) as archive:
        native_path.write_bytes(archive.read("lib/armeabi/librockbox.so"))
    system_context = SYSTEM_WORK / "system-file.selinux"
    toolbox_context = SYSTEM_WORK / "toolbox-exec.selinux"
    system_context.write_bytes(b"u:object_r:system_file:s0\0")
    toolbox_context.write_bytes(b"u:object_r:toolbox_exec:s0\0")

    replacements = (
        ("/app/Rockbox.apk", apk_path, "0644", system_context),
        ("/lib/librockbox.so", native_path, "0644", system_context),
        ("/media/bootanimation.zip", animation_path, "0644", system_context),
        ("/bin/bootanimation", binary_path, "0755", system_context),
        ("/bin/y2_volume_hold", monitor_path, "0755", toolbox_context),
    )
    for target, source, mode, context in replacements:
        mutate(debugfs, raw, f"rm {target}", environment)
        mutate(debugfs, raw, f"write {source.name} {target}", environment)
        mutate(debugfs, raw, f"sif {target} mode 010{mode}", environment)
        mutate(debugfs, raw,
               f"ea_set -f {context.name} {target} security.selinux", environment)

    readbacks: dict[str, str] = {}
    for target, source, mode, context in replacements:
        name = target.strip("/").replace("/", "-") + ".dump"
        dumped = dump(debugfs, raw, target, name)
        if dumped.read_bytes() != source.read_bytes():
            raise RuntimeError(f"P14 system readback differs: {target}")
        stat = subprocess.run(
            [debugfs, "-R", f"stat {target}", str(raw)], check=True,
            text=True, capture_output=True).stdout
        xattr = subprocess.run(
            [debugfs, "-R", f"ea_list {target}", str(raw)], check=True,
            text=True, capture_output=True).stdout
        expected_context = context.read_bytes().rstrip(b"\0").decode()
        if f"Mode:  {mode}" not in stat or expected_context not in xattr:
            raise RuntimeError(f"P14 system mode/context differs: {target}")
        readbacks[target] = sha256(dumped)

    fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                          capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (SYSTEM_WORK / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("P14 system filesystem validation failed")
    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True,
                   text=True, capture_output=True)
    rewrite = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], check=True, text=True, capture_output=True)
    (SYSTEM_WORK / "sparse-rewrite.txt").write_text(
        rewrite.stdout, encoding="utf-8")
    return {
        "system_img": sparse,
        "system_raw_sha256": sha256(raw),
        "system_sparse_sha256": sha256(sparse),
        "apk_sha256": sha256(APK),
        "resources_sha256": sha256(FULL),
        "monitor_sha256": sha256(MONITOR),
        "payload_readback_sha256": readbacks,
        "bootanimation": animation_report,
        "bootanimation_binary": {
            "source_sha256": sha256(accepted_binary),
            "output_sha256": sha256(binary_path),
            "property_from": "service.bootanim.exit",
            "property_to": "y2.bootanim.titlegate",
            "size_preserved": len(binary) == len(accepted_binary.read_bytes()),
        },
        "fsck": "passes 1-5",
    }


def validate_lineage() -> tuple[str, str, str]:
    lock = json.loads(BASELINE_LOCK.read_text(encoding="utf-8"))
    if lock["package"]["sha256"].upper() != INTEGRITY_V3_SHA256:
        raise RuntimeError("accepted Integrity V3 baseline lock drifted")
    if not BASE.is_file() or sha256(BASE) != BASE_SHA256:
        raise RuntimeError("exact physically accepted P12 package is missing or drifted")
    if not all(path.is_file() for path in (APK, FULL, MONITOR)):
        raise RuntimeError("fresh P14 Android payload is missing")
    main_commit = git("rev-parse", "main")
    head_commit = git("rev-parse", "HEAD")
    if subprocess.run([
            "git", "-C", str(ROOT), "merge-base", "--is-ancestor",
            main_commit, head_commit]).returncode != 0:
        raise RuntimeError("latest main is not an ancestor of P14")
    submodule = ROOT / "11_rockbox_android/rockbox-y1"
    submodule_commit = git("rev-parse", "HEAD", cwd=submodule)
    if subprocess.run([
            "git", "-C", str(submodule), "merge-base", "--is-ancestor",
            "52f6936ad2df2a99a385b960fed99be2ac455e51",
            submodule_commit]).returncode != 0:
        raise RuntimeError("P14 submodule does not retain accepted P12 ancestry")
    return head_commit, main_commit, submodule_commit


def main() -> None:
    head_commit, main_commit, submodule_commit = validate_lineage()
    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted P12 package failed CRC")
        members = {name: archive.read(name) for name in archive.namelist()}
        base_firmware = {name: archive.read(name) for name in FIRMWARE_FILES}
    required_manifests = (
        "beta2-integrity-v3-test.json",
        "beta2-p11-pictureflow-v8-integrity-test.json",
        "beta2-p12-volume-longpress-v5-p11-base-test.json",
    )
    if any(name not in members for name in required_manifests):
        raise RuntimeError("accepted P12 lineage manifests are incomplete")
    p11 = json.loads(members[required_manifests[1]])
    p12 = json.loads(members[required_manifests[2]])
    if p11["base"]["sha256"].upper() != INTEGRITY_V3_SHA256 \
            or p12["base"]["sha256"].upper() != \
            "227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768":
        raise RuntimeError("P12-to-Integrity-V3 provenance drifted")

    image_reports = patch_boot_images(members)
    system_report = build_system(base_firmware["system.img"])
    members["system.img"] = Path(system_report["system_img"]).read_bytes()
    if P14_VARIANT in ("v5", "v6", "v7", "v8"):
        members["MT6582_Android_scatter.txt"] = focused_five_target_scatter(
            base_firmware["MT6582_Android_scatter.txt"])
    changed = [name for name in FIRMWARE_FILES
               if members[name] != base_firmware[name]]
    expected_changed = (["MT6582_Android_scatter.txt", "boot.img",
                         "recovery.img", "system.img"]
                        if P14_VARIANT in ("v5", "v6", "v7", "v8")
                        else ["boot.img", "recovery.img", "system.img"])
    if changed != expected_changed:
        raise RuntimeError(f"unexpected P14 partition delta: {changed}")

    iteration = {
        "v1": "v1-fast-authenticated-title-handoff",
        "v2": "v2-verified-route-provider-title-handoff",
        "v3": "v3-direct-route-late-title-handoff",
        "v4": "v4-prelaunch-package-settle",
        "v5": "v5-state-preserving-async-route",
        "v6": "v6-cross-process-route-race-repair",
        "v7": "v7-runtime-authenticated-title-release",
        "v8": "v8-benchmark-stable-visible-title-dwell",
    }[P14_VARIANT]
    manifest = {
        "package": f"{STEM}-test",
        "release": "Beta v1.2.0",
        "priority": "P14",
        "original_gate": 1,
        "branch": "beta2/01-boot-feedback-presentation-final",
        "iteration": iteration,
        "status": "physical-test candidate; not a Beta release",
        "build_parent_commit": head_commit,
        "accepted_main": main_commit,
        "rockbox_submodule_commit": submodule_commit,
        "accepted_integrity_v3_sha256": INTEGRITY_V3_SHA256,
        "base": {
            "package": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": "P12 accepted and merged; P14 baseline timed at 72.143 seconds",
        },
        "changed_from_p12": [name for name in changed
                              if name != "MT6582_Android_scatter.txt"],
        "writer": ({
            "mode": "five-target Download Only",
            "write_order": ["UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"],
            "preserved": ["PRELOADER", "MBR", "EBR1", "SEC_RO", "EBR2",
                          "CACHE", "USRDATA"],
            "scatter_sha256": sha256_bytes(
                members["MT6582_Android_scatter.txt"]),
        } if P14_VARIANT in ("v5", "v6", "v7", "v8") else {"mode": "legacy full package"}),
        "release_goals": {
            "responsive_rockbox_root_seconds": "under 30.000",
            "visible_order": "SPYCE animation -> Rockbox title -> Rockbox root",
            "rockbox_title_dwell_seconds": 1,
            "panel_lit_black_frames_after_spyce": 0,
            "startup_haptics": 2,
        },
        "changes": [
            "complete native Rockbox title frame restored on Android",
            ("boot-ID-bound private title-ready file published after lcd_update"
             if P14_VARIANT == "v1"
             else ("boot-ID-bound Binder title-ready signal published after lcd_update"
                   if P14_VARIANT == "v2"
                   else "boot-ID-bound Binder title-ready signal published only at the final pre-root framebuffer")),
            ("2.5-second bounded title hold providing at least one visible second after the measured guard release"
             if P14_VARIANT == "v8"
             else "one-second one-shot title dwell before root-menu drawing"),
            "native bootanimation exits only through y2.bootanim.titlegate",
            "117 source frames deduplicated to one exact 39-frame motion cycle",
            ("route-critical path reduced to service readiness, component policy and asynchronous authenticated HOME dispatch"
             if P14_VARIANT == "v1"
             else ("route waits for registered Rockbox/Stock components and writable primary storage before dispatch"
                   if P14_VARIANT == "v2"
                   else ("acknowledged HOME dispatch itself is the package-readiness probe; storage readiness remains in the app coordinator"
                         if P14_VARIANT == "v3"
                         else ("Rockbox package components settle before acknowledged HOME dispatch; only the separate Stock package is changed afterward"
                               if P14_VARIANT == "v4"
                               else "real package-command readiness precedes one nonblocking authenticated HOME dispatch")))),
            ("package dumps, writable-storage probes, synchronous am -W waits and storage evidence copies removed from launch-critical path"
             if P14_VARIANT == "v1"
             else ("authenticated HOME dispatch is synchronously acknowledged and retried only on a real launch error"
                   if P14_VARIANT == "v2"
                   else ("unsupported KitKat toolbox usleep calls and tight Binder/package polling loops are removed"
                         if P14_VARIANT == "v3"
                         else ("post-launch pm mutations against org.rockbox are prohibited because KitKat may kill the changed package"
                               if P14_VARIANT == "v4"
                               else "am start -W and all package mutation are absent from the launch-critical path")))),
            ("one bounded authenticated HOME reassert at 22 seconds"
             if P14_VARIANT == "v1"
             else ("presentation timeout never exposes a blank Android surface"
                   if P14_VARIANT == "v2"
                   else "title gate accepts the final title marker, with root-ready and resumed-Rockbox functional fallbacks")),
            ("presentation-only 35-second fail-open cannot block route launch"
             if P14_VARIANT == "v1"
             else ("minimal route and presentation evidence is exported to mounted storage without blocking launch"
                   if P14_VARIANT == "v2"
                   else "exactly one destination haptic can be emitted per Android boot")),
            *( [
                "bounded boot-only bright wake lock prevents native animation dimming",
                "native backing framebuffer is cleared without posting before root draw",
                "post-root HOME holds for the SCREEN_ON receiver to restore the existing Rockbox task",
                "focused writer preserves CACHE and USRDATA",
            ] if P14_VARIANT in ("v5", "v6", "v7", "v8") else [] ),
            *( [
                "boot-ID-authenticated route is copied into the isolated route process",
                "two-second Firmware Home watchdog prevents an endless animation if service authorization is absent",
                "route rejection is explicit in the runtime marker instead of silent",
                "final Rockbox title dwell is approximately one second",
            ] if P14_VARIANT == "v6" else [] ),
            *( [
                "presentation guard runs content client with the canonical Android 4.4 runtime environment",
                "native animation release is authenticated by the current boot ID instead of the 45-second foreground fail-open",
                "boot continuity uses a CPU-only wake lock so Android cannot change panel brightness",
                "Rockbox root haptic remains the only Android-side Rockbox startup haptic",
            ] if P14_VARIANT in ("v7", "v8") else [] ),
            *( [
                "V7 physical benchmark route, brightness, haptic and clean-root behavior retained",
                "measured 1.235-second guard latency is covered without adding another launch dependency",
                "predicted visible root remains below 30 seconds with bounded title dwell",
                "stale native diagnostic identity updated to V8/version 126",
            ] if P14_VARIANT == "v8" else [] ),
            "accepted P12 USB guard and broker retained byte-for-byte",
        ],
        "boot_image_patches": image_reports,
        "system": {key: (str(value) if isinstance(value, Path) else value)
                   for key, value in system_report.items()},
        "image_sha256": {name: sha256_bytes(members[name])
                         for name in FIRMWARE_FILES},
        "physical_status": "not yet physically tested",
        "device_action": "none",
    }
    members[f"{STEM}-test.json"] = (
        json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    members[f"BETA2-P14-BOOT-PRESENTATION-{P14_VARIANT.upper()}-READ-ME-FIRST.txt"] = (
        f"Y2 BETA v1.2.0 P14 - BOOT PRESENTATION {P14_VARIANT.upper()} ON ACCEPTED P12\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Target: responsive Rockbox root under 30 seconds with uninterrupted "
        "SPYCE animation, a complete one-second Rockbox title, no lit black "
        "gap, and exactly two readiness haptics.\n"
    ).encode("utf-8")
    deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "base_sha256": BASE_SHA256,
        "accepted_integrity_v3_sha256": INTEGRITY_V3_SHA256,
        "changed_from_p12": changed,
        "apk_sha256": system_report["apk_sha256"],
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
