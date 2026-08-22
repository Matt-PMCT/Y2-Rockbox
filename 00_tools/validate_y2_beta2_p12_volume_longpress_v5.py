#!/usr/bin/env python3
"""Offline validation for P12 V5 explicit screen-off hold delivery."""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
STEM = "beta2-p12-volume-longpress-v5-p11-base"
PACKAGE = WORK / f"{STEM}-test.zip"
BASE = WORK / "beta2-p11-pictureflow-v8-integrity-test.zip"
APK_DIR = WORK / "rockbox-android-y2-beta2-p12-volume-longpress-v5"
APK = APK_DIR / "rockbox-y2-beta2-p12-volume-longpress-v5.apk"
FULL = APK_DIR / "rockbox-y2-beta2-p12-volume-longpress-v5-full.zip"
MONITOR = APK_DIR / "y2_volume_hold"
REPORT = WORK / f"{STEM}-focused-validation.json"
EXPECTED_MAIN = "656343839150aa9ac3b62dd4491a268ce388b872"
EXPECTED_SUBMODULE = "52f6936ad2df2a99a385b960fed99be2ac455e51"
EXPECTED_BASE = "227C3EDED0EEE1E90D5DBFE9E56F979AA4AECB2FFC25619D4510810F15557768"
EXPECTED_RESOURCES = "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"
JNI = (
    "Java_org_rockbox_RockboxFramebuffer_isVolumeLongPressSkipEnabled",
    "Java_org_rockbox_RockboxFramebuffer_dispatchSleepVolumeLongPress",
)
FIRMWARE = (
    "EBR1", "EBR2", "MBR", "MT6582_Android_scatter.txt", "boot.img",
    "cache.img", "lk.bin", "logo.bin", "preloader_eastaeon82_wet_kk.bin",
    "recovery.img", "secro.img", "system.img", "userdata.img",
)


def digest_path(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest().upper()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def tool(name: str, fallback: str) -> str:
    return shutil.which(name) or fallback


def dynamic_symbols(path: Path) -> str:
    return subprocess.run(
        ["/usr/bin/objdump", "-T", str(path)], check=True,
        text=True, capture_output=True,
    ).stdout


def main() -> None:
    checks: list[dict[str, object]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append({"name": name, "passed": bool(passed), "detail": detail})

    required = (PACKAGE, BASE, APK, FULL, MONITOR)
    missing = [str(item) for item in required if not item.is_file()]
    check("required_artifacts", not missing, missing or "all present")
    if missing:
        raise SystemExit(1)

    branch = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT, check=True,
        text=True, capture_output=True).stdout.strip()
    main_head = subprocess.run(
        ["git", "rev-parse", "main"], cwd=ROOT, check=True,
        text=True, capture_output=True).stdout.strip()
    submodule = ROOT / "11_rockbox_android/rockbox-y1"
    sub_head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=submodule, check=True,
        text=True, capture_output=True).stdout.strip()
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", "main", "HEAD"],
        cwd=ROOT).returncode == 0
    check("source_baseline", branch == "beta2/12-volume-long-press-skip"
          and main_head == EXPECTED_MAIN and sub_head == EXPECTED_SUBMODULE
          and ancestor,
          {"branch": branch, "main": main_head, "submodule": sub_head,
           "main_is_ancestor": ancestor})

    focused_outputs = []
    focused_ok = True
    for script, token in (
        ("validate_beta2_p05_volume_longpress.py", "P05 offline gate: 6/6 passed"),
        ("validate_beta2_p12_explicit_volume_hold.py",
         "P12 explicit-volume gate: 7/7 passed"),
    ):
        result = subprocess.run(
            ["python3", str(ROOT / "00_tools" / script)], cwd=ROOT,
            text=True, capture_output=True)
        focused_outputs.append(result.stdout.strip() or result.stderr.strip())
        focused_ok &= result.returncode == 0 and token in result.stdout
    check("focused_awake_and_explicit_hold_gates", focused_ok, focused_outputs)

    check("accepted_inputs", digest_path(BASE) == EXPECTED_BASE
          and digest_path(FULL) == EXPECTED_RESOURCES,
          {"base": digest_path(BASE), "resources": digest_path(FULL)})
    monitor = MONITOR.read_bytes()
    monitor_tokens = (
        b"/dev/input/event0", b"mtk-kpd",
        b"org.rockbox/.Y2SleepVolumeHoldReceiver",
        b"/storage/sdcard0/y2_p12_volume_hold_v5.log",
        b"VolumeHold:explicit signal complete",
    )
    arm_monitor = (len(monitor) > 20 and monitor[:4] == b"\x7fELF"
                   and struct.unpack_from("<H", monitor, 18)[0] == 40)
    check("arm_monitor_explicit_transport", arm_monitor
          and all(token in monitor for token in monitor_tokens),
          {"sha256": digest(monitor), "bytes": len(monitor)})

    with zipfile.ZipFile(APK) as archive:
        apk_crc = archive.testzip()
        dex = archive.read("classes.dex")
        embedded_full = archive.read("lib/armeabi/libmisc.so")
        apk_native = archive.read("lib/armeabi/librockbox.so")
    native_temp = WORK / f".{STEM}-apk-librockbox.so"
    native_temp.write_bytes(apk_native)
    try:
        apk_symbols = dynamic_symbols(native_temp)
    finally:
        native_temp.unlink(missing_ok=True)
    dex_tokens = (
        b"beta2-p12-volume-longpress-v5",
        b"Y2SleepVolumeHoldReceiver",
        b"SleepVolumeLongPress:explicit raw-hold dispatch",
        b"Rockbox:Y2SleepVolumeHold",
    )
    check("apk_identity_resources_receiver_and_jni", apk_crc is None
          and embedded_full == FULL.read_bytes()
          and all(token in dex for token in dex_tokens)
          and all(symbol in apk_symbols for symbol in JNI),
          {"apk_sha256": digest_path(APK), "native_sha256": digest(apk_native),
           "crc": apk_crc, "jni": list(JNI)})

    with zipfile.ZipFile(BASE) as archive:
        base_members = {name: archive.read(name) for name in FIRMWARE}
        base_names = set(archive.namelist())
    with zipfile.ZipFile(PACKAGE) as archive:
        package_crc = archive.testzip()
        members = {name: archive.read(name) for name in FIRMWARE}
        names = set(archive.namelist())
        manifest = json.loads(archive.read(f"{STEM}-test.json"))
    changed = [name for name in FIRMWARE if members[name] != base_members[name]]
    expected_extra = {
        f"{STEM}-test.json",
        "BETA2-P12-VOLUME-LONGPRESS-V5-READ-ME-FIRST.txt",
    }
    check("package_scope_and_manifest", package_crc is None
          and changed == ["system.img"] and names == base_names | expected_extra
          and manifest["priority"] == "P12"
          and manifest["iteration"] == "v5-explicit-screen-off-hold-on-passed-p11"
          and manifest["rockbox_submodule_commit"] == EXPECTED_SUBMODULE
          and manifest["base"]["sha256"] == EXPECTED_BASE,
          {"crc": package_crc, "changed": changed,
           "package_sha256": digest_path(PACKAGE)})
    check("manifest_image_hashes", all(
        manifest["image_sha256"][name] == digest(members[name])
        for name in FIRMWARE), "all firmware hashes match")

    with tempfile.TemporaryDirectory(prefix="p12-v5-") as temp_name:
        temp = Path(temp_name)
        sparse = temp / "system.img"
        raw = temp / "system.raw.img"
        sparse.write_bytes(members["system.img"])
        simg2img = tool("simg2img", "/opt/homebrew/bin/simg2img")
        debugfs = tool("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
        e2fsck = tool("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
        subprocess.run([simg2img, str(sparse), str(raw)], check=True,
                       text=True, capture_output=True)

        def dump(target: str, name: str) -> tuple[Path, str, str]:
            output = temp / name
            subprocess.run([debugfs, "-R", f"dump {target} {output}", str(raw)],
                           check=True, text=True, capture_output=True)
            stat = subprocess.run([debugfs, "-R", f"stat {target}", str(raw)],
                                  check=True, text=True, capture_output=True).stdout
            xattr = subprocess.run([debugfs, "-R", f"ea_list {target}", str(raw)],
                                   check=True, text=True, capture_output=True).stdout
            return output, stat, xattr

        system_apk, apk_stat, apk_xattr = dump("/app/Rockbox.apk", "Rockbox.apk")
        system_native, native_stat, native_xattr = dump(
            "/lib/librockbox.so", "librockbox.so")
        system_monitor, monitor_stat, monitor_xattr = dump(
            "/bin/y2_volume_hold", "y2_volume_hold")
        broker, _, _ = dump("/etc/y2_boot_route_broker.sh", "broker.sh")
        broker_text = broker.read_text(encoding="utf-8")
        system_symbols = dynamic_symbols(system_native)
        check("system_payload_readback", system_apk.read_bytes() == APK.read_bytes()
              and system_monitor.read_bytes() == monitor
              and 'VOLUME_HOLD_MONITOR="/system/bin/y2_volume_hold"' in broker_text,
              {"apk": digest_path(system_apk),
               "monitor": digest_path(system_monitor)})
        check("apk_system_native_library_lock",
              system_native.read_bytes() == apk_native
              and all(symbol in system_symbols for symbol in JNI)
              and manifest["system"]["system_librockbox_sha256"] == digest(apk_native)
              and manifest["system"]["apk_librockbox_sha256"] == digest(apk_native),
              {"system_native": digest_path(system_native),
               "apk_native": digest(apk_native)})
        fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                              capture_output=True)
        sparse_result = subprocess.run([
            "python3", str(ROOT / "00_tools/y2_sparse_compat.py"), str(sparse),
        ], check=True, text=True, capture_output=True)
        sparse_report = json.loads(sparse_result.stdout)
        metadata_ok = (
            "Mode:  0644" in apk_stat
            and "Mode:  0644" in native_stat and "system_file:s0" in native_xattr
            and "Mode:  0755" in monitor_stat and "toolbox_exec:s0" in monitor_xattr
            and fsck.returncode in (0, 1)
            and sparse_report.get("has_fill_chunks") is False
        )
        check("system_metadata_fsck_and_sparse", metadata_ok,
              {"fsck": fsck.returncode,
               "has_fill_chunks": sparse_report.get("has_fill_chunks")})

    recorded = WORK / f"{STEM}-test.zip.sha256.txt"
    expected_record = f"{digest_path(PACKAGE)} *{PACKAGE.name}"
    check("recorded_package_hash", recorded.is_file()
          and recorded.read_text(encoding="ascii").strip() == expected_record,
          recorded.read_text(encoding="ascii").strip())

    passed = sum(bool(item["passed"]) for item in checks)
    report = {
        "candidate": STEM,
        "status": "ready-for-physical-test" if passed == len(checks) else "fail",
        "passed": passed, "total": len(checks),
        "all_passed": passed == len(checks),
        "package_sha256": digest_path(PACKAGE),
        "apk_sha256": digest_path(APK),
        "apk_system_native_sha256": digest(apk_native),
        "monitor_sha256": digest_path(MONITOR),
        "resources_sha256": digest_path(FULL),
        "physical_execution_started": False,
        "device_accessed": False,
        "checks": checks,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "status", "passed", "total", "package_sha256", "apk_sha256",
        "apk_system_native_sha256", "monitor_sha256", "resources_sha256",
        "physical_execution_started",
        "device_accessed")}, indent=2))
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
