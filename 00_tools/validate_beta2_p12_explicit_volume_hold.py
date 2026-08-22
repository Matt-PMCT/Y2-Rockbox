#!/usr/bin/env python3
"""Focused source gate for P12 V5 explicit screen-off hold delivery."""

from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
ROCKBOX = ROOT / "11_rockbox_android/rockbox-y1"
PCM = ROCKBOX / "android/src/org/rockbox/RockboxPCM.java"
RECEIVER = ROCKBOX / "android/src/org/rockbox/Y2SleepVolumeHoldReceiver.java"
MANIFEST = ROCKBOX / "android/AndroidManifest.xml"
MONITOR = ROOT / "00_tools/y2_volume_hold_monitor_v5.c"


def main() -> None:
    pcm = PCM.read_text(encoding="utf-8")
    receiver = RECEIVER.read_text(encoding="utf-8")
    manifest = MANIFEST.read_text(encoding="utf-8")
    monitor = MONITOR.read_text(encoding="utf-8")
    checks = {
        "raw_input_is_narrow_and_non_grabbing": all(token in monitor for token in (
            '#define INPUT_PATH "/dev/input/event0"',
            '#define EXPECTED_INPUT_NAME "mtk-kpd"',
            "KEY_VOLUMEUP", "KEY_VOLUMEDOWN",
        )) and "EVIOCGRAB" not in monitor,
        "single_hold_threshold_and_rearm": all(token in monitor for token in (
            "#define HOLD_MS 650LL", "bool dispatched", "active_code = 0",
            "if (!dispatched && duration_us >= HOLD_MS * 1000LL)",
        )),
        "explicit_component_transport": all(token in monitor for token in (
            '#define COMPONENT "org.rockbox/.Y2SleepVolumeHoldReceiver"',
            '"-a", ACTION, "-n", COMPONENT',
            '"--es", "boot_id", boot_id',
            "waitpid(child, &status, WNOHANG)",
            "VolumeHold:explicit signal complete",
        )) and '"-p", PACKAGE' not in monitor,
        "persistent_transport_diagnostics": all(token in monitor for token in (
            '#define SD_LOG_PATH "/storage/sdcard0/y2_p12_volume_hold_v5.log"',
            "O_WRONLY | O_CREAT | O_APPEND", "fsync(fd)",
            "VolumeHold:down code=", "VolumeHold:up code=",
            "VolumeHold:explicit signal timeout",
        )),
        "manifest_receiver_and_wake_lock": all(token in manifest for token in (
            'android:name=".Y2SleepVolumeHoldReceiver"',
            'android:name="org.rockbox.action.Y2_SLEEP_VOLUME_HOLD"',
            'android.permission.WAKE_LOCK',
        )) and all(token in receiver for token in (
            "PowerManager.PARTIAL_WAKE_LOCK", "wakeLock.acquire(WAKE_TIMEOUT_MS)",
            "RockboxPCM.receiveSleepVolumeHoldSignal(", "context, intent);",
            "wakeLock.release()",
        )),
        "boot_screen_playback_route_setting_gate": all(token in pcm for token in (
            "bootId.equals(Y2BootState.currentBootId())", "!power.isScreenOn()",
            "rbservice.isRockboxRunning()",
            "getPlayState() == AudioTrack.PLAYSTATE_PLAYING",
            "Y2BootState.isCurrentFirmwareRoute(",
            "RockboxFramebuffer.isVolumeLongPressSkipEnabled()",
        )),
        "short_press_restore_and_one_skip": all(token in pcm for token in (
            "rememberSleepVolumeChange(previousVolume, volume);", "postVolume(volume);",
            "audiomanager.setStreamVolume(streamtype, baseVolume, 0);",
            "RockboxFramebuffer.dispatchSleepVolumeLongPress(keyCode)",
            "clearSleepPendingVolume();", "matchingPending || boundaryHold",
        )),
    }
    for name, passed in checks.items():
        print(f"[{'PASS' if passed else 'FAIL'}] {name}")
    subprocess.run(["git", "diff", "--check"], cwd=ROCKBOX, check=True)
    passed = sum(checks.values())
    print(f"P12 explicit-volume gate: {passed}/{len(checks)} passed")
    if passed != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
