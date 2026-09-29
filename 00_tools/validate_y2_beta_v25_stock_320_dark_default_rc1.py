#!/usr/bin/env python3
"""Offline validation for the RC6-qualified V2.5 dark-default candidate."""

from __future__ import annotations

import hashlib
import json
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
BUILD_ID = "beta-v2.5-stock-3.2.0-dark-default-rc1"
PACKAGE = ROOT / f"build-intermediates/Y2-Rockbox-Beta-v0.2.5-{BUILD_ID}-TEST-ONLY.zip"
BASE = WORKSPACE / "V2.5/archive/pre-dark-default-e704/Y2-v2.5-MAC.zip"
REPORT = ROOT / f"build-intermediates/{BUILD_ID}/offline-validation.json"
EXPECTED_PACKAGE_SHA256 = "15d9aa49bc6e16184b842a2f35b22be3a80a81fa348e287013f135589ed7389a"
EXPECTED_BASE_SHA256 = "e704f01b6fc9c6a7f6fcb555308a6c889affee9d1e0b0c8cc01277af2c75e3c4"
EXPECTED_RAW_SHA256 = "0ce35f6b18a7a4df9559db77684bcf6b6736ae8b2c678ff3c01aff3795593a5d"
EXPECTED_NATIVE_SHA256 = "9b449058cf32873f6b0f3ce9269ac0d4c2ff05b3217b945c1b946123710e299c"
MEMBERS = ["MT6582_Android_scatter.txt", "lk.bin", "boot.img", "recovery.img",
           "logo.bin", "system.img", "UPDATE-MANIFEST.json", "SHA256SUMS.txt"]
UNCHANGED = MEMBERS[:5]
DARK_TOKENS = (
    b"wps: /.rockbox/wps/MacClassic-Dark.wps",
    b"backdrop: /.rockbox/backdrops/MacClassic480-Dark.bmp",
    b"foreground color: FFFFFF", b"background color: 000000",
    b"ui viewport: 6,3,468,354,1,FFFFFF,000000",
)
LIGHT_TOKENS = (
    b"wps: /.rockbox/wps/MacClassic.wps",
    b"backdrop: /.rockbox/backdrops/MacClassic480.bmp",
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> int:
    checks: dict[str, object] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    check("locked_archives",
          file_sha256(PACKAGE) == EXPECTED_PACKAGE_SHA256
          and file_sha256(BASE) == EXPECTED_BASE_SHA256,
          {"package": file_sha256(PACKAGE), "base": file_sha256(BASE)})
    with zipfile.ZipFile(PACKAGE) as candidate, zipfile.ZipFile(BASE) as base:
        names = candidate.namelist()
        payloads = {name: candidate.read(name) for name in names}
        base_payloads = {name: base.read(name) for name in base.namelist()}
        manifest = json.loads(payloads["UPDATE-MANIFEST.json"])
        check("archive_contract",
              candidate.testzip() is None and names == MEMBERS
              and len(names) == len(set(names)), names)
        check("qualified_delta",
              all(payloads[name] == base_payloads[name] for name in UNCHANGED)
              and payloads["system.img"] != base_payloads["system.img"],
              {"unchanged": UNCHANGED, "changed": ["system.img"]})
        expected_sums = "".join(
            f"{sha256(payloads[name])}  {name}\n" for name in sorted(MEMBERS[:6])
        ).encode("ascii")
        check("embedded_hashes", payloads["SHA256SUMS.txt"] == expected_sums,
              sha256(payloads["SHA256SUMS.txt"]))
        check("manifest_safety",
              manifest.get("status") == "QUALIFICATION CANDIDATE - NOT FOR PUBLICATION"
              and manifest.get("publication_authorized") is False
              and manifest.get("build_identity", {}).get("build_id") == BUILD_ID
              and manifest.get("dark_default_rc1", {}).get("config_version_changed") is False
              and manifest.get("dark_default_rc1", {}).get("boot_route_changed") is False
              and manifest.get("qualified_base_delta", {}).get("changed_partitions") == ["ANDROID"]
              and set(manifest.get("enabled_partitions", {})) ==
                  {"UBOOT", "BOOTIMG", "RECOVERY", "LOGO", "ANDROID"},
              {"status": manifest.get("status"),
               "delta": manifest.get("qualified_base_delta")})

        with tempfile.TemporaryDirectory(prefix="y2-dark-default-") as temporary:
            temp = Path(temporary)
            sparse = temp / "system.img"
            raw = temp / "system.raw.img"
            apk = temp / "Rockbox.apk"
            sparse.write_bytes(payloads["system.img"])
            subprocess.run(["simg2img", str(sparse), str(raw)], check=True)
            subprocess.run(["/opt/homebrew/opt/e2fsprogs/sbin/debugfs", "-R",
                            f"dump /app/Rockbox.apk {apk}", str(raw)], check=True,
                           capture_output=True, text=True)
            check("decoded_system",
                  raw.stat().st_size == 859_832_320
                  and file_sha256(raw) == EXPECTED_RAW_SHA256,
                  {"bytes": raw.stat().st_size, "sha256": file_sha256(raw)})
            with zipfile.ZipFile(apk) as built_apk:
                dex = built_apk.read("classes.dex")
                native = built_apk.read("lib/armeabi/librockbox.so")
                check("compiled_dark_default",
                      all(token in dex for token in DARK_TOKENS)
                      and not any(token in dex for token in LIGHT_TOKENS),
                      [token.decode("ascii") for token in DARK_TOKENS])
                check("native_runtime_unchanged",
                      sha256(native) == EXPECTED_NATIVE_SHA256,
                      sha256(native))

    passed = sum(bool(item["passed"]) for item in checks.values())
    result = {
        "status": "PASS" if passed == len(checks) else "FAIL",
        "passed": passed, "total": len(checks),
        "package_sha256": file_sha256(PACKAGE),
        "device_accessed": False, "publication_authorized": False,
        "checks": checks,
    }
    REPORT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "status", "passed", "total", "package_sha256", "device_accessed",
        "publication_authorized")}, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
