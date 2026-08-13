#!/usr/bin/env python3
"""Verify the Mac-local Y2 source, inputs, tools, updater, and container."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "config/y2-mac-inputs-v93.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def output(*command: str, cwd: Path | None = None) -> str:
    return subprocess.check_output(
        command, cwd=cwd, text=True, stderr=subprocess.STDOUT
    ).strip()


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, passed: bool, detail: object) -> None:
        checks.append((name, bool(passed), str(detail)))

    expected_parent = manifest["canonical_source"]["parent_commit"]
    expected_rockbox = manifest["canonical_source"]["rockbox_commit"]
    check("parent commit", output("git", "rev-parse", "HEAD", cwd=ROOT) == expected_parent, expected_parent)
    rockbox = ROOT / "11_rockbox_android/rockbox-y1"
    check("Rockbox commit", output("git", "rev-parse", "HEAD", cwd=rockbox) == expected_rockbox, expected_rockbox)

    for name, record in manifest["firmware"].items():
        path = ROOT / record["path"]
        valid = path.is_file() and path.stat().st_size == record["bytes"]
        valid = valid and sha256(path) == record["sha256"]
        check(name, valid, record["path"])

    signing = manifest["android_signing"]
    signing_key = ROOT / signing["preserved_key_path"]
    check(
        "preserved Android signing key",
        signing_key.is_file()
        and sha256(signing_key) == signing["preserved_key_sha256"],
        signing["preserved_key_path"],
    )

    updater = manifest["mac_updater"]
    app = Path(updater["installed_app"])
    check("Mac updater installed", app.is_dir(), app)
    if app.is_dir():
        version = output("defaults", "read", str(app / "Contents/Info"), "CFBundleShortVersionString")
        check("Mac updater version", version == updater["version"], version)
        gatekeeper = subprocess.run(
            ["spctl", "--assess", "--type", "execute", str(app)],
            capture_output=True,
            text=True,
        )
        check("Mac updater notarization", gatekeeper.returncode == 0, "spctl accepted" if gatekeeper.returncode == 0 else gatekeeper.stderr.strip())

    required_commands = {
        "brew": shutil.which("brew"),
        "docker": shutil.which("docker"),
        "dos2unix": shutil.which("dos2unix"),
        "gmake": shutil.which("gmake"),
        "gsed": shutil.which("gsed"),
        "gsha256sum": shutil.which("gsha256sum"),
        "img2simg": shutil.which("img2simg"),
        "rsync": shutil.which("rsync"),
        "simg2img": shutil.which("simg2img"),
    }
    e2fs = Path("/opt/homebrew/opt/e2fsprogs")
    required_commands["debugfs"] = str(e2fs / "sbin/debugfs") if (e2fs / "sbin/debugfs").is_file() else None
    required_commands["e2fsck"] = str(e2fs / "sbin/e2fsck") if (e2fs / "sbin/e2fsck").is_file() else None
    for name, path in required_commands.items():
        check(f"tool {name}", bool(path), path or "missing")

    jdk = Path("/opt/homebrew/opt/openjdk@17/bin/java")
    check("native Java 17", jdk.is_file(), jdk)
    try:
        docker_info = output("docker", "info", "--format", "{{.ServerVersion}} {{.Architecture}}")
        check("Docker engine", True, docker_info)
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        check("Docker engine", False, error)
    image = subprocess.run(
        ["docker", "image", "inspect", "y2-legacy-android:20260804"],
        capture_output=True,
    )
    check("legacy Android image", image.returncode == 0, "y2-legacy-android:20260804")

    container = manifest["legacy_container"]
    container_archive = Path(container["offline_archive"])
    archive_valid = (
        container_archive.is_file()
        and container_archive.stat().st_size == container["offline_archive_bytes"]
        and sha256(container_archive) == container["offline_archive_sha256"]
    )
    check("offline container archive", archive_valid, container_archive)

    for name, record in manifest["legacy_toolchain_archives"].items():
        path = Path(record["path"])
        check(name, path.is_file() and sha256(path) == record["sha256"], path)

    width = max(len(name) for name, _, _ in checks)
    for name, passed, detail in checks:
        print(f"{'PASS' if passed else 'FAIL'}  {name:<{width}}  {detail}")
    failed = [name for name, passed, _ in checks if not passed]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
