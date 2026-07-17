#!/usr/bin/env python3
"""Build full official stock with the exact V42 boot+system pair."""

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
v47 = load_module(
    "v47_builder_base",
    ROOT / "00_tools" / "build_y2_v47_full_stock_v42_system_isolation.py",
)
OFFICIAL = v46.OFFICIAL
V42_ZIP = v46.V42_ZIP
FILES = v46.FILES
EXPECTED_V42_ZIP_SHA256 = v46.EXPECTED_V42_ZIP_SHA256
EXPECTED_V42_BOOT_SHA256 = v46.EXPECTED_V42_BOOT_SHA256
EXPECTED_OFFICIAL_BOOT_SHA256 = v46.EXPECTED_OFFICIAL_BOOT_SHA256
EXPECTED_V42_SYSTEM_SHA256 = v47.EXPECTED_V42_SYSTEM_SHA256
EXPECTED_OFFICIAL_SYSTEM_SHA256 = v47.EXPECTED_OFFICIAL_SYSTEM_SHA256

OUT = ROOT / "12_build_outputs" / "y2-v49-full-stock-v42-boot-system-pair"
ZIP = ROOT / "12_build_outputs" / "y2-v49-full-stock-v42-boot-system-pair.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v49-full-stock-v42-boot-system-pair.zip.sha256.txt"
REPORT_JSON = "y2-v49-full-stock-v42-boot-system-pair.json"
REPORT_MD = "y2-v49-full-stock-v42-boot-system-pair.md"
BUILD_TIMESTAMP_UTC = "2026-07-16T13:00:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 16, 13, 0, 0)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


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


def verify_sources() -> bytes:
    missing = [str(OFFICIAL / name) for name in FILES if not (OFFICIAL / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing official-stock inputs: " + ", ".join(missing))
    if sha256(OFFICIAL / "boot.img") != EXPECTED_OFFICIAL_BOOT_SHA256:
        raise ValueError("Official boot.img does not match the verified stock reference")
    if sha256(OFFICIAL / "system.img") != EXPECTED_OFFICIAL_SYSTEM_SHA256:
        raise ValueError("Official system.img does not match the verified stock reference")
    actual_zip_hash = sha256(V42_ZIP)
    if actual_zip_hash != EXPECTED_V42_ZIP_SHA256:
        raise ValueError(
            f"Unexpected V42 ZIP hash: {actual_zip_hash}; "
            f"expected {EXPECTED_V42_ZIP_SHA256}"
        )
    with zipfile.ZipFile(V42_ZIP) as archive:
        boot = archive.read("boot.img")
        with archive.open("system.img") as source:
            actual_system_hash = sha256_stream(source)
    actual_boot_hash = sha256_bytes(boot)
    if actual_boot_hash != EXPECTED_V42_BOOT_SHA256:
        raise ValueError(
            f"Unexpected V42 boot hash: {actual_boot_hash}; "
            f"expected {EXPECTED_V42_BOOT_SHA256}"
        )
    if actual_system_hash != EXPECTED_V42_SYSTEM_SHA256:
        raise ValueError(
            f"Unexpected V42 system hash: {actual_system_hash}; "
            f"expected {EXPECTED_V42_SYSTEM_SHA256}"
        )
    return boot


def compose() -> None:
    boot = verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for name in FILES:
        shutil.copy2(OFFICIAL / name, OUT / name)
    (OUT / "boot.img").write_bytes(boot)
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
            "source": (
                "exact V42 ZIP member"
                if name in {"boot.img", "system.img"}
                else "exact official stock"
            ),
        }
    manifest = {
        "build": "y2-v49-full-stock-v42-boot-system-pair",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "package_kind": "complete 13-file Y2 firmware pairwise-interaction package",
        "composition": {
            "boot.img": "exact boot.img from the verified original V42 ZIP",
            "system.img": "exact system.img from the verified original V42 ZIP",
            "all_other_required_files": "exact official Y2 v3.1.7-20260601 stock files",
            "changed_files_vs_official": ["boot.img", "system.img"],
        },
        "prior_physical_results": {
            "v46_v42_boot_only": "complete normal-stock gate passed",
            "v47_v42_system_only": (
                "stock UI readiness failed; timeout, sleep/wake, USB, and long-power "
                "worked after the USB-off UI handoff"
            ),
            "v48_v42_lk_only": "complete normal-stock gate passed",
        },
        "inference_boundary": (
            "V49 tests whether the intended V42 boot-init and system pair is sufficient "
            "for the clean power/USB failure while LK and recovery remain official."
        ),
        "physical_boundary": (
            "Require a newly restored and passing official-stock baseline first. Run only "
            "the no-button stock UI/power/USB gate, stop at the first failure, and do not "
            "run Rockbox or another alternate route."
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
                "# Y2 V49 Full Stock with V42 Boot+System Pair",
                "",
                "This complete firmware ZIP uses exact V42 `boot.img` and `system.img`.",
                "Every other required file, including LK and recovery, is exact official stock.",
                "",
                "Use only manual SP Flash Tool **Download Only** after a complete passing",
                "official-stock baseline. Run only the normal no-button stock gate and stop",
                "at the first failure. Never use automatic Format All or an alternate route.",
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
                "v42_system_sha256": sha256(OUT / "system.img"),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
