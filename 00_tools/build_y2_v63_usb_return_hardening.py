#!/usr/bin/env python3
"""Build V63 with a bounded fast foreground guard after USB storage closes."""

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


v62 = load_module(
    "v62_builder_base",
    ROOT / "00_tools" / "build_y2_v62_usb_theme_roundtrip.py",
)
boot_tools = v62.boot_tools
FILES = v62.FILES
OFFICIAL = v62.OFFICIAL
ROUTE_GUARD = "sbin/y2v40routeguard.sh"

V62_ZIP = ROOT / "12_build_outputs" / "y2-v62-usb-theme-roundtrip.zip"
V62_ZIP_SHA256 = "B71FD137477BDA7384F68D19700FF027BF379B79FBB26D3ADE31EC397393EBAE"
V62_RECOVERY_SHA256 = "8BD8F9340D1C214A61147336DE54767866E6FFDCEFDA61995E752AFEF05B7DBA"

OUT = ROOT / "12_build_outputs" / "y2-v63-usb-return-hardening"
ZIP = ROOT / "12_build_outputs" / "y2-v63-usb-return-hardening.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v63-usb-return-hardening.zip.sha256.txt"
REPORT_JSON = "y2-v63-usb-return-hardening.json"
REPORT_MD = "y2-v63-usb-return-hardening.md"
BUILD_TIMESTAMP_UTC = "2026-07-18T07:30:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 18, 7, 30, 0)
CPIO_MTIME = 1784374200
PARTITION_SIZE = 16 * 1024 * 1024


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def replace_identity(text: str) -> str:
    text = text.replace(
        "y2-v62-usb-theme-roundtrip", "y2-v63-usb-return-hardening"
    )
    text = text.replace("Y2_V62_DEBUG", "Y2_V63_DEBUG")
    text = text.replace("Y2 V62", "Y2 V63")
    text = text.replace('y2_v62_"$ROUTE', 'y2_v63_"$ROUTE')
    text = text.replace("y2_v62_", "y2_v63_")
    return text


def replace_once(text: str, before: str, after: str, label: str) -> str:
    if text.count(before) != 1:
        raise RuntimeError(f"V62 guard {label} anchor drifted")
    return text.replace(before, after, 1)


def patch_route_guard(text: str) -> str:
    constants_anchor = 'USB_ACTIVITY_CLASS="UsbStorageActivity"\n'
    text = replace_once(
        text,
        constants_anchor,
        constants_anchor + "POST_USB_FAST_SECONDS=8\n",
        "constants",
    )

    policy_anchor = (
        '    echo "usb_policy=preserve-systemui-usb-storage-activity-while-cable-active"\n'
    )
    text = replace_once(
        text,
        policy_anchor,
        policy_anchor
        + '    echo "usb_return_policy=bounded-eight-second-rapid-focus-guard-then-idle-cadence"\n',
        "policy",
    )

    loop_anchor = """GUARD_CYCLE=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
    if snapshot_has_target "$CURRENT_STATE"; then
"""
    loop_replacement = """GUARD_CYCLE=0
USB_ACTIVITY_OBSERVED=0
POST_USB_FAST_UNTIL=0
while [ "$(getprop "$ROUTE_PROPERTY")" = "$ROUTE" ]; do
    CURRENT_STATE=$(foreground_snapshot)
    CURRENT_BOOT_COMPLETED=$(getprop sys.boot_completed 2>/dev/null)
    if [ "$ROUTE" = "rockbox" ] && [ "$USB_ACTIVITY_OBSERVED" -eq 1 ] &&
        ! snapshot_has_usb_storage_activity "$CURRENT_STATE"; then
        read NOW_UPTIME NOW_IDLE < /proc/uptime
        NOW_UPTIME=${NOW_UPTIME%%.*}
        case "$NOW_UPTIME" in
            ''|*[!0-9]*)
                POST_USB_FAST_UNTIL=0
                ;;
            *)
                POST_USB_FAST_UNTIL=$((NOW_UPTIME + POST_USB_FAST_SECONDS))
                ;;
        esac
        USB_ACTIVITY_OBSERVED=0
        log_event "guard=post-usb-fast-window action=armed seconds=$POST_USB_FAST_SECONDS until=$POST_USB_FAST_UNTIL cycle=$GUARD_CYCLE"
    fi
    if snapshot_has_target "$CURRENT_STATE"; then
"""
    text = replace_once(text, loop_anchor, loop_replacement, "loop state")

    usb_branch_anchor = """    elif [ "$ROUTE" = "rockbox" ] && snapshot_has_usb_storage_activity "$CURRENT_STATE" && usb_cable_active; then
        REMAINDER=$((GUARD_CYCLE % 5))
"""
    usb_branch_replacement = """    elif [ "$ROUTE" = "rockbox" ] && snapshot_has_usb_storage_activity "$CURRENT_STATE" && usb_cable_active; then
        USB_ACTIVITY_OBSERVED=1
        REMAINDER=$((GUARD_CYCLE % 5))
"""
    text = replace_once(
        text, usb_branch_anchor, usb_branch_replacement, "USB observation"
    )

    request_anchor = '                request_target "steady-guard-awake-focus-loss"\n'
    request_replacement = """                if [ "$POST_USB_FAST_UNTIL" -gt 0 ]; then
                    request_target "post-usb-fast-focus-loss"
                else
                    request_target "steady-guard-awake-focus-loss"
                fi
"""
    text = replace_once(
        text, request_anchor, request_replacement, "target request reason"
    )

    cadence_anchor = """    GUARD_CYCLE=$((GUARD_CYCLE + 1))
    sleep 1
done
"""
    cadence_replacement = """    GUARD_CYCLE=$((GUARD_CYCLE + 1))
    if [ "$POST_USB_FAST_UNTIL" -gt 0 ]; then
        read NOW_UPTIME NOW_IDLE < /proc/uptime
        NOW_UPTIME=${NOW_UPTIME%%.*}
        case "$NOW_UPTIME" in
            ''|*[!0-9]*)
                log_event "guard=post-usb-fast-window action=clock-invalid-return-idle-cadence cycle=$GUARD_CYCLE"
                POST_USB_FAST_UNTIL=0
                sleep 1
                ;;
            *)
                if [ "$NOW_UPTIME" -ge "$POST_USB_FAST_UNTIL" ]; then
                    log_event "guard=post-usb-fast-window action=complete cycle=$GUARD_CYCLE"
                    POST_USB_FAST_UNTIL=0
                    sleep 1
                fi
                ;;
        esac
    else
        sleep 1
    fi
done
"""
    return replace_once(text, cadence_anchor, cadence_replacement, "cadence")


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    if not data.endswith(b"\n"):
        data += b"\n"
    return data


def script_payloads() -> dict[str, bytes]:
    payloads = {}
    for name, data in v62.script_payloads().items():
        text = replace_identity(data.decode("ascii"))
        if name == ROUTE_GUARD:
            text = patch_route_guard(text)
        payloads[name] = script_bytes(text)
    return payloads


def verify_sources() -> None:
    if not V62_ZIP.is_file():
        raise FileNotFoundError(V62_ZIP)
    actual = sha256(V62_ZIP)
    if actual != V62_ZIP_SHA256:
        raise RuntimeError(f"V62 ZIP drifted: {actual} != {V62_ZIP_SHA256}")
    with zipfile.ZipFile(V62_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V62 base ZIP failed CRC verification")
        missing = [name for name in FILES if name not in archive.namelist()]
        if missing:
            raise RuntimeError("V62 base ZIP is missing: " + ", ".join(missing))
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V62_RECOVERY_SHA256:
        raise RuntimeError(
            f"V62 recovery drifted: {recovery_hash} != {V62_RECOVERY_SHA256}"
        )
    script_payloads()


def compose_from_v62() -> None:
    verify_sources()
    expected_parent = (ROOT / "12_build_outputs").resolve()
    if OUT.resolve().parent != expected_parent:
        raise RuntimeError(f"Refusing unsafe output path: {OUT}")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V62_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def recovery_parser():
    return v62.recovery_parser()


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V62_RECOVERY_SHA256:
        raise RuntimeError("Composed V62 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    parser = recovery_parser()
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V62 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    base_payloads = v62.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map:
            raise RuntimeError(f"V62 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        if before_script != base_payloads[name]:
            raise RuntimeError(f"Embedded V62 script drifted: {name}")
        if before_script == after_script:
            raise RuntimeError(f"V63 script is unchanged from V62: {name}")
        entry_map[name]["data"] = after_script
        entry_map[name]["mode"] = 0o100750
        entry_map[name]["mtime"] = CPIO_MTIME
        changes[name] = {
            "before_sha256": sha256_bytes(before_script),
            "after_sha256": sha256_bytes(after_script),
            "size": len(after_script),
        }

    patched_cpio = boot_tools.build_cpio_newc(entries)
    patched_ramdisk = boot_tools.build_mtk_ramdisk(mtk_header, patched_cpio)
    after = boot_tools.build_boot_image(parts, patched_ramdisk)
    if len(after) > PARTITION_SIZE:
        raise RuntimeError("V63 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, payload in payloads.items():
        if final_entries[name]["data"] != payload:
            raise RuntimeError(f"V63 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V63 recovery kernel or MediaTek ramdisk label changed")

    return {
        "image": "recovery.img",
        "changed_cpio_entries": sorted(payloads),
        "mtk_label": label,
        "before_sha256": sha256_bytes(before),
        "after_sha256": sha256_bytes(after),
        "kernel_unchanged": True,
        "size": len(after),
        "partition_limit": PARTITION_SIZE,
        "scripts": changes,
    }


def write_reports(recovery_patch: dict[str, object]) -> dict[str, object]:
    with zipfile.ZipFile(V62_ZIP) as archive:
        base_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v62_sha256": base_hashes[name],
            "matches_v62": output_hash == base_hashes[name],
        }

    manifest = {
        "build": "y2-v63-usb-return-hardening",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V62_ZIP.relative_to(ROOT)),
            "sha256": V62_ZIP_SHA256,
            "physical_result": (
                "V62 passed USB export, complete theme transfer, theme loading and "
                "cold-boot persistence. After USB closed, stock MainActivity held "
                "focus for about 0.76 seconds before the one-second guard returned "
                "Rockbox."
            ),
        },
        "purpose": (
            "Prevent visible stock foreground exposure after USB storage closes and "
            "cover cancel, unplug-before-enable, normal safe return, and repeated "
            "USB sessions without continuous rapid polling."
        ),
        "behavior_delta": (
            "After the Rockbox-route USB activity has been observed and then leaves "
            "the foreground, arm an eight-second rapid focus guard. Return Rockbox "
            "immediately if focus is lost, then resume the existing one-second idle "
            "cadence. All boot, sleep, USB-activity preservation, and stock-process "
            "preservation behavior remains V62."
        ),
        "firmware_delta": (
            "Exact V62 except recovery.img. Inside recovery, only the route, guard, "
            "and early diagnostic scripts change identity/debug namespace; only the "
            "guard adds the bounded post-USB behavior."
        ),
        "debug_namespace": {
            "internal": "/data/local/tmp/Y2_V63_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V63_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V63_DEBUG/<session>/",
            ],
            "root_latest": "y2_v63_<route>_latest.txt",
        },
        "next_physical_gate": [
            "Restore/pass official stock first.",
            "Flash complete V63 ZIP using Download Only.",
            "Pass no-key stock and cold Volume Down Rockbox gates.",
            "Confirm the installed OneBit_OLED theme remains selected.",
            "Play a track and prove both volume keys change audible level.",
            "Require the OneBit Now Playing volume indicator for about three seconds.",
            "Open USB storage, enable it, then safely eject and disable it.",
            "Require direct Rockbox return with no visible stock root screen.",
            "Repeat once by cancelling or unplugging before enabling storage.",
            "Require Rockbox and both storage volumes to remain usable.",
            "Power off and preserve Y2_V63_DEBUG plus current root marker files.",
        ],
        "known_non_gates": [
            "The initial boot-completion HOME fallback can still expose stock briefly.",
            "Stock media-scan and storage-changed dialogs remain until route quiescence.",
            "Centre wake latency correction remains assigned to V65/V66.",
            "OneBit's large Home/battery/menu layout is intentional theme content.",
            "Tiny overlapping Rockbox/percentage text is separate framebuffer residue.",
        ],
        "recovery_image": recovery_patch,
        "files": files,
        "flash_safety": "Complete ZIP Download Only; never Format All.",
    }
    (OUT / REPORT_JSON).write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (OUT / REPORT_MD).write_text(
        "\n".join(
            [
                "# Y2 V63 USB Return Hardening",
                "",
                "V63 adds one bounded eight-second rapid foreground guard after",
                "the Rockbox-route USB activity closes. Outside that window it",
                "retains V62's one-second cadence and all existing power policy.",
                "",
                "Use only the complete ZIP with Download Only. Never use Format All.",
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
        for name in sorted((*FILES, REPORT_JSON, REPORT_MD)):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, (OUT / name).read_bytes())


def main() -> None:
    compose_from_v62()
    recovery_patch = patch_recovery()
    manifest = write_reports(recovery_patch)
    write_zip()
    zip_hash = sha256(ZIP)
    ZIP_SHA.write_text(f"{zip_hash} *{ZIP.name}\n", encoding="ascii")
    print(
        json.dumps(
            {
                "zip": str(ZIP),
                "size": ZIP.stat().st_size,
                "sha256": zip_hash,
                "recovery": recovery_patch,
                "changed_firmware_members": [
                    name
                    for name, item in manifest["files"].items()
                    if not item["matches_v62"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
