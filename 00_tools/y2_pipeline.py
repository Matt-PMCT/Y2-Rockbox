#!/usr/bin/env python3
"""Manifest-driven Mac entry point for Y2 builds and platform packages."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
PROFILE_ROOT = ROOT / "config/build-profiles"
LOCKS_PATH = PROFILE_ROOT / "LOCKS.json"
PIPELINE_ROOT = ROOT / "build-intermediates/y2-pipeline"
DIST_ROOT = ROOT / "dist"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def resolve_path(value: str) -> Path:
    path = Path(os.path.expandvars(value)).expanduser()
    return path if path.is_absolute() else (ROOT / path).resolve()


def profile_path(profile_id: str) -> Path:
    if not profile_id or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-_" for c in profile_id):
        raise ValueError(f"Invalid profile id: {profile_id!r}")
    return PROFILE_ROOT / f"{profile_id}.json"


def load_profile(profile_id: str) -> tuple[dict[str, object], Path]:
    path = profile_path(profile_id)
    if not path.is_file():
        raise FileNotFoundError(f"Unknown build profile: {profile_id}")
    locks = json.loads(LOCKS_PATH.read_text(encoding="utf-8"))
    expected = locks.get("profiles", {}).get(path.name)
    actual = sha256_file(path)
    if not expected:
        raise ValueError(f"Profile is not locked in {LOCKS_PATH.relative_to(ROOT)}: {path.name}")
    if actual != expected:
        raise ValueError(
            f"Immutable profile changed: {path.name}\nexpected {expected}\nactual   {actual}\n"
            "Create a new profile for a new stock, Rockbox, or integration version."
        )
    profile = json.loads(path.read_text(encoding="utf-8"))
    if profile.get("schema_version") != 1 or profile.get("id") != profile_id:
        raise ValueError(f"Invalid profile identity or schema: {path}")
    return profile, path


def verify_hashed_file(label: str, record: dict[str, object]) -> Path:
    path = resolve_path(str(record["path"]))
    if not path.is_file():
        raise FileNotFoundError(f"Missing {label}: {path}")
    actual = sha256_file(path)
    expected = str(record["sha256"]).lower()
    if actual != expected:
        raise ValueError(f"{label} SHA-256 mismatch: {actual} != {expected}")
    return path


def git_head(path: Path) -> str:
    return subprocess.check_output(
        ["git", "-C", str(path), "rev-parse", "HEAD"], text=True
    ).strip()


def updater_dir(profile: dict[str, object]) -> Path:
    override = os.environ.get("Y2_UPDATER_DIR")
    value = override or str(profile["packaging"]["updater_dir"])  # type: ignore[index]
    path = resolve_path(value)
    if not (path / "MTK_AllInOne_DA.bin").is_file():
        raise FileNotFoundError(f"Updater Download Agent is missing: {path}")
    return path


def validate_profile(profile: dict[str, object], require_build_checkout: bool) -> None:
    components = profile["components"]  # type: ignore[index]
    verify_hashed_file("stock input", components["stock"])  # type: ignore[index]
    integration_base = components.get("integration_base")  # type: ignore[union-attr]
    if integration_base:
        verify_hashed_file("integration base", integration_base)
    updater_dir(profile)
    canonical = profile["canonical"]  # type: ignore[index]
    if canonical["mode"] == "prebuilt-qualified":  # type: ignore[index]
        source = resolve_path(str(canonical["windows_source"]))  # type: ignore[index]
        if not source.is_file():
            raise FileNotFoundError(f"Canonical source is missing: {source}")
        expected = str(canonical["expected_sha256"]).lower()  # type: ignore[index]
        if sha256_file(source) != expected:
            raise ValueError("Canonical prebuilt source hash does not match its profile")
    elif canonical["mode"] != "source-build":  # type: ignore[index]
        raise ValueError(f"Unsupported canonical mode: {canonical['mode']}")  # type: ignore[index]

    if require_build_checkout:
        expected_parent = str(components["spyce_integration"]["revision"])  # type: ignore[index]
        expected_rockbox = str(components["rockbox"]["revision"])  # type: ignore[index]
        if git_head(ROOT) != expected_parent:
            raise ValueError(f"Parent checkout is not profile revision {expected_parent}")
        rockbox = ROOT / "11_rockbox_android/rockbox-y1"
        if git_head(rockbox) != expected_rockbox:
            raise ValueError(f"Rockbox checkout is not profile revision {expected_rockbox}")


def inventory_zip(path: Path) -> list[dict[str, object]]:
    members: list[dict[str, object]] = []
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError(f"Duplicate ZIP members in {path}")
        bad = archive.testzip()
        if bad:
            raise ValueError(f"ZIP CRC failure in {bad}")
        for info in archive.infolist():
            digest = hashlib.sha256()
            with archive.open(info) as handle:
                for block in iter(lambda: handle.read(1024 * 1024), b""):
                    digest.update(block)
            members.append(
                {
                    "name": info.filename,
                    "bytes": info.file_size,
                    "sha256": digest.hexdigest(),
                }
            )
    return members


def validate_report(profile: dict[str, object]) -> dict[str, object] | None:
    canonical = profile["canonical"]  # type: ignore[index]
    report_name = canonical.get("validation_report")  # type: ignore[union-attr]
    if not report_name:
        return None
    report_path = resolve_path(str(report_name))
    report = json.loads(report_path.read_text(encoding="utf-8"))
    required = canonical.get("required_validation_status")  # type: ignore[union-attr]
    if required and report.get("status") != required:
        raise ValueError(f"Validation report status is {report.get('status')!r}, expected {required!r}")
    return {
        "path": str(report_path.relative_to(ROOT)),
        "status": report.get("status"),
        "passed": report.get("passed"),
        "total": report.get("total"),
    }


def write_receipt(profile: dict[str, object], source: Path) -> Path:
    canonical = profile["canonical"]  # type: ignore[index]
    expected = canonical.get("expected_sha256")  # type: ignore[union-attr]
    source_hash = sha256_file(source)
    if expected and source_hash != str(expected).lower():
        raise ValueError(f"Canonical artifact SHA-256 mismatch: {source_hash} != {expected}")
    receipt = {
        "schema_version": 1,
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "profile_id": profile["id"],
        "profile_sha256": sha256_file(profile_path(str(profile["id"]))),
        "components": profile["components"],
        "qualification": profile["qualification"],
        "canonical_windows_source": {
            "path": str(source.relative_to(ROOT)),
            "bytes": source.stat().st_size,
            "sha256": source_hash,
            "members": inventory_zip(source),
        },
        "validation": validate_report(profile),
    }
    output = PIPELINE_ROOT / str(profile["id"]) / "canonical-build.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return output


def run_build(profile: dict[str, object], dry_run: bool) -> Path:
    canonical = profile["canonical"]  # type: ignore[index]
    require_checkout = canonical["mode"] == "source-build"  # type: ignore[index]
    validate_profile(profile, require_checkout)
    command = canonical.get("build_command")  # type: ignore[union-attr]
    if command:
        resolved = [str(resolve_path(command[0])), *[str(x) for x in command[1:]]]
        print("BUILD", " ".join(resolved))
        if dry_run:
            return resolve_path(str(canonical["windows_source"]))  # type: ignore[index]
        subprocess.run(resolved, cwd=ROOT, check=True)
    source = resolve_path(str(canonical["windows_source"]))  # type: ignore[index]
    if not source.is_file():
        raise FileNotFoundError(f"Canonical Windows source was not produced: {source}")
    if not dry_run:
        receipt = write_receipt(profile, source)
        print(f"CANONICAL {receipt}")
    return source


def atomic_copy(source: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        shutil.copy2(source, temp)
        os.replace(temp, output)
    finally:
        temp.unlink(missing_ok=True)


def package_windows(profile: dict[str, object], source: Path, dry_run: bool) -> Path:
    filename = str(profile["packaging"]["windows_filename"])  # type: ignore[index]
    output = DIST_ROOT / str(profile["id"]) / "windows" / filename
    print(f"WINDOWS {source} -> {output}")
    if not dry_run:
        atomic_copy(source, output)
        if sha256_file(output) != sha256_file(source):
            raise ValueError("Windows packaging changed the canonical ZIP")
    return output


def package_mac(
    profile: dict[str, object], source: Path, source_hash: str, dry_run: bool
) -> Path:
    packaging = profile["packaging"]  # type: ignore[index]
    output_dir = DIST_ROOT / str(profile["id"]) / "mac"
    output = output_dir / str(packaging["mac_filename"])  # type: ignore[index]
    manifest = output_dir / "rom_y2.manifest.json"
    command = [
        sys.executable,
        str(ROOT / "00_tools/build_y2_mac_rom.py"),
        "--source", str(source),
        "--expected-source-sha256", source_hash,
        "--source-label", str(packaging["mac_source_label"]),  # type: ignore[index]
        "--source-physical-status", str(packaging["mac_source_physical_status"]),  # type: ignore[index]
        "--updater-dir", str(updater_dir(profile)),
        "--output", str(output),
        "--manifest", str(manifest),
    ]
    print("MAC", " ".join(command))
    if not dry_run:
        if sha256_file(source) != source_hash:
            raise ValueError("Emitted Windows ZIP changed before Mac packaging")
        subprocess.run(command, cwd=ROOT, check=True)
        expected = packaging.get("expected_mac_sha256")  # type: ignore[union-attr]
        if expected and sha256_file(output) != str(expected).lower():
            raise ValueError("Mac package differs from the profile's qualified offline artifact")
    return output


def list_profiles() -> None:
    for path in sorted(PROFILE_ROOT.glob("*.json")):
        if path.name == LOCKS_PATH.name:
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        print(f"{data['id']:<24} {data['status']:<34} {data['display_name']}")


def lock_new_profile(profile_id: str) -> None:
    path = profile_path(profile_id)
    if not path.is_file():
        raise FileNotFoundError(f"New profile file is missing: {path}")
    profile = json.loads(path.read_text(encoding="utf-8"))
    if profile.get("schema_version") != 1 or profile.get("id") != profile_id:
        raise ValueError("New profile schema/id does not match its filename")
    for field in ("display_name", "status", "components", "canonical", "packaging", "qualification"):
        if field not in profile:
            raise ValueError(f"New profile is missing required field: {field}")
    locks = json.loads(LOCKS_PATH.read_text(encoding="utf-8"))
    if path.name in locks.get("profiles", {}):
        raise ValueError(
            f"Profile is already immutable: {path.name}. Create a new profile id instead."
        )
    locks.setdefault("profiles", {})[path.name] = sha256_file(path)
    ordered = dict(sorted(locks["profiles"].items()))
    locks["profiles"] = ordered
    LOCKS_PATH.write_text(json.dumps(locks, indent=2) + "\n", encoding="utf-8")
    print(f"LOCKED {path.relative_to(ROOT)} {locks['profiles'][path.name]}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build canonical Y2 firmware on the Mac, then emit Windows and Mac packages."
    )
    parser.add_argument(
        "action",
        choices=(
            "list",
            "lock-new-profile",
            "verify",
            "build",
            "package-windows",
            "package-mac",
            "all",
        ),
    )
    parser.add_argument("--profile", help="Immutable profile id under config/build-profiles")
    parser.add_argument("--dry-run", action="store_true", help="Print commands and destinations without writing outputs")
    args = parser.parse_args()
    if args.action == "list":
        list_profiles()
        return 0
    if not args.profile:
        parser.error("--profile is required for this action")
    if args.action == "lock-new-profile":
        lock_new_profile(args.profile)
        return 0

    profile, path = load_profile(args.profile)
    canonical = profile["canonical"]  # type: ignore[index]
    require_checkout = canonical["mode"] == "source-build"  # type: ignore[index]
    validate_profile(profile, require_checkout)
    print(f"PROFILE {path.relative_to(ROOT)} ({sha256_file(path)})")
    if args.action == "verify":
        print("VERIFIED")
        return 0

    if args.action in {"build", "all"}:
        source = run_build(profile, args.dry_run)
    else:
        source = resolve_path(str(canonical["windows_source"]))  # type: ignore[index]
        if not source.is_file():
            raise FileNotFoundError(f"Build the canonical source first: {source}")
        if not args.dry_run:
            write_receipt(profile, source)

    canonical_hash = sha256_file(source)
    windows_output: Path | None = None
    if args.action in {"package-windows", "package-mac", "all"}:
        windows_output = package_windows(profile, source, args.dry_run)
    if args.action in {"package-mac", "all"}:
        assert windows_output is not None
        package_mac(profile, windows_output, canonical_hash, args.dry_run)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, ValueError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(2)
