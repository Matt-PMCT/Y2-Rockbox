#!/usr/bin/env python3
"""Build V56 as a recovery-only environment/counter correction over exact V55."""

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


v55 = load_module(
    "v55_builder_base",
    ROOT / "00_tools" / "build_y2_v55_native_readiness_route.py",
)
boot_tools = v55.boot_tools
FILES = v55.FILES
OFFICIAL = v55.OFFICIAL

V55_ZIP = ROOT / "12_build_outputs" / "y2-v55-native-readiness-route.zip"
V55_ZIP_SHA256 = "8B9F6CCA32820A4C402FEC990BC69E0CCA81EC4B43F9CB6F0DB5A54A916A555A"
V55_RECOVERY_SHA256 = "A2966475846EBCBCD97CAA9CB84CDB7134808D557B809A8F14AC59F8CB61B26C"

SCRIPT_INPUTS = {
    "sbin/y2v36route.sh": ROOT / "00_tools" / "y2v56route.sh",
    "sbin/y2v40routeguard.sh": ROOT / "00_tools" / "y2v56routeguard.sh",
    "sbin/y2v54earlydiag.sh": ROOT / "00_tools" / "y2v56earlydiag.sh",
}

OUT = ROOT / "12_build_outputs" / "y2-v56-bootclasspath-bounded-route"
ZIP = ROOT / "12_build_outputs" / "y2-v56-bootclasspath-bounded-route.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v56-bootclasspath-bounded-route.zip.sha256.txt"
REPORT_JSON = "y2-v56-bootclasspath-bounded-route.json"
REPORT_MD = "y2-v56-bootclasspath-bounded-route.md"
BUILD_TIMESTAMP_UTC = "2026-07-17T10:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 17, 10, 30, 0)
CPIO_MTIME = 1784303400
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
    expected = (V55_ZIP, *SCRIPT_INPUTS.values())
    missing = [str(path) for path in expected if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V56 inputs: " + ", ".join(missing))
    actual_v55 = sha256(V55_ZIP)
    if actual_v55 != V55_ZIP_SHA256:
        raise RuntimeError(f"V55 ZIP drifted: {actual_v55} != {V55_ZIP_SHA256}")
    with zipfile.ZipFile(V55_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V55 base ZIP failed CRC verification")
        missing_members = [name for name in FILES if name not in archive.namelist()]
        if missing_members:
            raise RuntimeError(
                "V55 base ZIP is missing firmware members: "
                + ", ".join(missing_members)
            )
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V55_RECOVERY_SHA256:
        raise RuntimeError(
            f"V55 recovery drifted: {recovery_hash} != {V55_RECOVERY_SHA256}"
        )


def compose_from_v55() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V55_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def patch_recovery() -> dict:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V55_RECOVERY_SHA256:
        raise RuntimeError("Composed V55 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = v55.v54.v53.v52.v40.v39_builder.parse_mtk_ramdisk(
        parts["ramdisk"]
    )
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V55 recovery CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}

    script_changes = {}
    for name, source in SCRIPT_INPUTS.items():
        if name not in entry_map:
            raise RuntimeError(f"V55 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        after_script = script_bytes(source)
        if before_script == after_script:
            raise RuntimeError(f"V56 script is unchanged from V55: {name}")
        entry_map[name]["data"] = after_script
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME
        script_changes[name] = {
            "source": str(source.relative_to(ROOT)).replace("\\", "/"),
            "before_sha256": sha256_bytes(before_script),
            "after_sha256": sha256_bytes(after_script),
            "size": len(after_script),
        }

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V56 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = (
        v55.v54.v53.v52.v40.v39_builder.parse_mtk_ramdisk(final_parts["ramdisk"])
    )
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, source in SCRIPT_INPUTS.items():
        if final_entries[name]["data"] != script_bytes(source):
            raise RuntimeError(f"V56 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V56 recovery kernel or MediaTek ramdisk label changed")

    return {
        "image": "recovery.img",
        "changed_cpio_entries": sorted(SCRIPT_INPUTS),
        "mtk_label": label,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
        "partition_limit": PARTITION_SIZE,
        "scripts": script_changes,
    }


def write_reports(recovery_patch: dict) -> dict:
    with zipfile.ZipFile(V55_ZIP) as archive:
        v55_hashes = {
            name: sha256_bytes(archive.read(name))
            for name in FILES
        }
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v55_sha256": v55_hashes[name],
            "matches_v55": output_hash == v55_hashes[name],
        }

    manifest = {
        "build": "y2-v56-bootclasspath-bounded-route",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "physical_basis": {
            "v55_stock_gate": "passed",
            "v55_lk_recovery_selection": "proved",
            "v55_native_readiness": (
                "package/activity Binder services, registered route receiver, and "
                "primary storage were all proved"
            ),
            "v55_dispatch_failure": (
                "72 am clients inherited only am.jar, reported a missing Android "
                "boot class path, and failed JNI_CreateJavaVM before Activity Manager"
            ),
            "v55_counter_failure": (
                "external expr blanked counters and converted five intended attempts "
                "into an unbounded retry loop"
            ),
            "v55_sd_evidence": (
                "132 files, 38,904,040 bytes, and 132/132 source-to-copy SHA-256 "
                "matches"
            ),
        },
        "correction": (
            "Replace three recovery scripts. The route and guard explicitly restore "
            "the exact recovery init.environ.rc BOOTCLASSPATH before any am client. "
            "Dispatch begins as soon as native Binder checks expose the registered "
            "receiver; RockboxActivity's existing bounded 20-second storage gate owns "
            "mount readiness. Two early attempts are bounded and validated by command "
            "output, with one boot-complete fallback. All affected counters use shell "
            "built-in arithmetic. Route, guard, early-environment, app-marker, focus, "
            "process, storage, memory, boot, logcat, and completion evidence is staged "
            "without V55's continuous full-log copy storm."
        ),
        "unchanged": (
            "All V55 firmware members except recovery.img; within recovery, init.rc, "
            "kernel, MediaTek label, USB guard, and every CPIO entry except the route, "
            "foreground guard, and early diagnostic scripts."
        ),
        "diagnostics": {
            "internal": "/data/local/tmp/Y2_V56_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V56_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V56_DEBUG/<session>/",
            ],
            "route_window_seconds": 300,
            "early_window_seconds": 600,
            "copy_policy": (
                "small state is copied immediately; growing logcat/input/dmesg files "
                "are copied only at bounded full checkpoints and completion"
            ),
        },
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "Restore/pass official stock, flash the complete V56 ZIP, pass the full "
            "no-key stock gate, then perform one no-USB Volume Down boot. Stop at the "
            "first stock UI, popup, loop, or instability and preserve V56/V55/V54 "
            "evidence."
        ),
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V56 BOOTCLASSPATH-Repaired Bounded Route",
                "",
                "V56 is exact V55 except for three scripts inside recovery.img.",
                "It restores the exact Android boot class path before the early route",
                "client, bounds and validates every dispatch, fixes all affected",
                "counters with shell arithmetic, and adds staged route diagnostics.",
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
    compose_from_v55()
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
                    if not item["matches_v55"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
