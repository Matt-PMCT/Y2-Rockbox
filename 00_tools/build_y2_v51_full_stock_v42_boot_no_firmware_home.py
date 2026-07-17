#!/usr/bin/env python3
"""Build full official stock with V42 boot and no Rockbox HOME registration."""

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


v50 = load_module(
    "v50_builder_base",
    ROOT / "00_tools" / "build_y2_v50_full_stock_v42_boot_resident_home.py",
)
OFFICIAL = v50.OFFICIAL
V42_ZIP = v50.V42_ZIP
FILES = v50.FILES
EXPECTED_V42_ZIP_SHA256 = v50.EXPECTED_V42_ZIP_SHA256
EXPECTED_V42_BOOT_SHA256 = v50.EXPECTED_V42_BOOT_SHA256
EXPECTED_OFFICIAL_BOOT_SHA256 = v50.EXPECTED_OFFICIAL_BOOT_SHA256
EXPECTED_OFFICIAL_SYSTEM_SHA256 = v50.EXPECTED_OFFICIAL_SYSTEM_SHA256

SYSTEM_BUILD = (
    ROOT
    / "12_build_outputs"
    / "y2-rockbox-system-prototype-v51-no-firmware-home"
)
V51_SYSTEM = SYSTEM_BUILD / "system.img"
V51_APK = (
    ROOT
    / "12_build_outputs"
    / "rockbox-android-y2-v51"
    / "rockbox-y2-v51-no-firmware-home.apk"
)
V42_APK = v50.V42_APK
EXPECTED_V51_SYSTEM_SHA256 = (
    "5F5601E10A83C47F91EDCD0E98A715520D062B3AE7AAD3BABA09334A5A7F151A"
)
EXPECTED_V51_APK_SHA256 = (
    "E97DFC1CD3BEE2D288448379EB36B3CA070E52ECAA9B67E3BD33DED9400F6DE0"
)

OUT = ROOT / "12_build_outputs" / "y2-v51-full-stock-v42-boot-no-firmware-home"
ZIP = ROOT / "12_build_outputs" / "y2-v51-full-stock-v42-boot-no-firmware-home.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v51-full-stock-v42-boot-no-firmware-home.zip.sha256.txt"
REPORT_JSON = "y2-v51-full-stock-v42-boot-no-firmware-home.json"
REPORT_MD = "y2-v51-full-stock-v42-boot-no-firmware-home.md"
BUILD_TIMESTAMP_UTC = "2026-07-16T12:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 12, 0, 0)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def verify_sources() -> bytes:
    missing = [str(OFFICIAL / name) for name in FILES if not (OFFICIAL / name).is_file()]
    missing += [str(path) for path in (V51_SYSTEM, V51_APK, V42_APK) if not path.is_file()]
    if missing:
        raise FileNotFoundError("Missing V51 inputs: " + ", ".join(missing))
    if sha256(OFFICIAL / "boot.img") != EXPECTED_OFFICIAL_BOOT_SHA256:
        raise ValueError("Official boot.img does not match the verified stock reference")
    if sha256(OFFICIAL / "system.img") != EXPECTED_OFFICIAL_SYSTEM_SHA256:
        raise ValueError("Official system.img does not match the verified stock reference")
    if sha256(V42_ZIP) != EXPECTED_V42_ZIP_SHA256:
        raise ValueError("V42 ZIP does not match the verified source")
    with zipfile.ZipFile(V42_ZIP) as archive:
        if archive.testzip() is not None:
            raise ValueError("V42 source ZIP failed CRC integrity")
        boot = archive.read("boot.img")
    if sha256_bytes(boot) != EXPECTED_V42_BOOT_SHA256:
        raise ValueError("V42 boot.img does not match the verified source")
    if sha256(V51_SYSTEM) != EXPECTED_V51_SYSTEM_SHA256:
        raise ValueError("V51 system.img does not match the verified build")
    if sha256(V51_APK) != EXPECTED_V51_APK_SHA256:
        raise ValueError("V51 APK does not match the verified build")
    return boot


def compose() -> None:
    boot = verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    (OUT / "boot.img").write_bytes(boot)
    shutil.copy2(V51_SYSTEM, OUT / "system.img")


def write_reports() -> dict:
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        official_hash = sha256(OFFICIAL / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "official_sha256": official_hash,
            "matches_official": output_hash == official_hash,
            "source": (
                "exact verified V42 boot.img"
                if name == "boot.img"
                else "verified V51 no-firmware-HOME system.img"
                if name == "system.img"
                else "exact official stock"
            ),
        }
    manifest = {
        "build": "y2-v51-full-stock-v42-boot-no-firmware-home",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "package_kind": "complete 13-file Y2 stock-HOME control package",
        "composition": {
            "boot.img": "exact boot.img from the verified original V42 ZIP",
            "system.img": (
                "V42 filesystem with V51 Rockbox.apk; the V42 firmware HOME activity "
                "remains compiled but has no HOME intent filter"
            ),
            "all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files",
            "changed_files_vs_official": ["boot.img", "system.img"],
        },
        "control": (
            "V51 restores the exact compiled V42 Y2FirmwareHomeActivity and removes only "
            "its manifest HOME registration. Normal Android HOME resolution should therefore "
            "select the Innioasis launcher without the black shield or explicit stock-splash handoff."
        ),
        "unchanged_from_v42_apk": (
            "All compiled classes except diagnostic-only Y2Marker; all 42 native Rockbox "
            "libraries are byte-identical. AndroidManifest.xml removes the sole HOME filter."
        ),
        "physical_boundary": (
            "Restore and completely re-prove official stock first. With the SD installed, "
            "run only the normal no-button stock UI/power/USB gate, stop at the first failure, "
            "and do not test Rockbox or another boot-button route."
        ),
        "flash_safety": (
            "Use only the proven manual SP Flash Tool Download Only full-ZIP workflow. "
            "Never use the Innioasis automatic updater/CLI or Format All."
        ),
        "apk_sha256": sha256(V51_APK),
        "files": files,
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V51 Stock HOME Control",
                "",
                "V51 keeps the exact V42 compiled firmware HOME activity but removes its",
                "manifest HOME intent filter. The normal stock route should therefore use",
                "the Innioasis launcher directly, without the Rockbox black shield.",
                "",
                "This complete ZIP uses exact V42 `boot.img`, the V51 system image, and",
                "exact official stock for every other firmware file, including LK/recovery.",
                "",
                "Restore and prove official stock first. Use only manual SP Flash Tool",
                "**Download Only** and the normal no-button stock gate. Stop on the first",
                "failure. Never use Format All or an alternate route for this test.",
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
        for name in sorted(FILES + [REPORT_JSON, REPORT_MD]):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (OUT / name).read_bytes())


def main() -> None:
    compose()
    manifest = write_reports()
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash}  {ZIP.name}\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "output_dir": str(OUT.relative_to(ROOT)),
                "zip": str(ZIP.relative_to(ROOT)),
                "zip_sha256": zip_hash,
                "changed_files_vs_official": manifest["composition"][
                    "changed_files_vs_official"
                ],
                "v42_boot_sha256": sha256(OUT / "boot.img"),
                "v51_system_sha256": sha256(OUT / "system.img"),
                "v51_apk_sha256": sha256(V51_APK),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
