#!/usr/bin/env python3
"""Create and compare read-only Beta v1.2.0 user-data snapshots.

The tool only reads the two mounted Y2 storage volumes. Snapshot and comparison
reports must be written outside those volumes so the evidence process cannot
change the data it is measuring.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable


SCHEMA_VERSION = 1
TOOL_NAME = "y2-beta2-user-data-preservation"
ROOT_LABELS = ("internal", "external")
THEME_DIRECTORIES = ("themes", "wps", "fonts", "icons", "backdrops")
SELECTED_THEME_KEYS = (
    "theme",
    "wps",
    "sbs",
    "fms",
    "font",
    "backdrop",
    "iconset",
    "viewers iconset",
)
AUDIO_EXTENSIONS = frozenset(
    {
        ".aac", ".ac3", ".adx", ".aif", ".aiff", ".alac", ".ape",
        ".ay", ".flac", ".gbs", ".hes", ".it", ".kss", ".m4a",
        ".m4b", ".mka", ".mod", ".mp1", ".mp2", ".mp3", ".mpa",
        ".mpc", ".nsf", ".nsfe", ".oga", ".ogg", ".opus", ".s3m",
        ".sap", ".sid", ".spc", ".tta", ".vgm", ".vgz", ".wav",
        ".wma", ".wv", ".xm",
    }
)
THEME_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]*$")


class PreservationError(RuntimeError):
    """Raised when a snapshot cannot prove the required preservation gate."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_root(path: Path, label: str) -> Path:
    resolved = path.resolve()
    if not resolved.is_dir():
        raise PreservationError(f"{label} root is not a directory: {path}")
    return resolved


def is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def validate_output_path(output: Path, roots: dict[str, Path]) -> Path:
    resolved = output.expanduser().resolve(strict=False)
    for label, root in roots.items():
        if is_within(resolved, root):
            raise PreservationError(
                f"output must be outside the mounted {label} root: {resolved}"
            )
    resolved.parent.mkdir(parents=True, exist_ok=True)
    return resolved


def validate_theme_name(name: str) -> str:
    if not THEME_NAME_RE.fullmatch(name):
        raise PreservationError(f"unsafe theme name: {name!r}")
    return name


def walk_regular_files(root: Path) -> Iterable[Path]:
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        directory_path = Path(directory)
        for name in list(dirnames):
            child = directory_path / name
            if child.is_symlink():
                raise PreservationError(f"symbolic-link directory is not supported: {child}")
        for name in filenames:
            child = directory_path / name
            if child.is_symlink() or not child.is_file():
                raise PreservationError(f"non-regular file is not supported: {child}")
            yield child


def parse_config(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        normalized = key.strip().lower()
        if normalized in SELECTED_THEME_KEYS:
            values[normalized] = value.strip()
    return values


def infer_selected_theme(values: dict[str, str]) -> str | None:
    for key in ("theme", "wps"):
        value = values.get(key, "").strip()
        if value and value != "-":
            return Path(value).stem
    return None


def add_file(
    entries: dict[tuple[str, str], dict[str, object]],
    root_label: str,
    root: Path,
    path: Path,
    category: str,
) -> None:
    relative = path.relative_to(root).as_posix()
    key = (root_label, relative)
    if key not in entries:
        entries[key] = {
            "root": root_label,
            "path": relative,
            "size": path.stat().st_size,
            "sha256": sha256_file(path),
            "categories": [],
        }
    categories = entries[key]["categories"]
    if not isinstance(categories, list):
        raise PreservationError(f"invalid internal category state for {relative}")
    if category not in categories:
        categories.append(category)
        categories.sort()


def collect_files(
    roots: dict[str, Path], rockbox_root_label: str
) -> tuple[list[dict[str, object]], dict[str, object]]:
    entries: dict[tuple[str, str], dict[str, object]] = {}

    for root_label, root in roots.items():
        for path in walk_regular_files(root):
            relative_parts = path.relative_to(root).parts
            in_rockbox_tree = bool(relative_parts) and relative_parts[0].casefold() == ".rockbox"
            in_music_tree = any(part.casefold() == "music" for part in relative_parts[:-1])
            if not in_rockbox_tree and (
                in_music_tree or path.suffix.lower() in AUDIO_EXTENSIONS
            ):
                add_file(entries, root_label, root, path, "music")

    rockbox_root = roots[rockbox_root_label]
    rockbox_dir = rockbox_root / ".rockbox"
    config = rockbox_dir / "config.cfg"
    if config.is_file():
        add_file(entries, rockbox_root_label, rockbox_root, config, "settings")

    if rockbox_dir.is_dir():
        for database in sorted(rockbox_dir.glob("database*.tcd")):
            if database.is_symlink() or not database.is_file():
                raise PreservationError(f"invalid database file: {database}")
            add_file(entries, rockbox_root_label, rockbox_root, database, "database")

        for directory_name in THEME_DIRECTORIES:
            directory = rockbox_dir / directory_name
            if not directory.exists():
                continue
            if directory.is_symlink() or not directory.is_dir():
                raise PreservationError(f"invalid theme directory: {directory}")
            for asset in walk_regular_files(directory):
                add_file(
                    entries,
                    rockbox_root_label,
                    rockbox_root,
                    asset,
                    "theme-assets",
                )

    selected_values = parse_config(config)
    selected = {
        "root": rockbox_root_label,
        "config_path": ".rockbox/config.cfg",
        "name": infer_selected_theme(selected_values),
        "values": selected_values,
    }
    return [entries[key] for key in sorted(entries)], selected


def count_categories(files: Iterable[dict[str, object]]) -> dict[str, int]:
    counts = {name: 0 for name in ("music", "database", "settings", "theme-assets")}
    for entry in files:
        for category in entry.get("categories", []):
            counts[str(category)] = counts.get(str(category), 0) + 1
    return counts


def create_snapshot(
    internal_root: Path,
    external_root: Path,
    rockbox_root_label: str,
    expected_selected_theme: str,
    required_themes: list[str],
) -> dict[str, object]:
    if rockbox_root_label not in ROOT_LABELS:
        raise PreservationError(f"invalid Rockbox root label: {rockbox_root_label}")
    expected_selected_theme = validate_theme_name(expected_selected_theme)
    required_themes = [validate_theme_name(name) for name in required_themes]
    if not required_themes:
        raise PreservationError("at least one installed third-party theme is required")

    roots = {
        "internal": validate_root(internal_root, "internal"),
        "external": validate_root(external_root, "external"),
    }
    if roots["internal"] == roots["external"]:
        raise PreservationError("internal and external roots must be different")

    files, selected = collect_files(roots, rockbox_root_label)
    counts = count_categories(files)
    if counts["music"] < 1:
        raise PreservationError("no music files found on either mounted volume")
    if counts["settings"] != 1:
        raise PreservationError("Rockbox config.cfg is missing")

    rockbox_root = roots[rockbox_root_label]
    rb_dir = rockbox_root / ".rockbox"
    if not (rb_dir / "database_idx.tcd").is_file():
        raise PreservationError("complete database index database_idx.tcd is missing")
    if not any(rb_dir.glob("database_[0-9]*.tcd")):
        raise PreservationError("complete database payload files are missing")

    installed = {
        path.stem.casefold(): path.stem
        for path in (rb_dir / "themes").glob("*.cfg")
        if path.is_file()
    }
    missing_themes = [name for name in required_themes if name.casefold() not in installed]
    if missing_themes:
        raise PreservationError(
            "required installed themes are missing: " + ", ".join(missing_themes)
        )
    if str(selected.get("name") or "").casefold() != expected_selected_theme.casefold():
        raise PreservationError(
            f"selected theme is {selected.get('name')!r}, expected {expected_selected_theme!r}"
        )

    return {
        "schema_version": SCHEMA_VERSION,
        "tool": TOOL_NAME,
        "root_roles": {"rockbox": rockbox_root_label},
        "requirements": {
            "expected_selected_theme": expected_selected_theme,
            "installed_third_party_themes": sorted(required_themes, key=str.casefold),
        },
        "source_roots": {label: str(path) for label, path in roots.items()},
        "selected_theme": selected,
        "category_counts": counts,
        "files": files,
    }


def validate_snapshot_document(snapshot: dict[str, object]) -> None:
    if snapshot.get("schema_version") != SCHEMA_VERSION or snapshot.get("tool") != TOOL_NAME:
        raise PreservationError("snapshot schema or tool identity is not supported")
    root_roles = snapshot.get("root_roles")
    if not isinstance(root_roles, dict) or root_roles.get("rockbox") not in ROOT_LABELS:
        raise PreservationError("snapshot has an invalid Rockbox root role")
    requirements = snapshot.get("requirements")
    if (
        not isinstance(requirements, dict)
        or not isinstance(requirements.get("expected_selected_theme"), str)
        or not isinstance(requirements.get("installed_third_party_themes"), list)
        or not requirements.get("installed_third_party_themes")
    ):
        raise PreservationError("snapshot requirements are missing")
    files = snapshot.get("files")
    if not isinstance(files, list) or not files:
        raise PreservationError("snapshot file manifest is empty")
    seen: set[tuple[str, str]] = set()
    for entry in files:
        if not isinstance(entry, dict):
            raise PreservationError("snapshot contains a malformed file entry")
        key = (str(entry.get("root")), str(entry.get("path")))
        if key[0] not in ROOT_LABELS or not key[1] or key in seen:
            raise PreservationError(f"snapshot contains an invalid file identity: {key}")
        if Path(key[1]).is_absolute() or ".." in Path(key[1]).parts:
            raise PreservationError(f"snapshot contains an unsafe relative path: {key[1]}")
        size = entry.get("size")
        digest = entry.get("sha256")
        categories = entry.get("categories")
        if not isinstance(size, int) or size < 0:
            raise PreservationError(f"snapshot contains an invalid size: {key}")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise PreservationError(f"snapshot contains an invalid SHA-256: {key}")
        if (
            not isinstance(categories, list)
            or not categories
            or any(
                category not in ("music", "database", "settings", "theme-assets")
                for category in categories
            )
        ):
            raise PreservationError(f"snapshot contains invalid categories: {key}")
        seen.add(key)


def compare_snapshot(
    snapshot: dict[str, object], internal_root: Path, external_root: Path
) -> dict[str, object]:
    validate_snapshot_document(snapshot)
    roots = {
        "internal": validate_root(internal_root, "internal"),
        "external": validate_root(external_root, "external"),
    }
    if roots["internal"] == roots["external"]:
        raise PreservationError("internal and external roots must be different")

    rockbox_root_label = str(snapshot["root_roles"]["rockbox"])
    current_files, current_selected = collect_files(roots, rockbox_root_label)
    before = {
        (str(entry["root"]), str(entry["path"])): entry
        for entry in snapshot["files"]
    }
    current = {
        (str(entry["root"]), str(entry["path"])): entry for entry in current_files
    }

    missing = []
    changed = []
    category_failures: dict[str, int] = {}
    for key, expected in before.items():
        observed = current.get(key)
        categories = [str(item) for item in expected.get("categories", [])]
        if observed is None:
            missing.append({"root": key[0], "path": key[1], "categories": categories})
            for category in categories:
                category_failures[category] = category_failures.get(category, 0) + 1
            continue
        if (
            observed.get("size") != expected.get("size")
            or observed.get("sha256") != expected.get("sha256")
        ):
            changed.append(
                {
                    "root": key[0],
                    "path": key[1],
                    "categories": categories,
                    "before_size": expected.get("size"),
                    "after_size": observed.get("size"),
                    "before_sha256": expected.get("sha256"),
                    "after_sha256": observed.get("sha256"),
                }
            )
            for category in categories:
                category_failures[category] = category_failures.get(category, 0) + 1

    added = [
        {"root": key[0], "path": key[1]}
        for key in sorted(set(current) - set(before))
    ]
    before_selected = snapshot.get("selected_theme")
    selected_preserved = current_selected == before_selected
    if not selected_preserved:
        category_failures["selected-theme"] = 1

    categories = {
        category: {
            "preserved": category_failures.get(category, 0) == 0,
            "failure_count": category_failures.get(category, 0),
        }
        for category in (
            "music", "database", "settings", "selected-theme", "theme-assets"
        )
    }
    preserved = not missing and not changed and selected_preserved
    return {
        "schema_version": SCHEMA_VERSION,
        "tool": TOOL_NAME,
        "status": "pass" if preserved else "fail",
        "preserved": preserved,
        "before_file_count": len(before),
        "after_file_count": len(current),
        "missing_files": missing,
        "changed_files": changed,
        "added_files": added,
        "selected_theme_before": before_selected,
        "selected_theme_after": current_selected,
        "categories": categories,
        "device_accessed": False,
        "storage_modified": False,
    }


def write_json(path: Path, document: dict[str, object]) -> None:
    try:
        with path.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(document, indent=2, sort_keys=True) + "\n")
    except FileExistsError as exc:
        raise PreservationError(
            f"evidence output already exists and will not be replaced: {path}"
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    snapshot = subparsers.add_parser("snapshot", help="record the pre-update state")
    snapshot.add_argument("--internal-root", type=Path, required=True)
    snapshot.add_argument("--external-root", type=Path, required=True)
    snapshot.add_argument("--rockbox-root", choices=ROOT_LABELS, required=True)
    snapshot.add_argument("--expected-selected-theme", required=True)
    snapshot.add_argument("--require-theme", action="append", required=True)
    snapshot.add_argument("--output", type=Path, required=True)

    compare = subparsers.add_parser("compare", help="compare mounted volumes to a snapshot")
    compare.add_argument("--before", type=Path, required=True)
    compare.add_argument("--internal-root", type=Path, required=True)
    compare.add_argument("--external-root", type=Path, required=True)
    compare.add_argument("--output", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        roots = {
            "internal": validate_root(args.internal_root, "internal"),
            "external": validate_root(args.external_root, "external"),
        }
        output = validate_output_path(args.output, roots)
        if args.command == "snapshot":
            document = create_snapshot(
                roots["internal"],
                roots["external"],
                args.rockbox_root,
                args.expected_selected_theme,
                args.require_theme,
            )
            write_json(output, document)
            print(json.dumps({
                "status": "snapshot-created",
                "output": str(output),
                "file_count": len(document["files"]),
                "category_counts": document["category_counts"],
                "device_accessed": False,
                "storage_modified": False,
            }, indent=2, sort_keys=True))
            return 0

        snapshot = json.loads(args.before.read_text(encoding="utf-8"))
        before_path = args.before.expanduser().resolve()
        if output == before_path:
            raise PreservationError("comparison output must not replace the before snapshot")
        document = compare_snapshot(snapshot, roots["internal"], roots["external"])
        document["before_snapshot"] = {
            "path": str(before_path),
            "sha256": sha256_file(before_path),
        }
        write_json(output, document)
        print(json.dumps({
            "status": document["status"],
            "output": str(output),
            "missing": len(document["missing_files"]),
            "changed": len(document["changed_files"]),
            "device_accessed": False,
            "storage_modified": False,
        }, indent=2, sort_keys=True))
        return 0 if document["preserved"] else 1
    except (OSError, ValueError, json.JSONDecodeError, PreservationError) as exc:
        print(f"preservation evidence error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
