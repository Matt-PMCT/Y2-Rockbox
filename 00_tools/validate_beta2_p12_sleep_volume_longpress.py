#!/usr/bin/env python3
"""Focused host test for P12 V2 screen-off volume hold classification."""

from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
JAVA_SOURCE = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
               / "Y2SleepVolumeLongPress.java")
JAVA_TEST = ROOT / "00_tools/TestY2SleepVolumeLongPress.java"


def main() -> None:
    pcm = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
           / "RockboxPCM.java").read_text(encoding="utf-8")
    framebuffer = (ROOT / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
                   / "RockboxFramebuffer.java").read_text(encoding="utf-8")
    native = (ROOT / "11_rockbox_android/rockbox-y1/firmware/target/hosted/android"
              / "button-android.c").read_text(encoding="utf-8")
    checks = [
        ("existing_volume_broadcast_hook",
         'new IntentFilter("android.media.VOLUME_CHANGED_ACTION")' in pcm),
        ("screen_off_and_setting_gate",
         "!power.isScreenOn()" in pcm
         and "isVolumeLongPressSkipEnabled" in pcm + framebuffer + native),
        ("bounded_hold_classifier",
         "REQUIRED_EVENTS = 3" in JAVA_SOURCE.read_text(encoding="utf-8")
         and "MAX_EVENT_GAP_MS = 700" in JAVA_SOURCE.read_text(encoding="utf-8")),
        ("volume_restore_and_repeat_suppression",
         "setStreamVolume(streamtype, baseVolume, 0)" in pcm
         and "SleepVolumeLongPress:suppressed held repeat" in pcm),
        ("native_single_skip_dispatch",
         "dispatchSleepVolumeLongPress" in framebuffer + native
         and "button_queue_post(button, 0);" in native),
    ]

    with tempfile.TemporaryDirectory(prefix="p12-sleep-volume-") as name:
        compile_result = subprocess.run(
            ["javac", "-d", name, str(JAVA_SOURCE), str(JAVA_TEST)],
            capture_output=True, text=True, timeout=30)
        if compile_result.returncode == 0:
            test_result = subprocess.run(
                ["java", "-cp", name, "org.rockbox.TestY2SleepVolumeLongPress"],
                capture_output=True, text=True, timeout=30)
            java_passed = test_result.returncode == 0
            java_detail = (test_result.stdout or test_result.stderr).strip()
        else:
            java_passed = False
            java_detail = compile_result.stderr.strip()
            if "Unable to locate a Java Runtime" in java_detail:
                container_test = subprocess.run(
                    [
                        "docker", "run", "--rm", "--platform", "linux/amd64",
                        "-v", f"{ROOT}:/workspace/y2-rbox",
                        "y2-legacy-android:20260804", "bash", "-lc",
                        "rm -rf /tmp/p12-sleep-volume && "
                        "mkdir -p /tmp/p12-sleep-volume && "
                        "javac -d /tmp/p12-sleep-volume "
                        "/workspace/y2-rbox/11_rockbox_android/rockbox-y1/"
                        "android/src/org/rockbox/Y2SleepVolumeLongPress.java "
                        "/workspace/y2-rbox/00_tools/TestY2SleepVolumeLongPress.java && "
                        "java -cp /tmp/p12-sleep-volume "
                        "org.rockbox.TestY2SleepVolumeLongPress",
                    ], capture_output=True, text=True, timeout=60)
                java_passed = container_test.returncode == 0
                java_detail = (container_test.stdout
                               or container_test.stderr).strip()
        checks.append(("classifier_transition_tests", java_passed))

    for label, passed in checks:
        detail = java_detail if label == "classifier_transition_tests" else label
        print(f"[{'PASS' if passed else 'FAIL'}] {label}: {detail}")
    count = sum(passed for _, passed in checks)
    print(f"P12 sleep-volume gate: {count}/{len(checks)} passed")
    if count != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
