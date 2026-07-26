#!/usr/bin/env python3
"""
Dry-run validator for Innioasis Y2 firmware packages.

This tool never writes to a device. It validates local package contents,
parses the MT6582 scatter, hashes files, and prints the write plan that a full
restore updater would use.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET


REQUIRED_Y2_FILES = [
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

Y1_MARKERS = [
    "mt6572",
    "g368",
    "nyx",
    "preloader_g368",
]

Y2_WRITE_ORDER = [
    "PRELOADER",
    "MBR",
    "EBR1",
    "EBR2",
    "UBOOT",
    "BOOTIMG",
    "RECOVERY",
    "SEC_RO",
    "LOGO",
    "ANDROID",
    "CACHE",
    "USRDATA",
]

SP_FLASH_CONFIG = "13_external_tools/Innioasis-Updater/install_rom_sp_y2.xml"
SP_FLASH_ALLOWED_COMMANDS = {"format-download"}
SP_FLASH_EXPECTED_ROM_FILES = [
    "preloader_eastaeon82_wet_kk.bin",
    "MBR",
    "EBR1",
    "lk.bin",
    "boot.img",
    "recovery.img",
    "secro.img",
    "logo.bin",
    "system.img",
    "cache.img",
    "userdata.img",
]
CRITICAL_RESTORE_FILES = [
    "preloader_eastaeon82_wet_kk.bin",
    "MBR",
    "EBR1",
    "EBR2",
    "lk.bin",
    "boot.img",
    "recovery.img",
    "secro.img",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def find_payload_root(path: Path) -> tuple[Path, tempfile.TemporaryDirectory[str] | None]:
    if path.is_dir():
        if (path / "MT6582_Android_scatter.txt").exists():
            return path, None
        matches = list(path.rglob("MT6582_Android_scatter.txt"))
        if not matches:
            raise FileNotFoundError(f"No MT6582_Android_scatter.txt found under {path}")
        return matches[0].parent, None

    if not path.is_file() or path.suffix.lower() != ".zip":
        raise ValueError(f"Expected a firmware folder or .zip: {path}")

    tmp = tempfile.TemporaryDirectory(prefix="y2_fw_validate_")
    root = Path(tmp.name)
    with zipfile.ZipFile(path, "r") as zf:
        zf.extractall(root)
    matches = list(root.rglob("MT6582_Android_scatter.txt"))
    if not matches:
        tmp.cleanup()
        raise FileNotFoundError(f"No MT6582_Android_scatter.txt found inside {path}")
    return matches[0].parent, tmp


def parse_scatter(scatter: Path) -> dict[str, dict[str, object]]:
    entries: dict[str, dict[str, object]] = {}
    current: dict[str, object] = {}
    for raw in scatter.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if line.startswith("- partition_index:"):
            if current.get("partition_name"):
                entries[str(current["partition_name"])] = current
            current = {"partition_index": line.split(":", 1)[1].strip()}
            continue
        if not line or ":" not in line:
            continue
        key, value = [part.strip() for part in line.split(":", 1)]
        if key in {"linear_start_addr", "physical_start_addr", "partition_size"}:
            try:
                current[key] = int(value, 16)
            except ValueError:
                current[key] = value
        elif key == "is_download":
            current[key] = value.lower() == "true"
        else:
            current[key] = value
    if current.get("partition_name"):
        entries[str(current["partition_name"])] = current
    return entries


def parse_sp_flash_config(path: Path) -> dict[str, object]:
    if not path.exists():
        return {
            "exists": False,
            "path": str(path),
            "chip_name": None,
            "scatter": None,
            "download_agent": None,
            "rom_files": [],
            "enabled_commands": [],
            "auto_format_flag": None,
        }

    root = ET.parse(path).getroot()
    general = root.find("general")
    commands = root.find("commands")
    rom_files: list[str] = []
    if general is not None:
        rom_list = general.find("rom-list")
        if rom_list is not None:
            for rom in rom_list.findall("rom"):
                if rom.attrib.get("enable", "").lower() == "true" and rom.text:
                    rom_files.append(rom.text.strip())

    enabled_commands: list[str] = []
    auto_format_flag = None
    if commands is not None:
        for child in list(commands):
            enabled_commands.append(child.tag)
            combo = child.find("combo-format")
            if combo is not None:
                fmt = combo.find("format")
                if fmt is not None:
                    auto_format_flag = fmt.attrib.get("auto-format-flag")

    def text_at(name: str) -> str | None:
        node = general.find(name) if general is not None else None
        return node.text.strip() if node is not None and node.text else None

    return {
        "exists": True,
        "path": str(path),
        "chip_name": text_at("chip-name"),
        "scatter": text_at("scatter"),
        "download_agent": text_at("download-agent"),
        "rom_files": rom_files,
        "enabled_commands": enabled_commands,
        "auto_format_flag": auto_format_flag,
    }


def mtk_offset_script_lines(root: Path, scatter: dict[str, dict[str, object]]) -> list[str]:
    lines: list[str] = []
    for partition in Y2_WRITE_ORDER:
        entry = scatter.get(partition, {})
        file_name = entry.get("file_name")
        if not file_name:
            continue
        file_path = root / str(file_name)
        file_size = file_path.stat().st_size if file_path.exists() else 0
        offset = entry.get("physical_start_addr")
        if not isinstance(offset, int):
            continue
        parttypes = ["boot1", "boot2"] if partition == "PRELOADER" else ["user"]
        for parttype in parttypes:
            suffix = f" --parttype {parttype}" if parttype != "user" else ""
            lines.append(f"wo {hex(offset)} {hex(file_size)} {file_name}{suffix}")
    return lines


def validate_y2(root: Path, official_root: Path | None) -> dict[str, object]:
    scatter_path = root / "MT6582_Android_scatter.txt"
    scatter_text = scatter_path.read_text(encoding="utf-8", errors="ignore").lower()
    platform_ok = "platform: mt6582" in scatter_text or "platform:mt6582" in scatter_text.replace(" ", "")
    project_ok = "eastaeon82" in scatter_text
    root_names = "\n".join(path.name.lower() for path in root.iterdir())
    y1_marker_hits = sorted(marker for marker in Y1_MARKERS if marker in scatter_text or marker in root_names)
    missing = [name for name in REQUIRED_Y2_FILES if not (root / name).exists()]
    scatter = parse_scatter(scatter_path)
    sp_flash = parse_sp_flash_config(Path(SP_FLASH_CONFIG))
    sp_rom_files = sp_flash.get("rom_files", [])
    sp_command_set = set(sp_flash.get("enabled_commands", []))
    sp_flash_ok = (
        sp_flash.get("exists")
        and sp_flash.get("chip_name") == "MT6582"
        and sp_flash.get("scatter") == "MT6582_Android_scatter.txt"
        and sp_flash.get("download_agent") == "MTK_AllInOne_DA.bin"
        and sp_rom_files == SP_FLASH_EXPECTED_ROM_FILES
        and sp_command_set == SP_FLASH_ALLOWED_COMMANDS
        and sp_flash.get("auto_format_flag") == "FormatAll"
    )

    files = []
    changed_files: list[str] = []
    missing_official_files: list[str] = []
    for name in REQUIRED_Y2_FILES:
        path = root / name
        item: dict[str, object] = {"name": name, "exists": path.exists()}
        if path.exists():
            item["size"] = path.stat().st_size
            item["sha256"] = sha256_file(path)
            if official_root:
                official = official_root / name
                item["official_exists"] = official.exists()
                if official.exists():
                    item["official_sha256"] = sha256_file(official)
                    item["matches_official"] = item["sha256"] == item["official_sha256"]
                    if not item["matches_official"]:
                        changed_files.append(name)
                else:
                    missing_official_files.append(name)
        files.append(item)

    changed_critical_files = [name for name in changed_files if name in CRITICAL_RESTORE_FILES]
    changed_app_payload_files = [name for name in changed_files if name not in CRITICAL_RESTORE_FILES]

    write_plan = []
    for partition in Y2_WRITE_ORDER:
        entry = scatter.get(partition, {})
        file_name = entry.get("file_name")
        if partition == "PRELOADER":
            parttypes = ["boot1", "boot2"]
        else:
            parttypes = ["user"]
        for parttype in parttypes:
            write_plan.append(
                {
                    "partition": partition,
                    "file": file_name,
                    "region": entry.get("region"),
                    "parttype": parttype,
                    "physical_start_addr": hex(entry["physical_start_addr"]) if isinstance(entry.get("physical_start_addr"), int) else entry.get("physical_start_addr"),
                    "partition_size": hex(entry["partition_size"]) if isinstance(entry.get("partition_size"), int) else entry.get("partition_size"),
                    "is_download": entry.get("is_download"),
                }
            )

    return {
        "payload_root": str(root),
        "official_reference_requested": official_root is not None,
        "official_reference_complete": official_root is None or not missing_official_files,
        "platform_mt6582": platform_ok,
        "project_eastaeon82": project_ok,
        "y1_marker_hits": y1_marker_hits,
        "missing_required_files": missing,
        "is_y2_package": platform_ok and project_ok and not missing and not y1_marker_hits,
        "sp_flash_config": sp_flash,
        "sp_flash_config_ok": sp_flash_ok,
        "changed_files_vs_official": changed_files,
        "changed_critical_files_vs_official": changed_critical_files,
        "changed_app_payload_files_vs_official": changed_app_payload_files,
        "missing_official_files": missing_official_files,
        "files": files,
        "write_plan": write_plan,
        "mtk_offset_script_preview": mtk_offset_script_lines(root, scatter),
        "dry_run_only": True,
    }


def render_markdown(report: dict[str, object]) -> str:
    lines = [
        "# Y2 Firmware Package Dry-Run Validation",
        "",
        "This report is offline only. No device was connected and no write command was executed.",
        "",
        "## Result",
        "",
        "- Payload root: `temporary extraction directory`",
        f"- MT6582 scatter: `{report['platform_mt6582']}`",
        f"- eastaeon82 project marker: `{report['project_eastaeon82']}`",
        f"- Y1 marker hits: `{', '.join(report['y1_marker_hits']) if report['y1_marker_hits'] else 'none'}`",
        f"- Missing required files: `{', '.join(report['missing_required_files']) if report['missing_required_files'] else 'none'}`",
        f"- Valid Y2 package shape: `{report['is_y2_package']}`",
        f"- Official comparison reference complete: `{report['official_reference_complete']}`",
        f"- Y2 SP Flash config matches expected full-restore plan: `{report['sp_flash_config_ok']}`",
        f"- Changed files vs official: `{', '.join(report['changed_files_vs_official']) if report['changed_files_vs_official'] else 'none'}`",
        f"- Changed critical files vs official: `{', '.join(report['changed_critical_files_vs_official']) if report['changed_critical_files_vs_official'] else 'none'}`",
        "",
        "## Required File Hashes",
        "",
        "| File | Exists | Size | SHA-256 | Matches Official |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for item in report["files"]:
        matches = item.get("matches_official", "")
        lines.append(
            f"| `{item['name']}` | `{item['exists']}` | {item.get('size', '')} | `{item.get('sha256', '')}` | `{matches}` |"
        )

    lines.extend(["", "## Full Restore Write Plan", ""])
    lines.append("| Partition | File | Region | Parttype | Offset | Size |")
    lines.append("| --- | --- | --- | --- | ---: | ---: |")
    for item in report["write_plan"]:
        lines.append(
            f"| `{item['partition']}` | `{item.get('file', '')}` | `{item.get('region', '')}` | `{item.get('parttype', '')}` | `{item.get('physical_start_addr', '')}` | `{item.get('partition_size', '')}` |"
        )

    sp_flash = report["sp_flash_config"]
    lines.extend(
        [
            "",
            "## Y2 SP Flash Config Check",
            "",
            f"- Config path: `{sp_flash['path']}`",
            f"- Exists: `{sp_flash['exists']}`",
            f"- Chip: `{sp_flash['chip_name']}`",
            f"- Scatter: `{sp_flash['scatter']}`",
            f"- Download agent: `{sp_flash['download_agent']}`",
            f"- Enabled commands: `{', '.join(sp_flash['enabled_commands'])}`",
            f"- Auto-format flag: `{sp_flash['auto_format_flag']}`",
            "",
            "Enabled ROM files, in SP Flash order:",
            "",
        ]
    )
    for name in sp_flash["rom_files"]:
        lines.append(f"- `{name}`")

    lines.extend(["", "## MTK Offset Script Preview", ""])
    lines.append("These are inert dry-run text lines only. This tool does not write this script to the firmware payload folder and does not run `mtk.py`.")
    lines.append("")
    lines.append("```text")
    lines.extend(report["mtk_offset_script_preview"])
    lines.append("```")

    lines.extend(
        [
            "",
            "## Package Diff Gate",
            "",
            "When validating a future prototype against official stock:",
            "",
            "- Critical file changes require a separate written reason and proven recovery path.",
            "- Critical files are `preloader_eastaeon82_wet_kk.bin`, `MBR`, `EBR1`, `lk.bin`, `boot.img`, `recovery.img`, and `secro.img`.",
            "- First prototype should avoid critical changes and prefer app/resource payload changes only.",
            f"- Current changed critical files: `{', '.join(report['changed_critical_files_vs_official']) if report['changed_critical_files_vs_official'] else 'none'}`",
            f"- Current changed app/payload files: `{', '.join(report['changed_app_payload_files_vs_official']) if report['changed_app_payload_files_vs_official'] else 'none'}`",
        ]
    )

    lines.extend(
        [
            "",
            "## Command Plan",
            "",
            "Do not run these commands yet. They are shown to document what a full restore tool would prepare.",
            "",
            "SP Flash Tool mode:",
            "",
            "```text",
            "install_rom_sp_y2.xml -> format-download -> da-download-all",
            "```",
            "",
            "MTKClient script mode:",
            "",
            "```text",
            "mtk.py script --preloader preloader_eastaeon82_wet_kk.bin y2_mtk_install.script",
            "```",
            "",
            "Safety:",
            "",
            "- This plan includes preloader, MBR, EBR, system, cache, and userdata writes.",
            "- It is a whole-firmware restore path, not an APK install path.",
            "- `FormatAll` is destructive and would erase/rewrite user data and partition tables.",
            "- The MTK preview uses raw offset writes; sparse images may need conversion before a real script is valid.",
            "- Keep this dry-run only until read-only backup/restore confidence is established.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Y2 firmware package shape without device writes.")
    parser.add_argument("package", help="Y2 firmware folder or rom_y2.zip")
    parser.add_argument("--official-root", help="Official Y2 payload folder for hash comparison")
    parser.add_argument("--out-md", default="00_project_docs/Y2_FIRMWARE_PACKAGE_VALIDATION.md")
    parser.add_argument("--out-json", default="12_build_outputs/y2-firmware-validation.json")
    parser.add_argument("--fail-on-any-diff", action="store_true", help="Return non-zero if any required file differs from --official-root.")
    parser.add_argument("--fail-on-critical-diff", action="store_true", help="Return non-zero if critical restore files differ from --official-root.")
    args = parser.parse_args()

    package = Path(args.package).resolve()
    official = Path(args.official_root).resolve() if args.official_root else None
    payload_root, tmp = find_payload_root(package)
    try:
        report = validate_y2(payload_root, official)
        # Reports are tracked and compared across validation runs. Do not
        # serialize the random extraction directory or a user's absolute path.
        report["payload_root"] = package.name
        out_md = Path(args.out_md).resolve()
        out_json = Path(args.out_json).resolve()
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_md.write_text(render_markdown(report), encoding="utf-8")
        out_json.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
        print(f"Wrote {out_md}")
        print(f"Wrote {out_json}")
        print(f"Valid Y2 package shape: {report['is_y2_package']}")
        if not report["is_y2_package"] or not report["sp_flash_config_ok"]:
            return 2
        if official is not None and not report["official_reference_complete"]:
            print("Official comparison reference is missing one or more required files.")
            return 5
        if args.fail_on_critical_diff and report["changed_critical_files_vs_official"]:
            print("Critical files differ from official stock.")
            return 3
        if args.fail_on_any_diff and report["changed_files_vs_official"]:
            print("One or more required files differ from official stock.")
            return 4
        return 0
    finally:
        if tmp is not None:
            tmp.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
