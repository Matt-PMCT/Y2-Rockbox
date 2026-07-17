#!/usr/bin/env python3
"""Build V55 as a recovery-only native-readiness correction over exact V54."""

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


v54 = load_module(
    "v54_builder_base", ROOT / "00_tools" / "build_y2_v54_prehome_route.py"
)
boot_tools = v54.boot_tools
OFFICIAL = v54.OFFICIAL
FILES = v54.FILES

V54_ZIP = ROOT / "12_build_outputs" / "y2-v54-prehome-route.zip"
V54_ZIP_SHA256 = "3315591077496075BE65C60428953D2235A978C8CA0787EA93D7853FE27A26FF"
V54_RECOVERY_SHA256 = "6E0AFA719EE0E9FBBBE720C31211DC130A23B193F3CB85E890D74FC318ECA3BB"

ROUTE_PATH = "sbin/y2v36route.sh"
ROUTE_SOURCE = ROOT / "00_tools" / "y2v55route.sh"

OUT = ROOT / "12_build_outputs" / "y2-v55-native-readiness-route"
ZIP = ROOT / "12_build_outputs" / "y2-v55-native-readiness-route.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v55-native-readiness-route.zip.sha256.txt"
REPORT_JSON = "y2-v55-native-readiness-route.json"
REPORT_MD = "y2-v55-native-readiness-route.md"
BUILD_TIMESTAMP_UTC = "2026-07-17T07:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 17, 7, 30, 0)
CPIO_MTIME = 1784295000
PARTITION_SIZE = 16 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def script_bytes(path: Path) -> bytes:
    data = path.read_text(encoding="ascii").replace("\r\n", "\n").encode("ascii")
    if not data.endswith(b"\n"):
        data += b"\n"
    return data


def verify_sources() -> None:
    missing = [str(path) for path in (V54_ZIP, ROUTE_SOURCE) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V55 inputs: " + ", ".join(missing))
    actual_v54 = sha256(V54_ZIP)
    if actual_v54 != V54_ZIP_SHA256:
        raise RuntimeError(
            f"V54 ZIP drifted: {actual_v54} != {V54_ZIP_SHA256}"
        )
    with zipfile.ZipFile(V54_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V54 base ZIP failed CRC verification")
        missing_members = [name for name in FILES if name not in archive.namelist()]
        if missing_members:
            raise RuntimeError(
                "V54 base ZIP is missing firmware members: "
                + ", ".join(missing_members)
            )
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V54_RECOVERY_SHA256:
        raise RuntimeError(
            f"V54 recovery drifted: {recovery_hash} != {V54_RECOVERY_SHA256}"
        )


def compose_from_v54() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V54_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def patch_recovery() -> dict:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V54_RECOVERY_SHA256:
        raise RuntimeError("Composed V54 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = v54.v53.v52.v40.v39_builder.parse_mtk_ramdisk(
        parts["ramdisk"]
    )
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V54 recovery CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}
    if ROUTE_PATH not in entry_map:
        raise RuntimeError(f"V54 recovery is missing {ROUTE_PATH}")

    before_route = entry_map[ROUTE_PATH]["data"]
    after_route = script_bytes(ROUTE_SOURCE)
    if before_route == after_route:
        raise RuntimeError("V55 route source is unchanged from V54")
    entry_map[ROUTE_PATH]["data"] = after_route
    entry_map[ROUTE_PATH]["mode"] = 0o100750
    entry_map[ROUTE_PATH]["mtime"] = CPIO_MTIME

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V55 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = v54.v53.v52.v40.v39_builder.parse_mtk_ramdisk(
        final_parts["ramdisk"]
    )
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if final_entries[ROUTE_PATH]["data"] != after_route:
        raise RuntimeError("V55 route script did not verify after repack")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V55 recovery kernel or MediaTek ramdisk label changed")

    return {
        "image": "recovery.img",
        "changed_cpio_entries": [ROUTE_PATH],
        "mtk_label": label,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "before_route_sha256": sha256_bytes(before_route),
        "after_route_sha256": sha256_bytes(after_route),
        "kernel_unchanged": True,
        "size": len(after),
    }


def write_reports(recovery_patch: dict) -> dict:
    with zipfile.ZipFile(V54_ZIP) as archive:
        v54_hashes = {
            name: sha256_bytes(archive.read(name))
            for name in FILES
        }
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v54_sha256": v54_hashes[name],
            "matches_v54": output_hash == v54_hashes[name],
        }

    manifest = {
        "build": "y2-v55-native-readiness-route",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "physical_basis": {
            "v54_stock_gate": "passed in full",
            "v54_rockbox_ramdisk_selection": "proved twice by SD early sessions",
            "v54_dispatch": (
                "failed before FIRMWARE_ROUTE because early pm clients repeatedly "
                "failed JNI_CreateJavaVM"
            ),
            "v54_guard": "failed safe without stock cleanup",
            "v54_sd_evidence": (
                "94 files copied and compared; all 94 SHA-256 hashes matched"
            ),
        },
        "correction": (
            "Replace only the Rockbox recovery ramdisk route script. Wait for native "
            "package and activity Binder services, the registered firmware-route "
            "receiver, and mounted /storage/sdcard0 before broadcasting. After the "
            "receiver is visible, poll /proc/mounts without a one-second sleep so the "
            "route can win the measured sub-second storage-to-HOME window. Preserve "
            "readiness and broadcast results immediately under Y2_V55_DEBUG."
        ),
        "unchanged": (
            "All V54 firmware members except recovery.img; within recovery.img, the "
            "kernel, MediaTek ramdisk label, init configuration, foreground guard, "
            "early logger, USB guard, and every CPIO entry except sbin/y2v36route.sh."
        ),
        "diagnostics": {
            "v55_internal": "/data/local/tmp/Y2_V55_DEBUG/<session>/",
            "v55_shared": [
                "/storage/sdcard0/Y2_V55_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V55_DEBUG/<session>/",
            ],
            "inherited_v54": (
                "V54 early and guard logs remain active and are copied into the "
                "V55 route session when present"
            ),
        },
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "Restore/pass official stock, flash the complete V55 ZIP, pass the full "
            "no-key stock gate, then perform one no-USB Volume Down boot. Stop at the "
            "first stock UI, popup, loop, or instability and preserve V55/V54 SD logs."
        ),
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V55 Native-Readiness Rockbox Route",
                "",
                "V55 is exact V54 except for the route script inside recovery.img.",
                "It replaces the failed early Java pm readiness probe with native",
                "package/activity Binder checks plus mounted Rockbox storage, then",
                "records and sends the fixed firmware-route broadcast.",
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
    compose_from_v54()
    recovery_patch = patch_recovery()
    manifest = write_reports(recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(OUT.relative_to(ROOT)),
                "zip": str(ZIP.relative_to(ROOT)),
                "zip_sha256": zip_hash,
                "changed_firmware_files_vs_v54": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_v54"]
                ],
                "recovery_sha256": sha256(OUT / "recovery.img"),
                "route_script_sha256": sha256_bytes(script_bytes(ROUTE_SOURCE)),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
