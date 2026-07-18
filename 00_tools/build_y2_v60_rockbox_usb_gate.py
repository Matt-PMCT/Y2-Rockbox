#!/usr/bin/env python3
"""Build V60 as the V59 behavior promoted to a USB export/return gate."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v59 = load_module(
    "v59_builder_base",
    ROOT / "00_tools" / "build_y2_v59_boot_completion_bridge.py",
)
boot_tools = v59.boot_tools
FILES = v59.FILES
OFFICIAL = v59.OFFICIAL

V59_ZIP = ROOT / "12_build_outputs" / "y2-v59-boot-completion-bridge.zip"
V59_ZIP_SHA256 = "CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB"
V59_RECOVERY_SHA256 = "43BE4755D999A1F0F5AB98BB4A9B490261777121A39E2720A185E31906A2BC34"

OUT = ROOT / "12_build_outputs" / "y2-v60-rockbox-usb-gate"
ZIP = ROOT / "12_build_outputs" / "y2-v60-rockbox-usb-gate.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v60-rockbox-usb-gate.zip.sha256.txt"
REPORT_JSON = "y2-v60-rockbox-usb-gate.json"
REPORT_MD = "y2-v60-rockbox-usb-gate.md"
BUILD_TIMESTAMP_UTC = "2026-07-18T02:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 18, 2, 0, 0)
CPIO_MTIME = 1784358000
PARTITION_SIZE = 16 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def replace_identity(text: str) -> str:
    text = text.replace("y2-v59-boot-completion-bridge", "y2-v60-rockbox-usb-gate")
    text = text.replace("Y2_V59_DEBUG", "Y2_V60_DEBUG")
    text = text.replace("Y2 V59", "Y2 V60")
    text = text.replace('y2_v59_"$ROUTE', 'y2_v60_"$ROUTE')
    text = text.replace("y2_v59_", "y2_v60_")
    return text


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    if not data.endswith(b"\n"):
        data += b"\n"
    return data


def script_payloads() -> dict[str, bytes]:
    payloads = v59.script_payloads()
    return {
        name: script_bytes(replace_identity(data.decode("ascii")))
        for name, data in payloads.items()
    }


def verify_sources() -> None:
    if not V59_ZIP.is_file():
        raise FileNotFoundError(V59_ZIP)
    actual = sha256(V59_ZIP)
    if actual != V59_ZIP_SHA256:
        raise RuntimeError(f"V59 ZIP drifted: {actual} != {V59_ZIP_SHA256}")
    with zipfile.ZipFile(V59_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V59 base ZIP failed CRC verification")
        missing = [name for name in FILES if name not in archive.namelist()]
        if missing:
            raise RuntimeError("V59 base ZIP is missing: " + ", ".join(missing))
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V59_RECOVERY_SHA256:
        raise RuntimeError(
            f"V59 recovery drifted: {recovery_hash} != {V59_RECOVERY_SHA256}"
        )
    script_payloads()


def compose_from_v59() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V59_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V59_RECOVERY_SHA256:
        raise RuntimeError("Composed V59 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    parser = v59.v58.v57.v56.v55.v54.v53.v52.v40.v39_builder
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V59 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    v59_payloads = v59.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map:
            raise RuntimeError(f"V59 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        if before_script != v59_payloads[name]:
            raise RuntimeError(f"Embedded V59 script drifted: {name}")
        if before_script == after_script:
            raise RuntimeError(f"V60 script is unchanged from V59: {name}")
        entry_map[name]["data"] = after_script
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME
        changes[name] = {
            "before_sha256": sha256_bytes(before_script),
            "after_sha256": sha256_bytes(after_script),
            "size": len(after_script),
        }

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V60 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, payload in payloads.items():
        if final_entries[name]["data"] != payload:
            raise RuntimeError(f"V60 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V60 recovery kernel or MediaTek ramdisk label changed")

    return {
        "image": "recovery.img",
        "changed_cpio_entries": sorted(payloads),
        "mtk_label": label,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
        "partition_limit": PARTITION_SIZE,
        "scripts": changes,
    }


def write_reports(recovery_patch: dict[str, object]) -> dict[str, object]:
    with zipfile.ZipFile(V59_ZIP) as archive:
        v59_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v59_sha256": v59_hashes[name],
            "matches_v59": output_hash == v59_hashes[name],
        }

    manifest = {
        "build": "y2-v60-rockbox-usb-gate",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V59_ZIP.relative_to(ROOT)),
            "sha256": V59_ZIP_SHA256,
            "physical_result": (
                "V59 passed stock gate, Volume Down Rockbox boot, boot completion, "
                "sleep/wake, and three-second power menu; stock media/storage popups "
                "were observed but did not break Rockbox."
            ),
        },
        "purpose": (
            "Promote the passing V59 behavior to the next controlled boundary: one "
            "Rockbox USB export/return cycle with isolated V60 evidence."
        ),
        "behavior_delta": (
            "No intentional boot, HOME bridge, sleep, guard, route, LK, system, APK, "
            "native payload, USB guard, or normal-stock behavior change."
        ),
        "firmware_delta": (
            "Exact V59 except recovery.img. Inside recovery, only the route, guard, "
            "and early diagnostic scripts change identity/debug namespace from V59 "
            "to V60."
        ),
        "debug_namespace": {
            "internal": "/data/local/tmp/Y2_V60_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V60_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V60_DEBUG/<session>/",
            ],
            "root_latest": "y2_v60_<route>_latest.txt",
        },
        "next_physical_gate": [
            "Restore/pass official stock control first.",
            "Flash complete V60 ZIP using Download Only.",
            "Pass no-key stock gate.",
            "Cold boot Volume Down to Rockbox and confirm Rockbox returns after the stock bridge.",
            "Confirm one short sleep/wake cycle still works.",
            "Run exactly one Rockbox USB export/return cycle.",
            "Power off and preserve Y2_V60_DEBUG plus V60 root latest files before any retry.",
        ],
        "recovery_image": recovery_patch,
        "files": files,
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V60 Rockbox USB Gate",
                "",
                "V60 promotes the passing V59 behavior to the USB export/return gate.",
                "It is exact V59 firmware except `recovery.img`; inside recovery, only",
                "the route, guard, and early diagnostic scripts change their build",
                "identity and debug namespace from V59 to V60.",
                "",
                "Use only the complete ZIP with Download Only. Never use Format All.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted((*FILES, REPORT_JSON, REPORT_MD)):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (OUT / name).read_bytes())


def main() -> None:
    compose_from_v59()
    recovery_patch = patch_recovery()
    manifest = write_reports(recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash} *{ZIP.name}\n", encoding="ascii")
    print(
        json.dumps(
            {
                "zip": str(ZIP),
                "size": ZIP.stat().st_size,
                "sha256": zip_hash,
                "recovery": recovery_patch,
                "changed_firmware_members": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_v59"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
