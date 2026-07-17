#!/usr/bin/env python3
"""Build V53 with foreground-first route isolation and post-fs-data SD logs."""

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


v52 = load_module(
    "v52_builder_base", ROOT / "00_tools" / "build_y2_v52_observable_routes.py"
)
boot_tools = v52.boot_tools
OFFICIAL = v52.OFFICIAL
V52 = ROOT / "12_build_outputs" / "y2-v52-observable-routes"
V53_SYSTEM = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v53-sd-first-route-guard"
    / "system.img"
)
V53_APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v53"
    / "rockbox-y2-v53-sd-first-route-guard.apk"
)
FILES = v52.FILES

OUT = ROOT / "12_build_outputs" / "y2-v53-sd-first-route-guard"
ZIP = ROOT / "12_build_outputs" / "y2-v53-sd-first-route-guard.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v53-sd-first-route-guard.zip.sha256.txt"
REPORT_JSON = "y2-v53-sd-first-route-guard.json"
REPORT_MD = "y2-v53-sd-first-route-guard.md"
BUILD_TIMESTAMP_UTC = "2026-07-16T16:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 16, 0, 0)
CPIO_MTIME = 1784217600
PARTITION_SIZE = 16 * 1024 * 1024
EXPECTED_V52_LK_SHA256 = "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45"
EXPECTED_V52_BOOT_SHA256 = "5B151A14709A763642ABDB7D7E2382856AFBEB4DF046E0B3B29B7D16D7C1642A"
EXPECTED_V52_RECOVERY_SHA256 = "515DA68BF493856A5520E1E02B9597546B918F349F415C2ECF1B66A93EDDCAB5"

EARLY_PATH = "sbin/y2v53earlydiag.sh"
EARLY_SOURCE = ROOT / "00_tools" / "y2v53earlydiag.sh"
GUARD_SOURCE = ROOT / "00_tools" / "y2v53routeguard.sh"
V52_ROUTE_SOURCE = ROOT / "00_tools" / "y2v52route.sh"
V52_USB_SOURCE = ROOT / "00_tools" / "y2v52usbguard.sh"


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


def v53_route_script() -> bytes:
    text = V52_ROUTE_SOURCE.read_text(encoding="ascii").replace("\r\n", "\n")
    text = text.replace("y2-v52-observable-routes", "y2-v53-sd-first-route-guard")
    text = text.replace("Y2_V52_DEBUG", "Y2_V53_DEBUG")
    text = text.replace("y2_v52_", "y2_v53_")
    text = text.replace("SAMPLE_SECONDS=15", "SAMPLE_SECONDS=5")
    text = text.replace(
        "0|15|30|60|120|180|300|600|900|1200)",
        "0|5|10|15|30|60|120|180|300|600|900|1200)",
    )
    text = text.replace(
        "15|60|120|180|300|600|900|1200)\n            copy_all_storage",
        "0|5|10|15|30|60|120|180|300|600|900|1200)\n            copy_all_storage",
    )
    dispatch = "{\n    echo \"date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)\"\n    echo \"package_wait_attempts=$ATTEMPT\""
    if text.count(dispatch) != 1:
        raise RuntimeError("V52 route dispatch anchor changed")
    text = text.replace(dispatch, "copy_all_storage\n\n" + dispatch)
    return text.rstrip().encode("ascii") + b"\n"


def v53_usb_script() -> bytes:
    text = V52_USB_SOURCE.read_text(encoding="ascii").replace("\r\n", "\n")
    text = text.replace("y2-v52-observable-routes", "y2-v53-sd-first-route-guard")
    text = text.replace("Y2_V52_DEBUG", "Y2_V53_DEBUG")
    return text.rstrip().encode("ascii") + b"\n"


def early_service_block(route: str) -> str:
    return f"""

# Y2 V53: start persistent diagnostics as soon as /data is available. The
# helper polls both shared-storage roots and copies immediately on first mount.
service y2v53earlydiag /system/bin/sh /{EARLY_PATH} {route}
    class core
    user root
    group root shell log input system sdcard_r sdcard_rw media_rw
    disabled
    oneshot
    seclabel u:r:init_shell:s0

on post-fs-data
    start y2v53earlydiag
"""


def patch_rc(data: bytes, route: str, reorder_service: str | None) -> bytes:
    text = data.decode("utf-8")
    if "Y2 V53:" in text or "y2v53earlydiag" in text:
        raise RuntimeError(f"Refusing to apply V53 block twice for {route}")
    if reorder_service is not None:
        old = (
            "on property:sys.boot_completed=1\n"
            "    start y2v40routeguard\n"
            f"    start {reorder_service}"
        )
        new = (
            "on property:sys.boot_completed=1\n"
            f"    start {reorder_service}\n"
            "    start y2v40routeguard"
        )
        if text.count(old) != 1:
            raise RuntimeError(f"Missing V52 trigger ordering for {route}")
        text = text.replace(old, new)
    text = text.rstrip() + "\n" + early_service_block(route).lstrip()
    return text.encode("utf-8")


def upsert_entry(entries: list[dict], name: str, data: bytes) -> None:
    existing = next((entry for entry in entries if entry["name"] == name), None)
    if existing is not None:
        existing["data"] = data
        existing["mode"] = 0o100750
        existing["mtime"] = CPIO_MTIME
        return
    trailer_index = next(
        i for i, entry in enumerate(entries) if entry["name"] == "TRAILER!!!"
    )
    entries.insert(
        trailer_index,
        {
            "name": name,
            "ino": max(entry["ino"] for entry in entries) + 1,
            "mode": 0o100750,
            "uid": 0,
            "gid": 0,
            "nlink": 1,
            "mtime": CPIO_MTIME,
            "data": data,
            "devmajor": 0,
            "devminor": 0,
            "rdevmajor": 0,
            "rdevminor": 0,
        },
    )


def patch_image(image_name: str) -> dict:
    path = OUT / image_name
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = v52.v40.v39_builder.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError(f"{image_name} CPIO does not round-trip exactly")
    entry_map = {entry["name"]: entry for entry in entries}

    replacements = {
        "sbin/y2v36route.sh": v53_route_script(),
        "sbin/y2v40routeguard.sh": script_bytes(GUARD_SOURCE),
    }
    if image_name == "recovery.img":
        replacements["sbin/y2v39usbguard.sh"] = v53_usb_script()
    for name, data in replacements.items():
        if name not in entry_map:
            raise RuntimeError(f"{image_name} missing {name}")
        entry_map[name]["data"] = data
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME

    upsert_entry(entries, EARLY_PATH, script_bytes(EARLY_SOURCE))
    entry_map = {entry["name"]: entry for entry in entries}
    if image_name == "boot.img":
        entry_map["init.rc"]["data"] = patch_rc(
            entry_map["init.rc"]["data"], "stock", None
        )
        entry_map["factory_init.rc"]["data"] = patch_rc(
            entry_map["factory_init.rc"]["data"], "settings", "y2v38setroute"
        )
        changed_rc = ["init.rc", "factory_init.rc"]
    else:
        entry_map["init.rc"]["data"] = patch_rc(
            entry_map["init.rc"]["data"], "rockbox", "y2v38rbroute"
        )
        changed_rc = ["init.rc"]
    for name in changed_rc:
        entry_map[name]["mtime"] = CPIO_MTIME

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError(f"{image_name} exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = v52.v40.v39_builder.parse_mtk_ramdisk(
        final_parts["ramdisk"]
    )
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if final_entries[EARLY_PATH]["data"] != script_bytes(EARLY_SOURCE):
        raise RuntimeError(f"{image_name} early diagnostic did not verify")
    if final_label != label or final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{image_name} container label or kernel changed")

    return {
        "image": image_name,
        "mtk_label": label,
        "changed_cpio_entries": sorted(
            list(replacements) + [EARLY_PATH] + changed_rc
        ),
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
    }


def verify_sources() -> None:
    paths = [
        *(OFFICIAL / name for name in FILES),
        *(V52 / name for name in ("lk.bin", "boot.img", "recovery.img")),
        V53_SYSTEM,
        V53_APK,
        EARLY_SOURCE,
        GUARD_SOURCE,
        V52_ROUTE_SOURCE,
        V52_USB_SOURCE,
    ]
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V53 inputs: " + ", ".join(missing))
    expected_route_sources = {
        "lk.bin": EXPECTED_V52_LK_SHA256,
        "boot.img": EXPECTED_V52_BOOT_SHA256,
        "recovery.img": EXPECTED_V52_RECOVERY_SHA256,
    }
    for name, wanted in expected_route_sources.items():
        actual = sha256(V52 / name)
        if actual != wanted:
            raise RuntimeError(f"V52 {name} source drifted: {actual} != {wanted}")


def compose() -> tuple[dict, dict]:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    for name in ("lk.bin", "boot.img", "recovery.img"):
        shutil.copy2(V52 / name, OUT / name)
    shutil.copy2(V53_SYSTEM, OUT / "system.img")
    return patch_image("boot.img"), patch_image("recovery.img")


def write_reports(boot_patch: dict, recovery_patch: dict) -> dict:
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        official_hash = sha256(OFFICIAL / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "official_sha256": official_hash,
            "matches_official": output_hash == official_hash,
        }
    manifest = {
        "build": "y2-v53-sd-first-route-guard",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "physical_basis": {
            "v52_stock_gate": "passed in full",
            "v52_rockbox_route": "failed in a repeating Innioasis logo/startup loop",
            "v52_removable_sd_evidence": "no V52 directory or marker was present",
        },
        "root_cause_correction": (
            "Start the selected Rockbox/Settings route service before the guard, and "
            "forbid stock-process cleanup until the selected target activity is proven foreground."
        ),
        "diagnostics": {
            "start_trigger": "post-fs-data, before sys.boot_completed",
            "internal": "/data/local/tmp/Y2_V53_DEBUG/<session>/",
            "removable_sd": "/storage/sdcard1/Y2_V53_DEBUG/<session>/",
            "direct_app_markers": ["/storage/sdcard1", "/mnt/external_sd"],
            "first_mount_copy": True,
            "early_copy_seconds": [0, 1, 2, 3, 5, 10, 15, 30, 60],
        },
        "android": {
            "apk_sha256": sha256(V53_APK),
            "system_sha256": sha256(V53_SYSTEM),
            "home_categories": 0,
            "native_libraries": "all 42 exact V42",
        },
        "boot_image": boot_patch,
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "Restore and re-prove official stock before V53. V53 must pass stock first; "
            "then test only a no-USB Volume Down launch and preserve Y2_V53_DEBUG."
        ),
        "flash_safety": "Manual SP Flash Tool Download Only; never Format All or automatic updater.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# Y2 V53 SD-First Foreground Route Guard",
        "",
        "V53 preserves V52's passing zero-HOME stock behavior while correcting the",
        "alternate-route ordering that allowed the guard to kill Android's only HOME",
        "before Rockbox was foreground.",
        "",
        "Diagnostics now start at post-fs-data, poll the removable SD every second,",
        "copy immediately on first mount, and write app markers directly to sdcard1.",
        "",
        "Use only manual SP Flash Tool Download Only. Never use Format All.",
        "",
    ]
    (OUT / REPORT_MD).write_text("\n".join(lines), encoding="utf-8")
    return manifest


def write_zip() -> None:
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(FILES + [REPORT_JSON, REPORT_MD]):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (OUT / name).read_bytes())


def main() -> None:
    boot_patch, recovery_patch = compose()
    manifest = write_reports(boot_patch, recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(OUT.relative_to(ROOT)),
                "zip": str(ZIP.relative_to(ROOT)),
                "zip_sha256": zip_hash,
                "changed_files_vs_official": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_official"]
                ],
                "boot_sha256": sha256(OUT / "boot.img"),
                "recovery_sha256": sha256(OUT / "recovery.img"),
                "system_sha256": sha256(OUT / "system.img"),
                "apk_sha256": sha256(V53_APK),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
