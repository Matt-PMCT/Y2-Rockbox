#!/usr/bin/env python3
"""Build the isolated Beta V2 + Stock 3.2.0 baseline physical candidate.

Stage 1 deliberately retains the exact accepted Beta V2 LK, boot, recovery,
logo, Rockbox APK, native core and boot broker.  Only the Android system
foundation changes from Stock 3.1.7 to official FM Stock 3.2.0.  Rockbox FM
integration is absent until this baseline passes physically.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
BASE_PATH = ROOT / "00_tools/build_y2_beta_v25_fm_stock_v1.py"
SPEC = importlib.util.spec_from_file_location("v25_stage1_base", BASE_PATH)
BASE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(BASE)

BUILD_ID = "beta-v2.5-stock-3.2.0-baseline-v2"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
FM_RAW = BASE.FM_RAW
FM_RAW_SHA256 = BASE.FM_RAW_SHA256
OFFICIAL_ARCHIVE = BASE.OFFICIAL_ARCHIVE
OFFICIAL_ARCHIVE_SHA256 = BASE.OFFICIAL_ARCHIVE_SHA256
BETA_V2 = BASE.BETA_V2
BETA_V2_SHA256 = BASE.BETA_V2_SHA256
BETA_V2_RAW = BASE.BETA_V2_RAW
BETA_V2_RAW_SHA256 = BASE.BETA_V2_RAW_SHA256
SUBMODULE = ROOT / "11_rockbox_android/rockbox-y1"
EXPECTED_ROCKBOX = "5073cc9d380f8d01016ace6dceea89e0684038c1"
ACCEPTED_APK_SHA256 = "b4a1f9d63436c716dfbb11338bfe427acbc4a4317afb7241c1f30dd0e3315b08"
SAFETY_GATE = ROOT / "00_project_docs/BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md"
SAFETY_GATE_COMMIT = "eb3af6da5f07e191971e7cd2e2046e0a205cebd5"
SAFETY_GATE_SHA256 = "70ae0ba0f62e603d4324d9df2a271b2baf9b4263e2c2411436c361bcf742963b"
WRITE_TARGETS = BASE.WRITE_TARGETS
PACKAGE_MEMBERS = BASE.PACKAGE_MEMBERS
SYSTEM_OVERLAY = BASE.SYSTEM_OVERLAY
FS_TIMESTAMP = BASE.FS_TIMESTAMP


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def data_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=True, text=True,
        capture_output=True,
    ).stdout.strip()


def require(path: Path, expected: str, label: str) -> None:
    if not path.is_file() or file_hash(path) != expected.lower():
        raise RuntimeError(f"missing or drifted {label}: {path}")


def build_system() -> tuple[bytes, dict[str, object]]:
    system_dir = WORK / "system"
    payload_dir = system_dir / "payloads"
    system_dir.mkdir(parents=True)
    payload_dir.mkdir()
    raw = system_dir / "system.raw.img"
    sparse_fill = system_dir / "system.fill.img"
    sparse = system_dir / "system.img"
    shutil.copyfile(FM_RAW, raw)
    debugfs = BASE.command("debugfs", "/opt/homebrew/opt/e2fsprogs/sbin/debugfs")
    e2fsck = BASE.command("e2fsck", "/opt/homebrew/opt/e2fsprogs/sbin/e2fsck")
    img2simg = BASE.command("img2simg", "/opt/homebrew/bin/img2simg")
    context = payload_dir / "system-file.selinux"
    context.write_bytes(b"u:object_r:system_file:s0\0")
    overlay_hashes: dict[str, str] = {}
    for index, target in enumerate(SYSTEM_OVERLAY):
        payload = payload_dir / f"accepted-{index:02d}-{Path(target).name}"
        BASE.run_debugfs(debugfs, BETA_V2_RAW, f"dump {target} {payload.name}",
                         payload_dir)
        BASE.run_debugfs(debugfs, raw, f"rm {target}", system_dir, True)
        BASE.run_debugfs(debugfs, raw, f"write payloads/{payload.name} {target}",
                         system_dir, True)
        mode = "0100755" if target.startswith("/bin/") else "0100644"
        BASE.run_debugfs(debugfs, raw, f"sif {target} mode {mode}", system_dir, True)
        BASE.run_debugfs(
            debugfs, raw,
            f"ea_set -f payloads/{context.name} {target} security.selinux",
            system_dir, True,
        )
        readback = payload_dir / f"readback-{index:02d}-{Path(target).name}"
        BASE.run_debugfs(debugfs, raw, f"dump {target} payloads/{readback.name}",
                         system_dir)
        if readback.read_bytes() != payload.read_bytes():
            raise RuntimeError(f"system overlay readback mismatch: {target}")
        overlay_hashes[target] = file_hash(readback)
    apk = payload_dir / "accepted-Rockbox.apk"
    BASE.run_debugfs(debugfs, raw, "dump /app/Rockbox.apk payloads/accepted-Rockbox.apk",
                     system_dir)
    if file_hash(apk) != ACCEPTED_APK_SHA256:
        raise RuntimeError("accepted Beta V2 Rockbox APK drifted")
    with zipfile.ZipFile(apk) as archive:
        dex = archive.read("classes.dex")
    # The accepted Beta V2 APK already contains the old, deferred
    # FMMainActivity probe string.  Stage 1 must exclude only the new V2.5
    # broker/mailbox integration while otherwise remaining byte-identical to
    # the accepted APK.
    for token in (b"FMRadioBroker", b"fm_request", b"com.mediatek.fm.STOP_FM"):
        if token in dex:
            raise RuntimeError(f"new Stage 2 FM token entered Stage 1 APK: {token!r}")
    fsck = subprocess.run(
        [e2fsck, "-fn", str(raw)], text=True, capture_output=True,
        env=dict(os.environ, E2FSPROGS_FAKE_TIME=FS_TIMESTAMP),
    )
    fsck_text = fsck.stdout + fsck.stderr
    (system_dir / "e2fsck.txt").write_text(fsck_text, encoding="utf-8")
    if fsck.returncode not in (0, 1) or "Pass 5" not in fsck_text:
        raise RuntimeError("Stage 1 filesystem validation failed")
    subprocess.run([img2simg, str(raw), str(sparse_fill)], check=True)
    subprocess.run(
        ["python3", str(ROOT / "00_tools/y2_sparse_compat.py"),
         str(sparse_fill), "--rewrite-no-fill", str(sparse)],
        check=True, capture_output=True, text=True,
    )
    return sparse.read_bytes(), {
        "base": "official FM Stock 3.2.0 raw system",
        "raw_sha256": file_hash(raw),
        "raw_bytes": raw.stat().st_size,
        "sparse_sha256": file_hash(sparse),
        "overlay_paths": list(SYSTEM_OVERLAY),
        "overlay_hashes": overlay_hashes,
        "rockbox_apk_sha256": file_hash(apk),
        "rockbox_fm_integration": False,
        "sd_boot_logging": "unchanged accepted Beta V2 /storage/sdcard0|1 exporter",
        "fsck": "all five phases passed read-only",
    }


def main() -> None:
    for path, digest, label in (
        (OFFICIAL_ARCHIVE, OFFICIAL_ARCHIVE_SHA256, "official Stock 3.2.0 archive"),
        (FM_RAW, FM_RAW_SHA256, "official Stock 3.2.0 raw system"),
        (BETA_V2, BETA_V2_SHA256, "accepted Beta V2 update package"),
        (BETA_V2_RAW, BETA_V2_RAW_SHA256, "accepted Beta V2 raw system"),
        (SAFETY_GATE, SAFETY_GATE_SHA256, "mandatory updater safety gate"),
    ):
        require(path, digest, label)
    if git("rev-parse", "HEAD", cwd=SUBMODULE) != EXPECTED_ROCKBOX:
        raise RuntimeError("Stage 1 must use the exact accepted Beta V2 Rockbox source")
    subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor",
                    "main", "HEAD"], check=True)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(BETA_V2) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("accepted Beta V2 ZIP CRC failed")
        beta = {name: archive.read(name) for name in archive.namelist()}
    system, system_report = build_system()
    payloads = {
        "MT6582_Android_scatter.txt": BASE.five_target_scatter(
            beta["MT6582_Android_scatter.txt"]),
        "lk.bin": beta["lk.bin"],
        "boot.img": beta["boot.img"],
        "recovery.img": beta["recovery.img"],
        "logo.bin": beta["logo.bin"],
        "system.img": system,
    }
    for name in ("lk.bin", "boot.img", "recovery.img", "logo.bin"):
        if payloads[name] != beta[name]:
            raise RuntimeError(f"accepted Beta V2 component drifted: {name}")
    manifest = {
        "schema": 2,
        "status": "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION",
        "product_identity": {"model": "Y2", "product": "Innioasis Y2",
                             "project": "eastaeon82_wet_kk", "soc": "MT6582"},
        "build_identity": {
            "build_id": BUILD_ID,
            "parent_commit": git("rev-parse", "HEAD"),
            "main_commit": git("rev-parse", "main"),
            "rockbox_commit": EXPECTED_ROCKBOX,
            "stage": "1-stock-3.2.0-baseline-no-rockbox-fm",
        },
        "safety_gate_acknowledgement": {
            "document": "00_project_docs/BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md",
            "commit": SAFETY_GATE_COMMIT,
            "sha256": SAFETY_GATE_SHA256,
            "installation_class": "Class A state-preserving Rockbox update",
            "runtime_approval": "pending",
            "package_approval": "pending",
            "installer_approval": "development guarded writer only; public paths blocked",
        },
        "source": {
            "accepted_beta_v2_update_only_sha256": BETA_V2_SHA256.lower(),
            "accepted_beta_v2_raw_system_sha256": BETA_V2_RAW_SHA256.lower(),
            "official_stock_3.2.0_archive_sha256": OFFICIAL_ARCHIVE_SHA256.lower(),
            "official_stock_3.2.0_raw_system_sha256": FM_RAW_SHA256.lower(),
        },
        "enabled_partitions": list(WRITE_TARGETS),
        "files": {name: {"size": len(data), "sha256": data_hash(data)}
                  for name, data in payloads.items()},
        "isolation_contract": {
            "exact_accepted_beta_v2_components": [
                "lk.bin", "boot.img", "recovery.img", "logo.bin",
                "Rockbox.apk", "librockbox.so", "boot broker and boot animation",
            ],
            "changed_foundation": "ANDROID filesystem rebased onto official Stock 3.2.0",
            "rockbox_fm_state": (
                "exact accepted Beta V2 APK, including its dormant legacy probe; "
                "no new V2.5 FM broker or mailbox integration"
            ),
            "future_stage_2_fm_work": "blocked until this baseline physically passes",
            "sd_logging": "accepted Beta V2 exporter; insert SD before cold boot",
        },
        "image_contract": {
            "system_format": "Android sparse without FILL chunks",
            "system_sparse_sha256": data_hash(system),
            "system_decoded_sha256": system_report["raw_sha256"],
            "system_decoded_size": system_report["raw_bytes"],
        },
        "preserved_targets": [
            "PRELOADER", "MBR", "EBR1", "SEC_RO", "EBR2", "CACHE", "USRDATA",
        ],
        "whole_user_erase": False,
        "format_all": False,
        "automatic_retry": False,
        "physical_status": "not tested",
        "publication_authorized": False,
        "system": system_report,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    payloads["UPDATE-MANIFEST.json"] = manifest_bytes
    payloads["SHA256SUMS.txt"] = "".join(
        f"{data_hash(payloads[name])}  {name}\n" for name in sorted(PACKAGE_MEMBERS)
    ).encode("ascii")
    if OUT.exists():
        OUT.unlink()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt"):
            archive.writestr(BASE.zip_info(name), payloads[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("Stage 1 candidate CRC failed")
    package_hash = file_hash(OUT)
    MANIFEST.write_bytes(manifest_bytes)
    with zipfile.ZipFile(OUT) as archive:
        members = [
            {"name": info.filename, "size": info.file_size,
             "sha256": data_hash(archive.read(info))}
            for info in archive.infolist()
        ]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": package_hash, "member_count": len(members)},
        "members": members,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY",
        "package": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": package_hash,
        "raw_system_sha256": system_report["raw_sha256"],
        "manifest": str(MANIFEST), "writer_manifest": str(WRITER_MANIFEST),
        "write_targets": list(WRITE_TARGETS), "device_accessed": False,
        "physical_tested": False, "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
