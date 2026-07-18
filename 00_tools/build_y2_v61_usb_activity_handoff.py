#!/usr/bin/env python3
"""Build V61 with a USB-storage foreground exemption in the Rockbox guard."""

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


v60 = load_module(
    "v60_builder_base",
    ROOT / "00_tools" / "build_y2_v60_rockbox_usb_gate.py",
)
boot_tools = v60.boot_tools
FILES = v60.FILES
OFFICIAL = v60.OFFICIAL

V60_ZIP = ROOT / "12_build_outputs" / "y2-v60-rockbox-usb-gate.zip"
V60_ZIP_SHA256 = "004EFAEF8A2774422A30751E193776A09AAD45E89EBF5AC51B06AA2618E208B2"
V60_RECOVERY_SHA256 = "B335993CD1E49F4EA782B1F3B17966ADE3BFEE2B441A9BA95F954261BE01E8CB"

OUT = ROOT / "12_build_outputs" / "y2-v61-usb-activity-handoff"
ZIP = ROOT / "12_build_outputs" / "y2-v61-usb-activity-handoff.zip"
ZIP_SHA = ROOT / "12_build_outputs" / "y2-v61-usb-activity-handoff.zip.sha256.txt"
REPORT_JSON = "y2-v61-usb-activity-handoff.json"
REPORT_MD = "y2-v61-usb-activity-handoff.md"
BUILD_TIMESTAMP_UTC = "2026-07-18T03:40:00+00:00"
ZIP_TIMESTAMP = (2026, 7, 18, 3, 40, 0)
CPIO_MTIME = 1784360400
PARTITION_SIZE = 16 * 1024 * 1024
ROUTE_GUARD = "sbin/y2v40routeguard.sh"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def replace_identity(text: str) -> str:
    text = text.replace("y2-v60-rockbox-usb-gate", "y2-v61-usb-activity-handoff")
    text = text.replace("Y2_V60_DEBUG", "Y2_V61_DEBUG")
    text = text.replace("Y2 V60", "Y2 V61")
    text = text.replace('y2_v60_"$ROUTE', 'y2_v61_"$ROUTE')
    text = text.replace("y2_v60_", "y2_v61_")
    return text


def patch_route_guard(text: str) -> str:
    constants_anchor = (
        'STOCK_COMPONENT="com.innioasis.y2/com.innioasis.y1.activity.SplashActivity"\n'
    )
    constants = (
        constants_anchor
        + 'USB_STATE_FILE="/sys/class/android_usb/android0/state"\n'
        + 'USB_ACTIVITY_PACKAGE="com.android.systemui"\n'
        + 'USB_ACTIVITY_CLASS="UsbStorageActivity"\n'
    )
    if text.count(constants_anchor) != 1:
        raise RuntimeError("V60 guard constants anchor drifted")
    text = text.replace(constants_anchor, constants, 1)

    function_anchor = """snapshot_has_target() {
    echo "$1" | grep -F "$TARGET_PACKAGE" | grep -F "$TARGET_CLASS" >/dev/null 2>&1
}
"""
    functions = function_anchor + """
snapshot_has_usb_storage_activity() {
    echo "$1" | grep -F "$USB_ACTIVITY_PACKAGE" | grep -F "$USB_ACTIVITY_CLASS" >/dev/null 2>&1
}

usb_cable_active() {
    USB_GUARD_STATE=$(cat "$USB_STATE_FILE" 2>/dev/null)
    case "$USB_GUARD_STATE" in
        CONNECTED|CONFIGURED)
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}
"""
    if text.count(function_anchor) != 1:
        raise RuntimeError("V60 guard target helper anchor drifted")
    text = text.replace(function_anchor, functions, 1)

    policy_anchor = (
        '    echo "sleep_policy=never-reassert-target-unless-power-is-awake-and-screen-on"\n'
    )
    policy = (
        policy_anchor
        + '    echo "usb_policy=preserve-systemui-usb-storage-activity-while-cable-active"\n'
    )
    if text.count(policy_anchor) != 1:
        raise RuntimeError("V60 guard policy anchor drifted")
    text = text.replace(policy_anchor, policy, 1)

    branch_anchor = """    if snapshot_has_target "$CURRENT_STATE"; then
        REMAINDER=$((GUARD_CYCLE % 10))
        if [ "$REMAINDER" -eq 0 ]; then
            log_event "guard=target-still-foreground cycle=$GUARD_CYCLE boot_completed=$CURRENT_BOOT_COMPLETED action=observe-only"
        fi
    else
"""
    branch = """    if snapshot_has_target "$CURRENT_STATE"; then
        REMAINDER=$((GUARD_CYCLE % 10))
        if [ "$REMAINDER" -eq 0 ]; then
            log_event "guard=target-still-foreground cycle=$GUARD_CYCLE boot_completed=$CURRENT_BOOT_COMPLETED action=observe-only"
        fi
    elif [ "$ROUTE" = "rockbox" ] && snapshot_has_usb_storage_activity "$CURRENT_STATE" && usb_cable_active; then
        REMAINDER=$((GUARD_CYCLE % 5))
        if [ "$REMAINDER" -eq 0 ]; then
            {
                echo "build=$BUILD date=$(date 2>/dev/null) uptime=$(cat /proc/uptime 2>/dev/null) guard=usb-storage-foreground cycle=$GUARD_CYCLE usb_state=$USB_GUARD_STATE action=preserve-usb-activity"
                echo "$CURRENT_STATE"
            } >> "$LOG"
        fi
    else
"""
    if text.count(branch_anchor) != 1:
        raise RuntimeError("V60 guard steady-state branch anchor drifted")
    return text.replace(branch_anchor, branch, 1)


def script_bytes(text: str) -> bytes:
    data = text.encode("ascii")
    if not data.endswith(b"\n"):
        data += b"\n"
    return data


def script_payloads() -> dict[str, bytes]:
    payloads = {}
    for name, data in v60.script_payloads().items():
        text = replace_identity(data.decode("ascii"))
        if name == ROUTE_GUARD:
            text = patch_route_guard(text)
        payloads[name] = script_bytes(text)
    return payloads


def verify_sources() -> None:
    if not V60_ZIP.is_file():
        raise FileNotFoundError(V60_ZIP)
    actual = sha256(V60_ZIP)
    if actual != V60_ZIP_SHA256:
        raise RuntimeError(f"V60 ZIP drifted: {actual} != {V60_ZIP_SHA256}")
    with zipfile.ZipFile(V60_ZIP) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V60 base ZIP failed CRC verification")
        missing = [name for name in FILES if name not in archive.namelist()]
        if missing:
            raise RuntimeError("V60 base ZIP is missing: " + ", ".join(missing))
        recovery_hash = sha256_bytes(archive.read("recovery.img"))
    if recovery_hash != V60_RECOVERY_SHA256:
        raise RuntimeError(
            f"V60 recovery drifted: {recovery_hash} != {V60_RECOVERY_SHA256}"
        )
    script_payloads()


def compose_from_v60() -> None:
    verify_sources()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    with zipfile.ZipFile(V60_ZIP) as archive:
        for name in FILES:
            (OUT / name).write_bytes(archive.read(name))


def patch_recovery() -> dict[str, object]:
    path = OUT / "recovery.img"
    before = path.read_bytes()
    if sha256_bytes(before) != V60_RECOVERY_SHA256:
        raise RuntimeError("Composed V60 recovery hash mismatch")

    parts = boot_tools.parse_boot_image(before)
    parser = v60.v59.v58.v57.v56.v55.v54.v53.v52.v40.v39_builder
    mtk_header, cpio, label = parser.parse_mtk_ramdisk(parts["ramdisk"])
    entries = boot_tools.parse_cpio_newc(cpio)
    if boot_tools.build_cpio_newc(entries) != cpio:
        raise RuntimeError("V60 recovery CPIO does not round-trip exactly")

    entry_map = {entry["name"]: entry for entry in entries}
    v60_payloads = v60.script_payloads()
    payloads = script_payloads()
    changes: dict[str, object] = {}
    for name, after_script in payloads.items():
        if name not in entry_map:
            raise RuntimeError(f"V60 recovery is missing {name}")
        before_script = entry_map[name]["data"]
        if before_script != v60_payloads[name]:
            raise RuntimeError(f"Embedded V60 script drifted: {name}")
        if before_script == after_script:
            raise RuntimeError(f"V61 script is unchanged from V60: {name}")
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
        raise RuntimeError("V61 recovery exceeds its 16 MiB partition")
    path.write_bytes(after)

    final_parts = boot_tools.parse_boot_image(after)
    _, final_cpio, final_label = parser.parse_mtk_ramdisk(final_parts["ramdisk"])
    final_entries = {
        entry["name"]: entry for entry in boot_tools.parse_cpio_newc(final_cpio)
    }
    for name, payload in payloads.items():
        if final_entries[name]["data"] != payload:
            raise RuntimeError(f"V61 script did not verify after repack: {name}")
    if final_parts["kernel"] != parts["kernel"] or final_label != label:
        raise RuntimeError("V61 recovery kernel or MediaTek ramdisk label changed")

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
    with zipfile.ZipFile(V60_ZIP) as archive:
        v60_hashes = {name: sha256_bytes(archive.read(name)) for name in FILES}
    files = {}
    for name in FILES:
        output_hash = sha256(OUT / name)
        files[name] = {
            "size": (OUT / name).stat().st_size,
            "sha256": output_hash,
            "v60_sha256": v60_hashes[name],
            "matches_v60": output_hash == v60_hashes[name],
        }

    manifest = {
        "build": "y2-v61-usb-activity-handoff",
        "created_utc": BUILD_TIMESTAMP_UTC,
        "base": {
            "zip": str(V60_ZIP.relative_to(ROOT)),
            "sha256": V60_ZIP_SHA256,
            "physical_result": (
                "V60 passed stock, Rockbox boot/return, sleep/wake, and centre wake. "
                "Its USB screen launched twice but the steady Rockbox guard displaced "
                "UsbStorageActivity after roughly one second."
            ),
        },
        "purpose": (
            "Preserve the SystemUI USB-storage activity while USB is physically "
            "connected so the operator can enable mass storage and test one complete "
            "export/return cycle."
        ),
        "behavior_delta": (
            "The Rockbox steady foreground guard now treats focused SystemUI "
            "UsbStorageActivity as an allowed foreground while the kernel USB state "
            "is CONNECTED or CONFIGURED. Once USB is no longer active, normal V60 "
            "Rockbox return enforcement resumes."
        ),
        "firmware_delta": (
            "Exact V60 except recovery.img. Inside recovery, only the route, guard, "
            "and early diagnostic scripts change; only the guard receives a behavior "
            "change, while the other two receive V61 identity/debug namespace."
        ),
        "debug_namespace": {
            "internal": "/data/local/tmp/Y2_V61_DEBUG/<session>/",
            "shared": [
                "/storage/sdcard0/Y2_V61_DEBUG/<session>/",
                "/storage/sdcard1/Y2_V61_DEBUG/<session>/",
            ],
            "root_latest": "y2_v61_<route>_latest.txt",
        },
        "next_physical_gate": [
            "Restore/pass official stock control first.",
            "Flash complete V61 ZIP using Download Only.",
            "Pass no-key stock and cold Volume Down Rockbox gates.",
            "Confirm one short sleep/wake cycle.",
            "Connect USB and require UsbStorageActivity to remain visible.",
            "Enable USB storage once and record the Windows volumes.",
            "Safely turn USB storage off or eject, then require automatic Rockbox return.",
            "Power off and preserve Y2_V61_DEBUG plus current root marker files.",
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
                "# Y2 V61 USB Activity Handoff",
                "",
                "V61 is exact V60 firmware except `recovery.img`.",
                "",
                "Its Rockbox steady guard preserves the focused SystemUI USB-storage",
                "activity while the kernel reports USB connected/configured. The V60",
                "boot-completion bridge, stock preservation, and sleep-aware guard are",
                "otherwise retained.",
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
    compose_from_v60()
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
                    if not item["matches_v60"]
                ],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
