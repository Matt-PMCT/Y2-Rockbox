#!/usr/bin/env python3
"""Build the offline-only V99 runtime-completion physical-test package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = (
    ROOT / "local-inputs" / "firmware" / "released-v88"
    / "Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip"
)
BASE_SHA256 = "40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE"
V99_SYSTEM = WORK / "y2-rockbox-system-prototype-v99-runtime-completion" / "system.img"
V99_APK = (
    WORK / "rockbox-android-y2-v99-runtime-completion"
    / "rockbox-y2-v99-runtime-completion.apk"
)
V99_BROKER = ROOT / "00_tools" / "y2_v99_system_broker.sh"
V99_LOGO = WORK / "y2-v97-integrated-fixes-branding" / "logo.bin"
IMAGE_WORK = WORK / "y2-v99-runtime-completion-images"
OUT = WORK / "y2-v99-runtime-completion-innioasis-full.zip"
OUT_SHA = WORK / "y2-v99-runtime-completion-innioasis-full.zip.sha256.txt"
ZIP_TIMESTAMP = (2026, 8, 13, 20, 0, 0)
CPIO_MTIME = 1786600800


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v98 = load("v98_v99_base", ROOT / "00_tools" / "build_y2_v98_boot_presentation_full.py")
FIRMWARE_FILES = v98.FIRMWARE_FILES
EXPECTED_SELECTED = v98.EXPECTED_SELECTED
PATCHER = v98.PATCHER
ROUTE_SCRIPT = v98.ROUTE_SCRIPT
ROUTE_GUARD = v98.v90.v88.v87.v86.v84.ROUTE_GUARD
USB_GUARD = v98.v90.v88.v87.v86.v84.v81.USB_GUARD


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
    if bad is not None:
        raise RuntimeError(f"ZIP CRC failed at {bad}")


def patch_route_script(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = text.replace(
        'BUILD="y2-v88-route-readback-repair"',
        'BUILD="y2-v99-runtime-completion"',
        1,
    )
    haptic_anchor = 'setprop y2.firmware.effective_route "$ROUTE"\n'
    haptic = haptic_anchor + r'''# Earliest safe haptic available after kernel/init has exposed the vibrator.
if [ -w /sys/class/timed_output/vibrator/enable ]; then
    echo 45 > /sys/class/timed_output/vibrator/enable
fi
'''
    if text.count(haptic_anchor) != 1:
        raise RuntimeError("V99 early-haptic anchor drifted")
    text = text.replace(haptic_anchor, haptic, 1)

    old = r'''            rockbox)
                if [ "$BOOT_COMPLETE" -eq 1 ] && \
                   [ "$ROUTE_STORAGE_READY" -eq 1 ]; then
                    ROUTE_READINESS=1
                fi
                ;;
'''
    new = r'''            rockbox)
                if [ "$ROUTE_STORAGE_READY" -eq 1 ]; then
                    ROUTE_READINESS=1
                fi
                ;;
'''
    if text.count(old) != 1:
        raise RuntimeError("V99 Rockbox readiness anchor drifted")
    text = text.replace(old, new, 1)

    signal_anchor = 'chmod 0644 "$DISPATCH_SIGNAL"\n'
    release_haptic = signal_anchor + r'''if [ "$ROUTE" != "rockbox" ] &&
   [ -w /sys/class/timed_output/vibrator/enable ]; then
    echo 65 > /sys/class/timed_output/vibrator/enable
fi
'''
    if text.count(signal_anchor) != 1:
        raise RuntimeError("V99 destination-haptic anchor drifted")
    return text.replace(signal_anchor, release_haptic, 1).encode("ascii")


def patch_route_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = text.replace(
        'BUILD="y2-v88-stable-broker-launcher-v4"',
        'BUILD="y2-v99-system-broker-launcher-v5"',
        1,
    )
    old = '''    if [ "$ROUTE" = "settings" ]; then
        run_settings_broker
    fi
'''
    new = '''    if [ "$ROUTE" = "settings" ] || [ "$ROUTE" = "rockbox" ]; then
        run_settings_broker
    fi
'''
    if text.count(old) != 1:
        raise RuntimeError("V99 broker-scope anchor drifted")
    text = text.replace(old, new, 1)
    text = text.replace("run_settings_broker", "run_system_broker")
    text = text.replace("settings_broker=", "system_broker=")
    text = text.replace(
        "policy=settings-route-only-save-broker",
        "policy=rockbox-clock-plus-settings-save-system-broker",
    )
    return text.encode("ascii")


def patch_usb_guard(data: bytes) -> bytes:
    text = data.decode("ascii")
    text = text.replace(
        'BUILD="y2-v88-usb-readback-repair"',
        'BUILD="y2-v99-first-connect-usb-repair"',
        1,
    )
    old = '''if [ "$ROUTE" != "rockbox" ]; then
    log_event "broker=exit reason=effective-route-not-rockbox route=$ROUTE route_wait=$WAIT route_file=$ROUTE_FILE"
    exit 0
fi
'''
    new = '''if [ "$ROUTE" != "rockbox" ] && [ "$ROUTE" != "stock" ]; then
    log_event "broker=exit reason=effective-route-not-player route=$ROUTE route_wait=$WAIT route_file=$ROUTE_FILE"
    exit 0
fi
'''
    if text.count(old) != 1:
        raise RuntimeError("V99 USB route-scope anchor drifted")
    text = text.replace(old, new, 1)

    disconnect = '''        if [ "$LAST_STATE" = "CONFIGURED" ] || [ "$LAST_STATE" = "CONNECTED" ]; then
            log_event "usb=$STATE action=connection-ended"
        fi
        PROMPTED=0
'''
    disconnect_new = '''        if [ "$LAST_STATE" = "CONFIGURED" ] || [ "$LAST_STATE" = "CONNECTED" ]; then
            log_event "usb=$STATE action=connection-ended"
            if [ "$ROUTE" = "rockbox" ]; then
                am force-stop com.innioasis.y2 >> "$LOG" 2>&1
                log_event "usb=$STATE action=stop-hidden-stock-after-rockbox-return"
            fi
        fi
        PROMPTED=0
'''
    if text.count(disconnect) != 1:
        raise RuntimeError("V99 USB disconnect anchor drifted")
    return text.replace(disconnect, disconnect_new, 1).encode("ascii")


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"Unsafe V99 image work path: {IMAGE_WORK}")
    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    for name in ("boot.img", "recovery.img"):
        (IMAGE_WORK / name).write_bytes(members[name])

    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    reports = {}
    for name in ("boot.img", "recovery.img"):
        entries, *_ = PATCHER.ramdisk((IMAGE_WORK / name).read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        payloads = {
            ROUTE_SCRIPT: patch_route_script(source[ROUTE_SCRIPT]),
            ROUTE_GUARD: patch_route_guard(source[ROUTE_GUARD]),
            USB_GUARD: patch_usb_guard(source[USB_GUARD]),
        }
        reports[name] = PATCHER.patch_image(name, payloads)
        members[name] = (IMAGE_WORK / name).read_bytes()
    return reports


def main() -> None:
    for path, label in (
        (BASE, "accepted V88 package"),
        (V99_SYSTEM, "V99 system image"),
        (V99_APK, "V99 APK"),
        (V99_BROKER, "V99 system broker"),
        (V99_LOGO, "V97 black-slot logo"),
    ):
        if not path.is_file():
            raise RuntimeError(f"Missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256:
        raise RuntimeError("Accepted V88 package drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Accepted V88 package failed CRC")
        members = {name: archive.read(name) for name in FIRMWARE_FILES}
    base_hashes = {name: sha256_bytes(data) for name, data in members.items()}

    image_reports = patch_boot_images(members)
    members["logo.bin"] = V99_LOGO.read_bytes()
    members["system.img"] = V99_SYSTEM.read_bytes()
    changed = [name for name in FIRMWARE_FILES
               if sha256_bytes(members[name]) != base_hashes[name]]
    expected_changed = ["boot.img", "recovery.img", "logo.bin", "system.img"]
    if changed != expected_changed:
        raise RuntimeError(f"Unexpected V99 partition delta: {changed}")
    if members["lk.bin"] != zipfile.ZipFile(BASE).read("lk.bin"):
        raise RuntimeError("V99 did not preserve accepted V88 LK")

    selected = v98.v90.v88.v87.v86.v85.parse_selected(
        members["MT6582_Android_scatter.txt"])
    if selected != EXPECTED_SELECTED or any(
            name not in members for name in selected.values()):
        raise RuntimeError("Unexpected V99 full-package partition selection")

    manifest = {
        "package": "y2-v99-runtime-completion-innioasis-full",
        "firmware_build": "y2-v99-runtime-completion",
        "status": "offline validated; awaiting explicit physical flash",
        "base": {"file": BASE.name, "sha256": BASE_SHA256,
                 "physical_status": "V88 accepted"},
        "fixes": [
            "matched native and packaged language resources",
            "volume long-press skip moved to Playback Settings",
            "FM and Bluetooth use correctly bound delayed external activities",
            "wheel haptic zero actively cancels vibration",
            "time/date uses a current-boot root system broker",
            "PictureFlow validates, atomically writes and preloads cover cache",
            "Stock first-connect USB uses the root prompt broker",
            "Rockbox USB disconnect suppresses duplicate recovery and hidden Stock crash",
            "accepted LK backlight behavior restored; bounded route haptics added",
        ],
        "known_physical_limit": (
            "Immediate power-key haptic cannot be proven before the kernel exposes "
            "the vibrator; V99 triggers at the earliest safe init-shell point"
        ),
        "boot_image_patches": image_reports,
        "deferred": [
            "power-button hold/lock and full-wheel unlock",
            "Wi-Fi",
            "public update-safe installer",
        ],
        "physical_write_policy": {
            "ordinary_innioasis_updater": "forbidden",
            "required_writer": "guarded single-process writer",
            "authorization": "separate explicit approval required",
        },
        "full_package_selected_partitions": selected,
        "selected_partition_count": len(selected),
        "changed_from_v88": changed,
        "component_sha256": {
            "apk": sha256(V99_APK),
            "broker": sha256(V99_BROKER),
            "logo.bin": sha256(V99_LOGO),
            "system.img": sha256(V99_SYSTEM),
        },
        "image_sha256": {
            name: sha256_bytes(data) for name, data in sorted(members.items())
            if name != "MT6582_Android_scatter.txt"
        },
        "physical_status": "not physically tested or accepted",
    }
    readme = (
        "Y2 V99 - RUNTIME COMPLETION PHYSICAL-TEST BUILD\n\n"
        "LOCAL TEST ARTIFACT. USE ONLY WITH THE VALIDATED GUARDED WRITER.\n\n"
        "V99 repairs the V98 menu/language mismatch and targets time/date, "
        "wheel haptics, Bluetooth, FM, PictureFlow and USB regressions. It "
        "restores the accepted V88 LK instead of V98's failed backlight patch.\n\n"
        "The three deferred features remain Wi-Fi, a public update-safe "
        "installer, and power-lock/wheel-hold unlock.\n"
    ).encode("utf-8")
    members["V99-READ-ME-FIRST.txt"] = readme
    members["y2-v99-runtime-completion-innioasis-full.json"] = (
        json.dumps(manifest, indent=2) + "\n"
    ).encode("utf-8")

    deterministic_zip(OUT, members)
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "changed_from_v88": changed,
        "lk_preserved": True,
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
