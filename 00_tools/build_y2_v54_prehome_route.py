#!/usr/bin/env python3
"""Build V54 with alternate-route dispatch at post-fs-data."""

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


v53 = load_module(
    "v53_builder_base", ROOT / "00_tools" / "build_y2_v53_sd_first_route_guard.py"
)
boot_tools = v53.boot_tools
OFFICIAL = v53.OFFICIAL
V53 = ROOT / "12_build_outputs" / "y2-v53-sd-first-route-guard"
V54_SYSTEM = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v54-prehome-route"
    / "system.img"
)
V54_APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v54"
    / "rockbox-y2-v54-prehome-route.apk"
)
FILES = v53.FILES

OUT = ROOT / "12_build_outputs" / "y2-v54-prehome-route"
ZIP = ROOT / "12_build_outputs" / "y2-v54-prehome-route.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v54-prehome-route.zip.sha256.txt"
REPORT_JSON = "y2-v54-prehome-route.json"
REPORT_MD = "y2-v54-prehome-route.md"
BUILD_TIMESTAMP_UTC = "2026-07-17T05:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 17, 5, 0, 0)
CPIO_MTIME = 1784293200
PARTITION_SIZE = 16 * 1024 * 1024

OLD_EARLY_PATH = "sbin/y2v53earlydiag.sh"
EARLY_PATH = "sbin/y2v54earlydiag.sh"
EARLY_SOURCE = ROOT / "00_tools" / "y2v54earlydiag.sh"
GUARD_SOURCE = ROOT / "00_tools" / "y2v54routeguard.sh"
V52_ROUTE_SOURCE = ROOT / "00_tools" / "y2v52route.sh"
V52_USB_SOURCE = ROOT / "00_tools" / "y2v52usbguard.sh"

EXPECTED_V53 = {
    "lk.bin": "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45",
    "boot.img": "23D2B510B643BA5066E67CEBE7A1F037A8982A839724A138805C22FBB0DFECE9",
    "recovery.img": "0BF359CDF0D53EB895E21938AE2612D20E2D314BBD9CC417927FAF44F160BA1F",
}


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


def v54_route_script() -> bytes:
    text = V52_ROUTE_SOURCE.read_text(encoding="ascii").replace("\r\n", "\n")
    text = text.replace("y2-v52-observable-routes", "y2-v54-prehome-route")
    text = text.replace("Y2_V52_DEBUG", "Y2_V54_DEBUG")
    text = text.replace("y2_v52_", "y2_v54_")
    text = text.replace("SAMPLE_SECONDS=15", "SAMPLE_SECONDS=5")
    text = text.replace(
        "0|15|30|60|120|180|300|600|900|1200)",
        "0|5|10|15|30|60|120|180|300|600|900|1200)",
    )
    text = text.replace(
        "15|60|120|180|300|600|900|1200)\n            copy_all_storage",
        "0|5|10|15|30|60|120|180|300|600|900|1200)\n            copy_all_storage",
    )
    dispatch = (
        "{\n"
        "    echo \"date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null)\"\n"
        "    echo \"package_wait_attempts=$ATTEMPT\""
    )
    if text.count(dispatch) != 1:
        raise RuntimeError("V52 route dispatch anchor changed")
    text = text.replace(dispatch, "copy_all_storage\n\n" + dispatch)
    return text.rstrip().encode("ascii") + b"\n"


def v54_usb_script() -> bytes:
    text = V52_USB_SOURCE.read_text(encoding="ascii").replace("\r\n", "\n")
    text = text.replace("y2-v52-observable-routes", "y2-v54-prehome-route")
    text = text.replace("Y2_V52_DEBUG", "Y2_V54_DEBUG")
    return text.rstrip().encode("ascii") + b"\n"


def patch_rc(data: bytes, alternate_service: str | None) -> bytes:
    text = data.decode("utf-8")
    if text.count("y2v53earlydiag") != 3:
        raise RuntimeError("V53 early diagnostic service/path changed")
    text = text.replace("Y2 V53", "Y2 V54")
    text = text.replace("y2v53earlydiag", "y2v54earlydiag")
    if alternate_service is not None:
        old = (
            "on property:sys.boot_completed=1\n"
            f"    start {alternate_service}\n"
            "    start y2v40routeguard"
        )
        new = (
            "# Y2 V54: dispatch the selected alternate route as soon as Package Manager\n"
            "# can resolve Rockbox, before Android's boot-complete HOME handoff.\n"
            "on post-fs-data\n"
            f"    start {alternate_service}\n"
            "    start y2v40routeguard"
        )
        if text.count(old) != 1:
            raise RuntimeError("V53 boot-complete alternate trigger changed")
        text = text.replace(old, new)
    return text.encode("utf-8")


def patch_image(image_name: str) -> dict:
    path = OUT / image_name
    before = path.read_bytes()
    parts = boot_tools.parse_boot_image(before)
    mtk_header, cpio, label = v53.v52.v40.v39_builder.parse_mtk_ramdisk(
        parts["ramdisk"]
    )
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError(f"{image_name} CPIO does not round-trip exactly")
    if sum(entry["name"] == OLD_EARLY_PATH for entry in entries) != 1:
        raise RuntimeError(f"{image_name} is missing the V53 early logger")
    entries = [entry for entry in entries if entry["name"] != OLD_EARLY_PATH]
    entry_map = {entry["name"]: entry for entry in entries}

    replacements = {
        "sbin/y2v36route.sh": v54_route_script(),
        "sbin/y2v40routeguard.sh": script_bytes(GUARD_SOURCE),
    }
    if image_name == "recovery.img":
        replacements["sbin/y2v39usbguard.sh"] = v54_usb_script()
    for name, payload in replacements.items():
        if name not in entry_map:
            raise RuntimeError(f"{image_name} missing {name}")
        entry_map[name]["data"] = payload
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME

    v53.upsert_entry(entries, EARLY_PATH, script_bytes(EARLY_SOURCE))
    entry_map = {entry["name"]: entry for entry in entries}
    if image_name == "boot.img":
        entry_map["init.rc"]["data"] = patch_rc(entry_map["init.rc"]["data"], None)
        entry_map["factory_init.rc"]["data"] = patch_rc(
            entry_map["factory_init.rc"]["data"], "y2v38setroute"
        )
        changed_rc = ["init.rc", "factory_init.rc"]
    else:
        entry_map["init.rc"]["data"] = patch_rc(
            entry_map["init.rc"]["data"], "y2v38rbroute"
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
    _, final_cpio, final_label = v53.v52.v40.v39_builder.parse_mtk_ramdisk(
        final_parts["ramdisk"]
    )
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    if OLD_EARLY_PATH in final_entries:
        raise RuntimeError(f"{image_name} retained the V53 early logger")
    if final_entries[EARLY_PATH]["data"] != script_bytes(EARLY_SOURCE):
        raise RuntimeError(f"{image_name} V54 early logger did not verify")
    if final_label != label or final_parts["kernel"] != parts["kernel"]:
        raise RuntimeError(f"{image_name} container label or kernel changed")

    return {
        "image": image_name,
        "mtk_label": label,
        "changed_cpio_entries": sorted(
            [OLD_EARLY_PATH, EARLY_PATH, *replacements, *changed_rc]
        ),
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
    }


def verify_sources() -> None:
    required = [
        *(OFFICIAL / name for name in FILES),
        *(V53 / name for name in ("lk.bin", "boot.img", "recovery.img")),
        V54_SYSTEM,
        V54_APK,
        EARLY_SOURCE,
        GUARD_SOURCE,
        V52_ROUTE_SOURCE,
        V52_USB_SOURCE,
    ]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V54 inputs: " + ", ".join(missing))
    for name, wanted in EXPECTED_V53.items():
        actual = sha256(V53 / name)
        if actual != wanted:
            raise RuntimeError(f"V53 {name} source drifted: {actual} != {wanted}")


def compose() -> tuple[dict, dict]:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    for name in ("lk.bin", "boot.img", "recovery.img"):
        shutil.copy2(V53 / name, OUT / name)
    shutil.copy2(V54_SYSTEM, OUT / "system.img")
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
        "build": "y2-v54-prehome-route",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "physical_basis": {
            "v53_stock_gate": "passed in full",
            "v53_rockbox_route": (
                "Rockbox launched and remained healthy, but stock HOME was visible for "
                "about five seconds before the boot-complete route broadcast"
            ),
            "v53_guard": "one cleanup after verified Rockbox foreground; no loop",
            "v53_sd_evidence": "complete stock, early Rockbox and route sessions preserved",
        },
        "correction": (
            "Start alternate route dispatch and its fail-safe foreground guard at "
            "post-fs-data. The route script waits until Package Manager resolves the "
            "APK, then broadcasts the fixed ramdisk-selected route before boot-complete HOME."
        ),
        "diagnostics": {
            "internal": "/data/local/tmp/Y2_V54_DEBUG/<session>/",
            "removable_sd": "/storage/sdcard1/Y2_V54_DEBUG/<session>/",
            "direct_app_markers": ["/storage/sdcard1", "/mnt/external_sd"],
        },
        "android": {
            "apk_sha256": sha256(V54_APK),
            "system_sha256": sha256(V54_SYSTEM),
            "home_categories": 0,
            "native_libraries": "all 42 exact V53/V42",
        },
        "boot_image": boot_patch,
        "recovery_image": recovery_patch,
        "files": files,
        "physical_boundary": (
            "After a passing official-stock baseline, V54 must pass the complete no-key "
            "stock gate. Then test one no-USB Volume Down boot and preserve Y2_V54_DEBUG."
        ),
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V54 Pre-HOME Alternate Route",
                "",
                "V54 retains V53's foreground-only cleanup guard and SD-first evidence,",
                "but starts alternate-route dispatch at post-fs-data. The dispatcher waits",
                "for Package Manager and broadcasts the fixed route before Android's",
                "boot-complete HOME handoff.",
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
                "apk_sha256": sha256(V54_APK),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
