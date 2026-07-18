#!/usr/bin/env python3
"""Build V62 as the proven V61 behavior promoted to a USB theme round trip."""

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


v61 = load_module(
    "v61_builder_base",
    ROOT / "00_tools" / "build_y2_v61_usb_activity_handoff.py",
)
boot_tools = v61.boot_tools
FILES = v61.FILES
OFFICIAL = v61.OFFICIAL

V61_ZIP = ROOT / "12_build_outputs" / "y2-v61-usb-activity-handoff.zip"
V61_ZIP_SHA256 = "226F8CBAA1D0999502E4EA78B096350F34F50F343AB8A6A5A5B66DE57848C9BA"
V61_RECOVERY_SHA256 = "2009CC9518FA3574F2F55BDBC4F3565A6687EF77AA4312EB224E9520C731FA0B"

OUT = ROOT / "12_build_outputs" / "y2-v62-usb-theme-roundtrip"
ZIP = ROOT / "12_build_outputs" / "y2-v62-usb-theme-roundtrip.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v62-usb-theme-roundtrip.zip.sha256.txt"
REPORT_JSON = "y2-v62-usb-theme-roundtrip.json"
REPORT_MD = "y2-v62-usb-theme-roundtrip.md"
BUILD_TIMESTAMP_UTC = "2026-07-18T05:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 18, 5, 30, 0)
CPIO_MTIME = 1784367000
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
    text = text.replace(
        "y2-v61-usb-activity-handoff", "y2-v62-usb-theme-roundtrip"
    )
    text = text.replace("Y2_V61_DEBUG", "Y2_V62_DEBUG")
    text = text.replace("Y2 V61", "Y2 V62")
    text = text.replace('y2_v61_"$ROUTE', 'y2_v62_"$ROUTE')
    text = text.replace("y2_v61_", "y2_v62_")
    return text


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    if not data.endswith(b"\n"):
        data += b"\n"
    return data


def script_payloads() -> dict[str, bytes]:
    return {
        name: script_bytes(replace_identity(data.decode("ascii")))
        for name, data in v61.script_payloads().items()
    }


def verify_sources() -> None:
    if not V61_ZIP.is_file():
        raise FileNotFoundError(V61_ZIP)
    actual = sha256(V61_ZIP)
    if actual != V61_ZIP_SHA256:
        raise RuntimeError(f"V61 ZIP drifted: {actual} != {V61_ZIP_SHA256}")
    with zipfile.ZipFile(V61_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V61 base ZIP failed CRC verification")
        missing = [name for name in FILES if name not in archive.namelist()]
        if missing:
            raise RuntimeError("V61 base ZIP is missing: " + ", ".join(missing))
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V61_RECOVERY_SHA256:
        raise RuntimeError(
            f"V61 recovery drifted: {recovery_hash} != {V61_RECOVERY_SHA256}"
        )
    script_payloads()


def compose_from_v61() -> None:
    verify_sources()
    expected_parent = (ROOT / "12_build_outputs").resolve()
    if OUT.resolve().parent != expected_parent:
        raise RuntimeError(f"Refusing unsafe output path: {OUT}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V61_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def recovery_parser():
    return (
        v61.v60.v59.v58.v57.v56.v55.v54.v53.v52.v40.v39_builder
    )


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V61_RECOVERY_SHA256:
        raise RuntimeError("Composed V61 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    parser = recovery_parser()
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V61 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    v61_payloads = v61.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map:
            raise RuntimeError(f"V61 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        if before_script != v61_payloads[name]:
            raise RuntimeError(f"Embedded V61 script drifted: {name}")
        if before_script == after_script:
            raise RuntimeError(f"V62 script is unchanged from V61: {name}")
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
        raise RuntimeError("V62 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, payload in payloads.items():
        if final_entries[name]["data"] != payload:
            raise RuntimeError(f"V62 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V62 recovery kernel or MediaTek ramdisk label changed")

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
    with zipfile.ZipFile(V61_ZIP) as archive:
        v61_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v61_sha256": v61_hashes[name],
            "matches_v61": output_hash == v61_hashes[name],
        }

    manifest = {
        "build": "y2-v62-usb-theme-roundtrip",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V61_ZIP.relative_to(ROOT)),
            "sha256": V61_ZIP_SHA256,
            "physical_result": (
                "V61 passed stock, Volume Down Rockbox, sleep/wake, the power menu, "
                "persistent UsbStorageActivity, dual-volume mass storage, remount, "
                "and automatic Rockbox return. Centre wake remained visibly delayed."
            ),
        },
        "purpose": (
            "Promote the proven V61 USB behavior to a controlled user-theme gate: "
            "copy one complete theme into internal .rockbox storage, safely return "
            "to Rockbox, load it, and prove persistence across a cold reboot."
        ),
        "behavior_delta": (
            "No intentional boot, route, HOME bridge, foreground guard, USB policy, "
            "storage receiver, power, wake, LK, system, APK, native payload, theme "
            "resource, or normal-stock behavior change."
        ),
        "firmware_delta": (
            "Exact V61 except recovery.img. Inside recovery, only the route, guard, "
            "and early diagnostic scripts change identity/debug namespace from V61 "
            "to V62."
        ),
        "debug_namespace": {
            "internal": "/data/local/tmp/Y2_V62_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V62_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V62_DEBUG/<session>/",
            ],
            "root_latest": "y2_v62_<route>_latest.txt",
        },
        "next_physical_gate": [
            "Restore/pass official stock control first.",
            "Flash complete V62 ZIP using Download Only.",
            "Pass no-key stock and cold Volume Down Rockbox gates.",
            "Connect USB and require UsbStorageActivity to remain visible.",
            "Enable USB storage once and identify the internal-storage volume.",
            "Merge one complete test theme .rockbox tree into internal .rockbox.",
            "Safely eject both volumes and turn USB storage off.",
            "Require Rockbox return, load the copied theme, and test basic navigation.",
            "Cold reboot Volume Down and require the selected theme to persist.",
            "Power off and preserve Y2_V62_DEBUG plus current root marker files.",
        ],
        "known_non_gates": [
            "Brief stock HOME exposure during boot completion remains expected.",
            "Brief stock MainActivity exposure after USB disconnect is deferred to V63.",
            "Centre wake latency correction is deferred to V65/V66.",
            "Upper-right startup surface residue is visual polish, not theme content.",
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
                "# Y2 V62 USB Theme Round Trip",
                "",
                "V62 promotes the physically passing V61 USB behavior to the",
                "user-installed theme gate. It is exact V61 firmware except",
                "`recovery.img`; inside recovery, only three diagnostic scripts",
                "change their build identity and debug namespace.",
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
    compose_from_v61()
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
                    if not item["matches_v61"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
