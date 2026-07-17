#!/usr/bin/env python3
"""Build a complete Y2 package that is official stock except for V42 boot.img."""

from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OFFICIAL = (
    ROOT
    / "Y2 - Stock"
    / "y2_v3.1.7-20260601"
    / "y2_v3.1.7-20260601"
)
V42_ZIP = ROOT / "12_build_outputs" / "y2-v42-boot-scoped-usb.zip"
OUT = ROOT / "12_build_outputs" / "y2-v46-full-stock-v42-boot-isolation"
ZIP = ROOT / "12_build_outputs" / "y2-v46-full-stock-v42-boot-isolation.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v46-full-stock-v42-boot-isolation.zip.sha256.txt"

EXPECTED_V42_ZIP_SHA256 = (
    "EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A"
)
EXPECTED_V42_BOOT_SHA256 = (
    "1287BA77FE4E911CF47835032F0923E1E8623FC50369704E2F6DA955A7884940"
)
EXPECTED_OFFICIAL_BOOT_SHA256 = (
    "8131020FAFDDB864D252B13F6BC7E83584487BD182D371D7E51F6244E2412F02"
)
BUILD_TIMESTAMP_UTC = "2026-07-16T10:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 10, 0, 0)

FILES = [
    "MT6582_Android_scatter.txt",
    "preloader_eastaeon82_wet_kk.bin",
    "MBR",
    "EBR1",
    "EBR2",
    "lk.bin",
    "boot.img",
    "recovery.img",
    "secro.img",
    "logo.bin",
    "system.img",
    "cache.img",
    "userdata.img",
]
REPORT_JSON = "y2-v46-full-stock-v42-boot-isolation.json"
REPORT_MD = "y2-v46-full-stock-v42-boot-isolation.md"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def verified_v42_boot() -> bytes:
    actual_zip_hash = sha256(V42_ZIP)
    if actual_zip_hash != EXPECTED_V42_ZIP_SHA256:
        raise ValueError(
            f"Unexpected V42 ZIP hash: {actual_zip_hash}; "
            f"expected {EXPECTED_V42_ZIP_SHA256}"
        )
    with zipfile.ZipFile(V42_ZIP) as archive:
        if archive.testzip() is not None:
            raise ValueError("V42 source ZIP failed its CRC integrity test")
        boot = archive.read("boot.img")
    actual_boot_hash = sha256_bytes(boot)
    if actual_boot_hash != EXPECTED_V42_BOOT_SHA256:
        raise ValueError(
            f"Unexpected V42 boot hash: {actual_boot_hash}; "
            f"expected {EXPECTED_V42_BOOT_SHA256}"
        )
    return boot


def compose() -> None:
    missing = [str(OFFICIAL / name) for name in FILES if not (OFFICIAL / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing official-stock inputs: " + ", ".join(missing))
    if sha256(OFFICIAL / "boot.img") != EXPECTED_OFFICIAL_BOOT_SHA256:
        raise ValueError("Official boot.img does not match the verified stock reference")

    boot = verified_v42_boot()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    (OUT / "boot.img").write_bytes(boot)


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
            "source": "exact V42 ZIP member" if name == "boot.img" else "exact official stock",
        }

    manifest = {
        "build": "y2-v46-full-stock-v42-boot-isolation",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "package_kind": "complete 13-file Y2 firmware composition-isolation package",
        "composition": {
            "boot.img": "exact boot.img from the verified original V42 ZIP",
            "all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files",
            "changed_files_vs_official": ["boot.img"],
        },
        "source_hashes": {
            "v42_zip_sha256": EXPECTED_V42_ZIP_SHA256,
            "v42_boot_sha256": EXPECTED_V42_BOOT_SHA256,
            "official_boot_sha256": EXPECTED_OFFICIAL_BOOT_SHA256,
        },
        "physical_boundary": (
            "The official-stock factory power/USB baseline passed immediately before this "
            "test. On a no-button boot, stop at the first timeout, sleep/wake, or USB failure. "
            "Do not run Rockbox unless the complete stock gate passes."
        ),
        "flash_safety": (
            "Use only the proven manual SP Flash Tool Download Only workflow. Never use the "
            "Innioasis automatic updater/CLI or Format All."
        ),
        "files": files,
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V46 Full Stock with V42 Boot Isolation",
                "",
                "This is a complete standard Y2 firmware ZIP for a flasher that accepts only",
                "full packages. Relative to official Y2 v3.1.7-20260601 stock, only `boot.img`",
                "differs; it is the exact `boot.img` from the verified original V42 ZIP.",
                "",
                "All other required files, including LK, recovery, system, cache, userdata,",
                "partition tables, preloader, logo, secro, and scatter, are exact official stock.",
                "",
                "Use only manual SP Flash Tool **Download Only**. Never use automatic Format All.",
                "Stop at the first no-button stock power/USB failure and do not run Rockbox.",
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
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
