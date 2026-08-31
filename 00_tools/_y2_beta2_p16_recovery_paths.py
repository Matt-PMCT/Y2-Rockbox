#!/usr/bin/env python3
"""Locked workspace paths and identities for the Beta V2 P16 recovery gate."""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def workspace_root() -> Path:
    override = os.environ.get("Y2_P16_WORKSPACE")
    if override:
        candidate = Path(override).expanduser().resolve()
        if (candidate / "y2-rbox-toolchains").is_dir():
            return candidate
        raise RuntimeError(f"Y2_P16_WORKSPACE is not the Y2 workspace: {candidate}")
    candidates = (ROOT.parent, ROOT.parent.parent)
    for candidate in candidates:
        if (candidate / "y2-rbox-toolchains").is_dir() and (candidate / "y2-rbox").is_dir():
            return candidate
    raise RuntimeError("Could not locate the Y2 workspace root")


WORKSPACE = workspace_root()
TOOLCHAINS = WORKSPACE / "y2-rbox-toolchains"
PRIMARY_REPO = WORKSPACE / "y2-rbox"
P15_WORKTREE = WORKSPACE / "agent-worktrees/P15-stock-overlay-final"
UPDATER_VENV = TOOLCHAINS / "innioasis-readback-venv"
UPDATER_PYTHON = UPDATER_VENV / "bin/python"

STOCK_PACKAGE = Path(os.environ.get(
    "Y2_P16_STOCK_PACKAGE",
    str(PRIMARY_REPO / "local-inputs/recovery/y2-official-stock-v3.1.7-20260601-full.zip"),
)).expanduser().resolve()
STOCK_PACKAGE_SHA256 = "ad9b935f8c1e3914821e7c3759c6030d093dfb791e7e4c8dbccae15cd79b1306"
STOCK_MANIFEST = ROOT / "config/y2-beta2-bluetooth-official-stock-baseline-guarded-writer-package-manifest.json"
STOCK_MANIFEST_SHA256 = "36c8fbf84871aea7d3a56c2d4fa7982b89de953a2357377713ce632d92c9be28"
STOCK_SCATTER_SHA256 = "e5fe03e9f3219cc9b5ead27892f2ddb722acc16adce3306d27feb87893cd977e"

ACCEPTED_PACKAGE = Path(os.environ.get(
    "Y2_P16_ACCEPTED_PACKAGE",
    str(P15_WORKTREE / "build-intermediates/beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip"),
)).expanduser().resolve()
ACCEPTED_PACKAGE_SHA256 = "d6c9319550b681db007ca0bd86f0ae4fa998b8b54e57db0d66796deb87983ba5"
ACCEPTED_MANIFEST = ROOT / "config/y2-beta2-p15-stock-overlay-regression-v3-guarded-writer-package-manifest.json"
ACCEPTED_MANIFEST_SHA256 = "d5520f8b27a7a7eaed91d3603f6da7039eaf603c6d0f113208aceb9f4ecb7519"
ACCEPTED_SYSTEM_RAW = Path(os.environ.get(
    "Y2_P16_ACCEPTED_SYSTEM_RAW",
    str(P15_WORKTREE / "build-intermediates/beta2-p14-boot-presentation-v8-system/system.raw.img"),
)).expanduser().resolve()
ACCEPTED_SYSTEM_RAW_SHA256 = "d539b740039d5da938098787a60fef28b3609788a7ef60e1cac4749bbdea5deb"
ACCEPTED_SYSTEM_RAW_BYTES = 859832320

SOURCE_STOCK_WRITER = TOOLCHAINS / "run_y2_v88_gate_c_flash.py"
SOURCE_STOCK_WRITER_SHA256 = "7ab27a426f8755090ce5ac2a024ecb2cd0198f855a52b54f95646c2550cb2486"
SOURCE_PROTECTED_READER = TOOLCHAINS / "read_y2_current_protected_ranges.py"
SOURCE_PROTECTED_READER_SHA256 = "af937adeaa515a5360f44808628f899d06387ab3cb95a5b0aa4c62f9331c70a9"


def ensure_updater_python() -> None:
    """Re-exec inside the proven Python 3.10 updater environment."""
    if Path(sys.prefix).resolve() == UPDATER_VENV.resolve():
        if sys.version_info[:2] != (3, 10):
            raise RuntimeError(f"updater environment version drifted: {sys.version}")
        return
    if not UPDATER_PYTHON.is_file() or not os.access(UPDATER_PYTHON, os.X_OK):
        raise RuntimeError(f"missing proven updater Python: {UPDATER_PYTHON}")
    os.execv(str(UPDATER_PYTHON), [str(UPDATER_PYTHON), "-B", *sys.argv])


def require_file(path: Path, expected: str, label: str) -> None:
    if not path.is_file():
        raise RuntimeError(f"Missing {label}: {path}")
    actual = sha256_file(path)
    if actual != expected:
        raise RuntimeError(f"{label} hash mismatch: {actual}")


def verify_all_inputs() -> dict[str, str]:
    locked = (
        (STOCK_PACKAGE, STOCK_PACKAGE_SHA256, "official Stock package"),
        (STOCK_MANIFEST, STOCK_MANIFEST_SHA256, "official Stock package manifest"),
        (ACCEPTED_PACKAGE, ACCEPTED_PACKAGE_SHA256, "accepted P15 package"),
        (ACCEPTED_MANIFEST, ACCEPTED_MANIFEST_SHA256, "accepted P15 package manifest"),
        (ACCEPTED_SYSTEM_RAW, ACCEPTED_SYSTEM_RAW_SHA256, "accepted P15 raw system image"),
        (SOURCE_STOCK_WRITER, SOURCE_STOCK_WRITER_SHA256, "proven single-process Stock writer"),
        (SOURCE_PROTECTED_READER, SOURCE_PROTECTED_READER_SHA256, "protected-range reader"),
    )
    for path, expected, label in locked:
        require_file(path, expected, label)
    if ACCEPTED_SYSTEM_RAW.stat().st_size != ACCEPTED_SYSTEM_RAW_BYTES:
        raise RuntimeError("accepted P15 raw system image size drifted")
    return {label: expected for _path, expected, label in locked}
