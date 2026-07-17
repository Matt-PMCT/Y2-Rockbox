#!/usr/bin/env python3
"""Build a complete Y2 package that is official stock except for V42 system.img."""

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
OUT = ROOT / "12_build_outputs" / "y2-v47-full-stock-v42-system-isolation"
ZIP = ROOT / "12_build_outputs" / "y2-v47-full-stock-v42-system-isolation.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v47-full-stock-v42-system-isolation.zip.sha256.txt"

EXPECTED_V42_ZIP_SHA256 = (
    "EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A"
)
EXPECTED_V42_SYSTEM_SHA256 = (
    "D3D406C4839F48680C792E31B114384BF1CAE6BFA28B91DC3763A6FA761C4D4F"
)
EXPECTED_OFFICIAL_SYSTEM_SHA256 = (
    "CA05F82CBB5374DC8C41163AA8C7276DE2F8AF4C56D7ADA7B6F2C581330A8455"
)
BUILD_TIMESTAMP_UTC = "2026-07-16T11:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 11, 0, 0)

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
REPORT_JSON = "y2-v47-full-stock-v42-system-isolation.json"
REPORT_MD = "y2-v47-full-stock-v42-system-isolation.md"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def sha256_stream(handle) -> str:
    digest = hashlib.sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest().upper()


def verify_sources() -> None:
    missing = [str(OFFICIAL / name) for name in FILES if not (OFFICIAL / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing official-stock inputs: " + ", ".join(missing))
    if sha256(OFFICIAL / "system.img") != EXPECTED_OFFICIAL_SYSTEM_SHA256:
        raise ValueError("Official system.img does not match the verified stock reference")
    actual_zip_hash = sha256(V42_ZIP)
    if actual_zip_hash != EXPECTED_V42_ZIP_SHA256:
        raise ValueError(
            f"Unexpected V42 ZIP hash: {actual_zip_hash}; "
            f"expected {EXPECTED_V42_ZIP_SHA256}"
        )
    with zipfile.ZipFile(V42_ZIP) as archive:
        with archive.open("system.img") as source:
            actual_system_hash = sha256_stream(source)
    if actual_system_hash != EXPECTED_V42_SYSTEM_SHA256:
        raise ValueError(
            f"Unexpected V42 system hash: {actual_system_hash}; "
            f"expected {EXPECTED_V42_SYSTEM_SHA256}"
        )


def compose() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    with zipfile.ZipFile(V42_ZIP) as archive:
        with archive.open("system.img") as source:
            with (OUT / "system.img").open("wb") as target:
                shutil.copyfileobj(source, target, length=1024 * 1024)
    if sha256(OUT / "system.img") != EXPECTED_V42_SYSTEM_SHA256:
        raise ValueError("Composed system.img does not match the verified V42 source")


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
            "source": "exact V42 ZIP member" if name == "system.img" else "exact official stock",
        }

    manifest = {
        "build": "y2-v47-full-stock-v42-system-isolation",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "package_kind": "complete 13-file Y2 firmware composition-isolation package",
        "composition": {
            "system.img": "exact system.img from the verified original V42 ZIP",
            "all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files",
            "changed_files_vs_official": ["system.img"],
        },
        "source_hashes": {
            "v42_zip_sha256": EXPECTED_V42_ZIP_SHA256,
            "v42_system_sha256": EXPECTED_V42_SYSTEM_SHA256,
            "official_system_sha256": EXPECTED_OFFICIAL_SYSTEM_SHA256,
        },
        "prior_physical_result": (
            "V46, exact V42 boot.img with every other required file official stock, "
            "passed timeout, sleep/wake, long-power, USB, and post-USB sleep/wake."
        ),
        "physical_boundary": (
            "On a no-button boot, stop at the first timeout, sleep/wake, or USB failure. "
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
                "# Y2 V47 Full Stock with V42 System Isolation",
                "",
                "This is a complete standard Y2 firmware ZIP. Relative to official Y2",
                "v3.1.7-20260601 stock, only `system.img` differs; it is the exact image",
                "from the verified original V42 ZIP.",
                "",
                "All other required files, including boot, LK, recovery, cache, userdata,",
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
                "v42_system_sha256": sha256(OUT / "system.img"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
