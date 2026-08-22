#!/usr/bin/env python3
"""Focused source gate for P12 V3 screen-off raw volume holds."""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
ROCKBOX = ROOT / "11_rockbox_android/rockbox-y1"
PCM = ROCKBOX / "android/src/org/rockbox/RockboxPCM.java"
MONITOR = ROOT / "00_tools/y2_volume_hold_monitor.c"


def main() -> None:
    pcm = PCM.read_text(encoding="utf-8")
    monitor = MONITOR.read_text(encoding="utf-8")
    checks = {
        "raw_input_is_narrow_and_non_grabbing": all(token in monitor for token in (
            '#define INPUT_PATH "/dev/input/event0"',
            '#define EXPECTED_INPUT_NAME "mtk-kpd"',
            "KEY_VOLUMEUP", "KEY_VOLUMEDOWN",
        )) and "ioctl(input_fd, EVIOCGRAB" not in monitor,
        "single_hold_threshold_and_rearm": all(token in monitor for token in (
            "#define HOLD_MS 650LL", "bool dispatched", "active_code = 0",
            "if (!dispatched && duration_us >= HOLD_MS * 1000LL)",
        )),
        "private_boot_bound_signal": all(token in monitor for token in (
            'ACTION "org.rockbox.action.Y2_SLEEP_VOLUME_HOLD"',
            '"--es", "boot_id", boot_id', '"-p", PACKAGE',
        )) and all(token in pcm for token in (
            "ACTION_SLEEP_VOLUME_HOLD", "Y2BootState.currentBootId()",
            "keyCode == sleepPendingKeyCode",
        )),
        "rockbox_screen_route_setting_gate": all(token in pcm for token in (
            "!power.isScreenOn()", "rbservice.isRockboxRunning()",
            "Y2BootState.isCurrentFirmwareRoute(",
            "RockboxFramebuffer.isVolumeLongPressSkipEnabled()",
        )),
        "short_press_unchanged_hold_restored_once": all(token in pcm for token in (
            "rememberSleepVolumeChange(previousVolume, volume);",
            "postVolume(volume);", "audiomanager.setStreamVolume(streamtype, baseVolume, 0);",
            "RockboxFramebuffer.dispatchSleepVolumeLongPress(keyCode)",
            "clearSleepPendingVolume();",
        )),
        "legacy_broadcast_classifier_disconnected": (
            "sleepVolumeLongPress.onVolumeChange" not in pcm
            and "handleSleepVolumeChange" not in pcm
        ),
    }
    for name, passed in checks.items():
        print(f"[{'PASS' if passed else 'FAIL'}] {name}")
    subprocess.run(["git", "diff", "--check"], cwd=ROCKBOX, check=True)
    passed = sum(checks.values())
    print(f"P12 raw-volume gate: {passed}/{len(checks)} passed")
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
