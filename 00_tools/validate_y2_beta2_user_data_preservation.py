#!/usr/bin/env python3
"""Offline focused validation for Beta v1.2.0 priority P09."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "00_tools/y2_beta2_preservation_snapshot.py"
SCATTER = ROOT / "04_theme_analysis/MT6582_Android_scatter_original.txt"
SERVICE = (
    ROOT
    / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxService.java"
)
BUILD_WRAPPER = ROOT / "00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"
TOOLCHAIN_CLIENTS = (
    ROOT / "00_tools/run_y2_v99_guarded_writer_offline.py",
    ROOT / "00_tools/validate_y2_v99_guarded_writer.py",
    ROOT / "00_tools/validate_y2_v99_execution_wrapper.py",
)


def load_tool():
    spec = importlib.util.spec_from_file_location("p09_preservation", TOOL)
    if spec is None or spec.loader is None:
        raise RuntimeError(TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


preservation = load_tool()


def partition_block(text: str, partition_name: str) -> str:
    marker = f"partition_name: {partition_name}"
    for block in text.split("- partition_index:"):
        if marker in block:
            return block
    raise RuntimeError(f"missing scatter partition {partition_name}")


def write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def fixture(base: Path) -> tuple[Path, Path]:
    internal = base / "internal"
    external = base / "external"
    internal.mkdir()
    external.mkdir()
    write(internal / "Music/alpha.flac", b"internal-music-alpha\n")
    write(external / "Albums/beta.mp3", b"external-music-beta\n")
    write(
        internal / ".rockbox/config.cfg",
        b"volume: -42\n"
        b"wps: /.rockbox/wps/P09-Selected.wps\n"
        b"sbs: /.rockbox/wps/P09-Selected.sbs\n"
        b"font: /.rockbox/fonts/P09-Selected.fnt\n",
    )
    write(internal / ".rockbox/database_idx.tcd", b"database-index\n")
    write(internal / ".rockbox/database_0.tcd", b"database-payload\n")
    write(internal / ".rockbox/database_tmp.tcd", b"recoverable-temp-payload\n")
    write(internal / ".rockbox/themes/P09-Selected.cfg", b"wps: P09-Selected.wps\n")
    write(
        internal / ".rockbox/themes/P09-ThirdParty.cfg",
        b"wps: P09-ThirdParty.wps\n",
    )
    write(internal / ".rockbox/wps/P09-Selected.wps", b"selected-wps\n")
    write(internal / ".rockbox/wps/P09-Selected.sbs", b"selected-sbs\n")
    write(internal / ".rockbox/wps/P09-ThirdParty.wps", b"third-party-wps\n")
    write(internal / ".rockbox/fonts/P09-Selected.fnt", b"font-data\n")
    write(internal / ".rockbox/icons/P09-ThirdParty.bmp", b"icon-data\n")
    write(internal / ".rockbox/backdrops/P09-ThirdParty.bmp", b"backdrop-data\n")
    return internal, external


def main() -> None:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    scatter = SCATTER.read_text(encoding="utf-8")
    fat = partition_block(scatter, "FAT")
    userdata = partition_block(scatter, "USRDATA")
    check(
        "fat_partition_is_not_downloaded",
        "file_name: fat_sparse.img" in fat
        and "is_download: false" in fat
        and "operation_type: INVISIBLE" in fat
        and "is_download: true" in userdata,
        "Rockbox/user-visible storage is a separate non-download FAT partition",
    )

    service = SERVICE.read_text(encoding="utf-8")
    check(
        "user_config_ownership_contract",
        "boolean shouldWrite = generated && !current;" in service
        and "boolean shouldWrite = !current;" not in service,
        "only an outdated Y2-generated config can be replaced",
    )
    check(
        "database_payload_preservation_contract",
        "if (size > 12L)" in service
        and "reason=recoverable-payload" in service
        and "action=delete-empty-temp" in service,
        "payload-bearing database temp files are preserved",
    )
    extraction = service[service.index("if (doExtract)"):service.index("/* Generate or upgrade")]
    check(
        "resource_refresh_is_merge_only",
        "new FileOutputStream(file)" in extraction
        and "folder.mkdirs()" in extraction
        and ".delete()" not in extraction,
        "resource refresh creates/updates files without deleting the existing theme tree",
    )

    build_wrapper = BUILD_WRAPPER.read_text(encoding="utf-8")
    check(
        "fresh_worktree_build_output_parent",
        'mkdir -p "$(dirname "$GENERATED")"' in build_wrapper,
        "the generated Android wrapper parent is created inside a fresh worktree",
    )
    toolchain_sources = {
        path.name: path.read_text(encoding="utf-8") for path in TOOLCHAIN_CLIENTS
    }
    check(
        "nested_worktree_toolchain_resolution",
        all(
            'ROOT.parent / "y2-rbox-toolchains"' in source
            and 'ROOT.parents[1] / "y2-rbox-toolchains"' in source
            for source in toolchain_sources.values()
        ),
        {
            name: "repo-and-worktree-parent-candidates"
            for name in toolchain_sources
        },
    )

    with tempfile.TemporaryDirectory(prefix="y2-p09-validation-") as temporary:
        temp = Path(temporary)
        internal, external = fixture(temp)
        snapshot = preservation.create_snapshot(
            internal,
            external,
            "internal",
            "P09-Selected",
            ["P09-ThirdParty"],
        )
        counts = snapshot["category_counts"]
        check(
            "complete_fixture_snapshot",
            counts["music"] == 2
            and counts["settings"] == 1
            and counts["database"] == 3
            and counts["theme-assets"] == 8
            and snapshot["selected_theme"]["name"] == "P09-Selected",
            counts,
        )

        write(external / "Music/new-after-snapshot.flac", b"allowed-new-file\n")
        addition = preservation.compare_snapshot(snapshot, internal, external)
        check(
            "additions_do_not_false_fail",
            addition["preserved"] is True
            and len(addition["added_files"]) == 1
            and addition["missing_files"] == []
            and addition["changed_files"] == [],
            {key: addition[key] for key in ("status", "added_files")},
        )

        before_path = temp / "p09-before.json"
        after_path = temp / "p09-after.json"
        snapshot_run = subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "snapshot",
                "--internal-root",
                str(internal),
                "--external-root",
                str(external),
                "--rockbox-root",
                "internal",
                "--expected-selected-theme",
                "P09-Selected",
                "--require-theme",
                "P09-ThirdParty",
                "--output",
                str(before_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        compare_run = subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "compare",
                "--before",
                str(before_path),
                "--internal-root",
                str(internal),
                "--external-root",
                str(external),
                "--output",
                str(after_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        cli_after = json.loads(after_path.read_text()) if after_path.is_file() else {}
        check(
            "command_line_snapshot_and_compare",
            snapshot_run.returncode == 0
            and compare_run.returncode == 0
            and cli_after.get("preserved") is True
            and cli_after.get("storage_modified") is False,
            {
                "snapshot_returncode": snapshot_run.returncode,
                "compare_returncode": compare_run.returncode,
                "compare_status": cli_after.get("status"),
            },
        )

        mutations = (
            ("music", internal / "Music/alpha.flac", b"changed-music\n"),
            ("database", internal / ".rockbox/database_0.tcd", b"changed-database\n"),
            ("settings", internal / ".rockbox/config.cfg", b"wps: /.rockbox/wps/Other.wps\n"),
            ("theme-assets", internal / ".rockbox/wps/P09-ThirdParty.wps", b"changed-theme\n"),
        )
        detected: dict[str, bool] = {}
        for category, path, replacement in mutations:
            original = path.read_bytes()
            path.write_bytes(replacement)
            report = preservation.compare_snapshot(snapshot, internal, external)
            detected[category] = (
                report["preserved"] is False
                and report["categories"][category]["preserved"] is False
            )
            path.write_bytes(original)
        check("byte_changes_are_detected_by_category", all(detected.values()), detected)

        cli_target = internal / ".rockbox/wps/P09-ThirdParty.wps"
        cli_original = cli_target.read_bytes()
        cli_target.write_bytes(b"command-line-failure-test\n")
        failed_path = temp / "p09-failed-compare.json"
        failed_run = subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "compare",
                "--before",
                str(before_path),
                "--internal-root",
                str(internal),
                "--external-root",
                str(external),
                "--output",
                str(failed_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        failed_report = json.loads(failed_path.read_text()) if failed_path.is_file() else {}
        cli_target.write_bytes(cli_original)
        check(
            "command_line_failure_is_nonzero",
            failed_run.returncode == 1
            and failed_report.get("preserved") is False
            and failed_report.get("categories", {})
            .get("theme-assets", {})
            .get("preserved") is False,
            {
                "returncode": failed_run.returncode,
                "status": failed_report.get("status"),
            },
        )

        missing_path = internal / ".rockbox/themes/P09-ThirdParty.cfg"
        missing_data = missing_path.read_bytes()
        missing_path.unlink()
        missing = preservation.compare_snapshot(snapshot, internal, external)
        missing_path.write_bytes(missing_data)
        check(
            "missing_third_party_theme_is_detected",
            missing["preserved"] is False
            and missing["categories"]["theme-assets"]["preserved"] is False
            and any(
                item["path"] == ".rockbox/themes/P09-ThirdParty.cfg"
                for item in missing["missing_files"]
            ),
            missing["missing_files"],
        )

        output_guarded = False
        try:
            preservation.validate_output_path(internal / "p09-before.json", {
                "internal": internal.resolve(), "external": external.resolve()
            })
        except preservation.PreservationError:
            output_guarded = True
        compare_overwrite_run = subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "compare",
                "--before",
                str(before_path),
                "--internal-root",
                str(internal),
                "--external-root",
                str(external),
                "--output",
                str(before_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        snapshot_overwrite_run = subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "snapshot",
                "--internal-root",
                str(internal),
                "--external-root",
                str(external),
                "--rockbox-root",
                "internal",
                "--expected-selected-theme",
                "P09-Selected",
                "--require-theme",
                "P09-ThirdParty",
                "--output",
                str(before_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        before_still_valid = (
            json.loads(before_path.read_text()).get("tool") == preservation.TOOL_NAME
        )
        check(
            "evidence_output_cannot_modify_measured_volumes",
            output_guarded
            and compare_overwrite_run.returncode == 2
            and snapshot_overwrite_run.returncode == 2
            and before_still_valid,
            {
                "mounted_volume_output_rejected": output_guarded,
                "compare_overwrite_returncode": compare_overwrite_run.returncode,
                "snapshot_overwrite_returncode": snapshot_overwrite_run.returncode,
                "before_snapshot_intact": before_still_valid,
            },
        )

    passed = sum(item["passed"] for item in checks.values())
    report = {
        "priority": "P09",
        "original_gate": 9,
        "status": "offline-pass-physical-preservation-open"
        if passed == len(checks) else "fail",
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "physical_execution_started": False,
        "device_accessed": False,
        "checks": checks,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
