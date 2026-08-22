#!/usr/bin/env python3
"""Build P12 V3 with the raw-key hold monitor on the exact accepted P11 base."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V2_PATH = ROOT / "00_tools/build_y2_beta2_p12_volume_longpress_v2.py"
SPEC = importlib.util.spec_from_file_location("p12_v2_builder", V2_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("cannot load P12 V2 builder")
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)

WORK = ROOT / "build-intermediates"
VERSION = "beta2-p12-volume-longpress-v3"
STEM = f"{VERSION}-p11-base"
APK_DIR = WORK / f"rockbox-android-y2-{VERSION}"
MONITOR = APK_DIR / "y2_volume_hold"
OUT_DIR = WORK / f"{VERSION}-system"
OUT = WORK / f"{STEM}-test.zip"
REPORT = WORK / f"{STEM}-build.json"
OUT_SHA = WORK / f"{STEM}-test.zip.sha256.txt"
SUBMODULE_COMMIT = "eb62b6d65edcbffd2e4d07117ab53e265198206d"

BASE.APK_DIR = APK_DIR
BASE.APK = APK_DIR / f"rockbox-y2-{VERSION}.apk"
BASE.FULL = APK_DIR / f"rockbox-y2-{VERSION}-full.zip"
BASE.OUT_DIR = OUT_DIR
BASE.STEM = STEM
BASE.OUT = OUT
BASE.OUT_SHA = OUT_SHA
BASE.REPORT = REPORT
BASE.EXPECTED_SUBMODULE = SUBMODULE_COMMIT


def mutate(debugfs: str, raw: Path, request: str, environment: dict[str, str]) -> None:
    subprocess.run(
        [debugfs, "-w", "-R", request, str(raw)], check=True,
        text=True, capture_output=True, cwd=OUT_DIR, env=environment)


def build_system(base_sparse: bytes) -> dict[str, object]:
    report = ORIGINAL_BUILD_SYSTEM(base_sparse)
    raw = OUT_DIR / "system.raw.img"
    sparse_fill = OUT_DIR / "system.fill.img"
    sparse = OUT_DIR / "system.img"
    broker = OUT_DIR / "y2_boot_route_broker.sh"
    dumped_broker = OUT_DIR / "broker.base.sh"
    monitor_copy = OUT_DIR / "y2_volume_hold"
    system_context = OUT_DIR / "system-file.selinux"
    toolbox_context = OUT_DIR / "toolbox-exec.selinux"
    debugfs = BASE.command_path(
        "debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = BASE.command_path(
        "e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    img2simg = BASE.command_path("img2simg", "/opt/homebrew/bin/img2simg")
    environment = dict(os.environ, E2FSPROGS_FAKE_TIME=BASE.FS_TIMESTAMP)

    if not MONITOR.is_file() or MONITOR.read_bytes()[:4] != b"\x7fELF":
        raise RuntimeError("compiled P12 V3 ARM monitor is missing")
    subprocess.run(
        [debugfs, "-R", f"dump /etc/y2_boot_route_broker.sh {dumped_broker.name}",
         str(raw)], check=True, text=True, capture_output=True, cwd=OUT_DIR)
    broker_text = dumped_broker.read_text(encoding="utf-8")
    build_anchor = 'BUILD="y2-beta2-time-date-v1-verified-clock-broker"'
    variable_anchor = 'CLOCK_SETTER="/system/bin/y2_clock_set"\n'
    ready_anchor = '        setprop "$READINESS_PROPERTY" "$EXPECTED_BOOT_ID"\n'
    if broker_text.count(build_anchor) != 1 \
            or broker_text.count(variable_anchor) != 1 \
            or broker_text.count(ready_anchor) != 1:
        raise RuntimeError("accepted broker anchors drifted")
    broker_text = broker_text.replace(
        build_anchor, 'BUILD="y2-beta2-p12-volume-hold-v3-broker"', 1)
    broker_text = broker_text.replace(
        variable_anchor,
        variable_anchor + 'VOLUME_HOLD_MONITOR="/system/bin/y2_volume_hold"\n', 1)
    launch = (
        '        if [ "$ROUTE" = "rockbox" ] && '
        '[ -x "$VOLUME_HOLD_MONITOR" ]; then\n'
        '            VOLUME_HOLD_OUTPUT=$("$VOLUME_HOLD_MONITOR" '
        '"$EXPECTED_BOOT_ID" "$LOG" 2>&1)\n'
        '            VOLUME_HOLD_EXIT=$?\n'
        '            log_event "volume_hold=launch exit=$VOLUME_HOLD_EXIT '
        'output=$VOLUME_HOLD_OUTPUT"\n'
        '        else\n'
        '            log_event "volume_hold=inactive route=$ROUTE"\n'
        '        fi\n'
    )
    broker_text = broker_text.replace(ready_anchor, launch + ready_anchor, 1)
    broker.write_text(broker_text, encoding="utf-8", newline="\n")
    shutil.copyfile(MONITOR, monitor_copy)
    system_context.write_bytes(b"u:object_r:system_file:s0\0")
    toolbox_context.write_bytes(b"u:object_r:toolbox_exec:s0\0")

    for request in (
        "rm /etc/y2_boot_route_broker.sh",
        f"write {broker.name} /etc/y2_boot_route_broker.sh",
        "sif /etc/y2_boot_route_broker.sh mode 0100644",
        f"ea_set -f {system_context.name} /etc/y2_boot_route_broker.sh security.selinux",
        f"write {monitor_copy.name} /bin/y2_volume_hold",
        "sif /bin/y2_volume_hold mode 0100755",
        f"ea_set -f {toolbox_context.name} /bin/y2_volume_hold security.selinux",
    ):
        mutate(debugfs, raw, request, environment)

    for target, source, dumped_name, expected_mode, context in (
        ("/etc/y2_boot_route_broker.sh", broker, "broker.dump.sh", "0644", "system_file:s0"),
        ("/bin/y2_volume_hold", monitor_copy, "y2_volume_hold.dump", "0755", "toolbox_exec:s0"),
    ):
        dumped = OUT_DIR / dumped_name
        subprocess.run(
            [debugfs, "-R", f"dump {target} {dumped.name}", str(raw)],
            check=True, text=True, capture_output=True, cwd=OUT_DIR)
        if dumped.read_bytes() != source.read_bytes():
            raise RuntimeError(f"P12 V3 readback differs: {target}")
        stat = subprocess.run(
            [debugfs, "-R", f"stat {target}", str(raw)], check=True,
            text=True, capture_output=True).stdout
        xattr = subprocess.run(
            [debugfs, "-R", f"ea_list {target}", str(raw)], check=True,
            text=True, capture_output=True).stdout
        if f"Mode:  {expected_mode}" not in stat or context not in xattr:
            raise RuntimeError(f"P12 V3 mode/context differs: {target}")

    fsck = subprocess.run([e2fsck, "-fn", str(raw)], text=True,
                          capture_output=True, env=environment)
    fsck_text = fsck.stdout + fsck.stderr
    (OUT_DIR / "e2fsck-v3.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or any(
            token in fsck_text.lower()
            for token in ("unexpected inconsistency", "corrupt", "error")):
        raise RuntimeError("P12 V3 filesystem validation failed")
    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True,
                   text=True, capture_output=True)
    rewrite = subprocess.run([
        "python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
        str(sparse_fill), "--rewrite-no-fill", str(sparse),
    ], check=True, text=True, capture_output=True)
    (OUT_DIR / "sparse-rewrite-v3.txt").write_text(
        rewrite.stdout, encoding="utf-8")
    report.update({
        "system_raw_sha256": BASE.sha256(raw),
        "system_sparse_sha256": BASE.sha256(sparse),
        "monitor_sha256": BASE.sha256(MONITOR),
        "broker_sha256": BASE.sha256(broker),
    })
    return report


def finalize_v3_metadata() -> None:
    manifest_name = f"{STEM}-test.json"
    old_readme = "BETA2-P12-VOLUME-LONGPRESS-V2-READ-ME-FIRST.txt"
    new_readme = "BETA2-P12-VOLUME-LONGPRESS-V3-READ-ME-FIRST.txt"
    with zipfile.ZipFile(OUT) as archive:
        members = {name: archive.read(name) for name in archive.namelist()}
    manifest = json.loads(members[manifest_name])
    manifest["iteration"] = "v3-raw-screen-off-hold-on-passed-p11"
    manifest["status"] = "physical-test candidate; not a Beta release"
    manifest["changes"] = [
        "accepted P11 runtime and resource archive retained",
        "awake P12 short and held behavior retained",
        "root monitor reads only mtk-kpd event0 without EVIOCGRAB",
        "650 ms raw down/up duration emits one boot-bound private signal",
        "Rockbox accepts only matching enabled screen-off holds",
        "initial Android volume step is restored before one Previous/Next",
        "Stock route does not start the monitor",
    ]
    manifest["system"]["monitor_sha256"] = BASE.sha256(MONITOR)
    manifest["physical_status"] = "not yet physically tested"
    members[manifest_name] = (json.dumps(manifest, indent=2) + "\n").encode()
    members.pop(old_readme, None)
    members[new_readme] = (
        "Y2 BETA v1.2.0 P12 - VOLUME LONG-PRESS TRACK SKIP V3\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA RELEASE.\n"
        "Only system.img differs from accepted P11. V3 adds a narrow raw-key "
        "hold monitor for screen-off input; the setting remains off by default.\n"
    ).encode()
    BASE.deterministic_zip(OUT, members)
    report = dict(manifest)
    report["package_sha256"] = BASE.sha256(OUT)
    report["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{BASE.sha256(OUT)} *{OUT.name}\n", encoding="ascii")


ORIGINAL_BUILD_SYSTEM = BASE.build_system
BASE.build_system = build_system


if __name__ == "__main__":
    BASE.main()
    finalize_v3_metadata()
    print(json.dumps({
        "zip": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": BASE.sha256(OUT),
        "apk_sha256": BASE.sha256(BASE.APK),
        "monitor_sha256": BASE.sha256(MONITOR),
        "device_action": "none",
    }, indent=2))
