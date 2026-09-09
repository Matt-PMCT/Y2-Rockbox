#!/usr/bin/env python3
"""Build the Stock 3.2 broker-environment repair from frozen Stage 1 V3."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V3_PATH = ROOT / "00_tools/build_y2_beta_v25_stock_320_baseline_v3.py"
SPEC = importlib.util.spec_from_file_location("stage1_v3_frozen", V3_PATH)
V3 = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(V3)

BUILD_ID = "beta-v2.5-stock-3.2.0-baseline-v4"
V3_PACKAGE = V3.OUT
V3_PACKAGE_SHA256 = "38269ad1e8788c3223ffeec2c5375b092335a76cf5b89a5bc4fd6404d887cd36"
V3_SOURCE_COMMIT = "74ffcdb71f0145311e692d3347591a906a107368"
WORK = ROOT / f"build-intermediates/{BUILD_ID}"
OUT = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST.zip"
REPORT = WORK / "build-report.json"
MANIFEST = ROOT / f"config/y2-{BUILD_ID}-manifest.json"
WRITER_MANIFEST = ROOT / f"config/y2-{BUILD_ID}-writer-manifest.json"
GUARD_SCRIPT = V3.GUARD_SCRIPT
STOCK_320_BOOTCLASSPATH = (
    "/system/framework/core.jar:/system/framework/conscrypt.jar:"
    "/system/framework/okhttp.jar:/system/framework/core-junit.jar:"
    "/system/framework/bouncycastle.jar:/system/framework/ext.jar:"
    "/system/framework/framework.jar:/system/framework/framework2.jar:"
    "/system/framework/telephony-common.jar:/system/framework/voip-common.jar:"
    "/system/framework/mms-common.jar:/system/framework/android.policy.jar:"
    "/system/framework/services.jar:/system/framework/apache-xml.jar:"
    "/system/framework/webviewchromium.jar:/system/framework/mediatek-common.jar:"
    "/system/framework/mediatek-framework.jar:/system/framework/CustomProperties.jar:"
    "/system/framework/mediatek-telephony-common.jar:"
    "/system/framework/mediatek-tablet.jar"
)


def file_hash(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def data_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def repaired_guard() -> bytes:
    text = V3.GUARD_SOURCE.read_text("ascii")
    anchors = {
        'BUILD="y2-beta-v2.5-stock-3.2.0-stage1-v3-direct-title-ready"':
            'BUILD="y2-beta-v2.5-stock-3.2.0-stage1-v4-broker-classpath"',
        'SYSTEM_SHELL="${Y2_TEST_SYSTEM_SHELL:-/system/bin/sh}"\n':
            'SYSTEM_SHELL="${Y2_TEST_SYSTEM_SHELL:-/system/bin/sh}"\n'
            f'BROKER_BOOTCLASSPATH="${{Y2_TEST_BROKER_BOOTCLASSPATH:-{STOCK_320_BOOTCLASSPATH}}}"\n',
        'BROKER_OUTPUT=$("$SYSTEM_SHELL" "$BROKER_HELPER" ready \\\n':
            'BROKER_OUTPUT=$(BOOTCLASSPATH="$BROKER_BOOTCLASSPATH" '
            '"$SYSTEM_SHELL" "$BROKER_HELPER" ready \\\n',
        'BROKER_OUTPUT=$("$SYSTEM_SHELL" "$BROKER_HELPER" poll \\\n':
            'BROKER_OUTPUT=$(BOOTCLASSPATH="$BROKER_BOOTCLASSPATH" '
            '"$SYSTEM_SHELL" "$BROKER_HELPER" poll \\\n',
    }
    for old, new in anchors.items():
        if text.count(old) != 1:
            raise RuntimeError(f"V4 guard anchor drifted: {old!r}")
        text = text.replace(old, new, 1)
    return text.encode("ascii")


def main() -> None:
    if file_hash(V3_PACKAGE) != V3_PACKAGE_SHA256:
        raise RuntimeError("frozen physically exercised Stage 1 V3 package drifted")
    guard = repaired_guard()
    if b'BOOTCLASSPATH="$BROKER_BOOTCLASSPATH"' not in guard:
        raise RuntimeError("V4 broker environment repair is absent")
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    with zipfile.ZipFile(V3_PACKAGE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Stage 1 V3 package CRC failed")
        members = {name: archive.read(name) for name in archive.namelist()}
    original = dict(members)
    image_reports = {}
    for name in ("boot.img", "recovery.img"):
        members[name], image_reports[name] = V3.patch_image(name, members[name], guard)

    manifest = json.loads(members["UPDATE-MANIFEST.json"])
    manifest["status"] = "LOCAL PHYSICAL TEST ONLY - NOT FOR PUBLICATION"
    manifest["build_identity"].update({
        "build_id": BUILD_ID,
        "parent_commit": V3_SOURCE_COMMIT,
        "frozen_runtime_base_sha256": V3_PACKAGE_SHA256,
        "stage": "1-stock-3.2.0-broker-environment-repair-no-rockbox-fm",
    })
    manifest["physical_status"] = "V3 runtime passed except Boot Settings save readiness; V4 not tested"
    manifest["publication_authorized"] = False
    manifest["broker_environment_repair"] = {
        "cause": "init-owned broker lacked a usable Stock 3.2 Android BOOTCLASSPATH",
        "scope": "broker ready/poll child processes only",
        "bootclasspath": STOCK_320_BOOTCLASSPATH,
        "guard_sha256": data_hash(guard),
        "image_reports": image_reports,
    }
    manifest["isolation_contract"]["changed_from_stage1_v3"] = [
        "boot.img:sbin/y2v40routeguard.sh",
        "recovery.img:sbin/y2v40routeguard.sh",
    ]
    for name, data in members.items():
        if name in manifest.get("files", {}):
            manifest["files"][name] = {"size": len(data), "sha256": data_hash(data)}
    members["UPDATE-MANIFEST.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    members["SHA256SUMS.txt"] = "".join(
        f"{data_hash(members[name])}  {name}\n" for name in sorted(V3.V2.PACKAGE_MEMBERS)
    ).encode("ascii")

    changed = sorted(name for name in V3.V2.PACKAGE_MEMBERS
                     if members[name] != original[name])
    if changed != ["boot.img", "recovery.img"]:
        raise RuntimeError(f"unexpected V4 payload delta: {changed}")
    ordered = V3.V2.PACKAGE_MEMBERS + ("UPDATE-MANIFEST.json", "SHA256SUMS.txt")
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in ordered:
            archive.writestr(V3.V2.BASE.zip_info(name), members[name],
                             compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    if zipfile.ZipFile(OUT).testzip() is not None:
        raise RuntimeError("Stage 1 V4 package CRC failed")
    MANIFEST.write_bytes(members["UPDATE-MANIFEST.json"])
    with zipfile.ZipFile(OUT) as archive:
        inventory = [{"name": info.filename, "size": info.file_size,
                      "sha256": data_hash(archive.read(info))}
                     for info in archive.infolist()]
    WRITER_MANIFEST.write_text(json.dumps({
        "output": {"sha256": file_hash(OUT), "member_count": len(inventory)},
        "members": inventory,
    }, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = {
        "status": "BUILT_FOR_OFFLINE_VALIDATION_ONLY",
        "package": str(OUT), "bytes": OUT.stat().st_size,
        "sha256": file_hash(OUT), "base_package_sha256": V3_PACKAGE_SHA256,
        "writer_manifest": str(WRITER_MANIFEST),
        "writer_manifest_sha256": file_hash(WRITER_MANIFEST),
        "guard_sha256": data_hash(guard), "changed_payloads": changed,
        "device_accessed": False, "physical_tested": False,
        "publication_authorized": False,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
