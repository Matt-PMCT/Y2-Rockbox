#!/usr/bin/env python3
"""Build a complete Y2 package that is official stock except for V42 lk.bin."""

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


v46 = load_module(
    "v46_builder_base",
    ROOT / "00_tools" / "build_y2_v46_full_stock_v42_boot_isolation.py",
)
OFFICIAL = v46.OFFICIAL
V42_ZIP = v46.V42_ZIP
FILES = v46.FILES
EXPECTED_V42_ZIP_SHA256 = v46.EXPECTED_V42_ZIP_SHA256
EXPECTED_V42_LK_SHA256 = (
    "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45"
)
EXPECTED_OFFICIAL_LK_SHA256 = (
    "BB1A93B4C1F02EAB09EBAD1314A8FDC25D94D3CA99771FC14E21CB18A289964A"
)

OUT = ROOT / "12_build_outputs" / "y2-v48-full-stock-v42-lk-isolation"
ZIP = ROOT / "12_build_outputs" / "y2-v48-full-stock-v42-lk-isolation.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v48-full-stock-v42-lk-isolation.zip.sha256.txt"
REPORT_JSON = "y2-v48-full-stock-v42-lk-isolation.json"
REPORT_MD = "y2-v48-full-stock-v42-lk-isolation.md"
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


def verified_v42_lk() -> bytes:
    actual_zip_hash = sha256(V42_ZIP)
    if actual_zip_hash != EXPECTED_V42_ZIP_SHA256:
        raise ValueError(
            f"Unexpected V42 ZIP hash: {actual_zip_hash}; "
            f"expected {EXPECTED_V42_ZIP_SHA256}"
        )
    with zipfile.ZipFile(V42_ZIP) as archive:
        lk = archive.read("lk.bin")
    actual_lk_hash = sha256_bytes(lk)
    if actual_lk_hash != EXPECTED_V42_LK_SHA256:
        raise ValueError(
            f"Unexpected V42 LK hash: {actual_lk_hash}; expected {EXPECTED_V42_LK_SHA256}"
        )
    return lk


def compose() -> None:
    missing = [str(OFFICIAL / name) for name in FILES if not (OFFICIAL / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing official-stock inputs: " + ", ".join(missing))
    if sha256(OFFICIAL / "lk.bin") != EXPECTED_OFFICIAL_LK_SHA256:
        raise ValueError("Official lk.bin does not match the verified stock reference")
    lk = verified_v42_lk()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    (OUT / "lk.bin").write_bytes(lk)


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
            "source": "exact V42 ZIP member" if name == "lk.bin" else "exact official stock",
        }
    manifest = {
        "build": "y2-v48-full-stock-v42-lk-isolation",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "package_kind": "complete 13-file Y2 firmware composition-isolation package",
        "composition": {
            "lk.bin": "exact lk.bin from the verified original V42 ZIP",
            "all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files",
            "changed_files_vs_official": ["lk.bin"],
        },
        "source_hashes": {
            "v42_zip_sha256": EXPECTED_V42_ZIP_SHA256,
            "v42_lk_sha256": EXPECTED_V42_LK_SHA256,
            "official_lk_sha256": EXPECTED_OFFICIAL_LK_SHA256,
        },
        "prior_physical_results": {
            "v46": "V42 boot only passed the complete stock power/USB gate",
            "v47": (
                "V42 system only failed stock UI readiness but retained timeout, "
                "sleep/wake, USB, and long-power behavior after UI handoff"
            ),
        },
        "physical_boundary": (
            "Require a newly restored and passing official-stock baseline first. On a "
            "no-button boot, stop at the first UI, timeout, sleep/wake, or USB failure. "
            "Do not run Rockbox or another alternate route."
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
                "# Y2 V48 Full Stock with V42 LK Isolation",
                "",
                "This is a complete standard Y2 firmware ZIP. Relative to official stock,",
                "only `lk.bin` differs; it is the exact member of the verified V42 ZIP.",
                "Every other required file is exact official Y2 v3.1.7-20260601 stock.",
                "",
                "Use only manual SP Flash Tool **Download Only**. Never use automatic Format All.",
                "Require a fresh passing official-stock baseline before flashing V48, then run",
                "only the normal no-button stock UI/power/USB gate.",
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
                "v42_lk_sha256": sha256(OUT / "lk.bin"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
