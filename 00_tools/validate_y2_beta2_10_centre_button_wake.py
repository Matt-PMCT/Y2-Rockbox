#!/usr/bin/env python3
"""Deterministic source-contract gate for Beta v1.2.0 P03 / original Gate 10."""

from __future__ import annotations

import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ROCKBOX = ROOT / "11_rockbox_android" / "rockbox-y1"
ANDROID = ROCKBOX / "android"
APP = ANDROID / "src" / "org" / "rockbox"
MANIFEST = ANDROID / "AndroidManifest.xml"
FRAMEBUFFER = APP / "RockboxFramebuffer.java"
ROUTE_RECEIVER = APP / "Y2FirmwareRouteReceiver.java"
V69_SYSTEM_BUILDER = ROOT / "00_tools" / "build_y2_rockbox_v69_system.sh"
V70_IMAGE_VALIDATOR = ROOT / "00_tools" / "validate_y2_v70_packaged_system.sh"
V81_SYSTEM_BUILDER = ROOT / "00_tools" / "build_y2_rockbox_v81_system.sh"
WAKE_IMPLEMENTATION_COMMIT = "caac3a758957dfa787a6341b059e683ae9a40f5f"
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def git(*args: str, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def ordered(text: str, *tokens: str) -> bool:
    cursor = -1
    for token in tokens:
        cursor = text.find(token, cursor + 1)
        if cursor < 0:
            return False
    return True


def method_body(text: str, signature: str, next_signature: str) -> str:
    start = text.index(signature)
    end = text.index(next_signature, start)
    return text[start:end]


def main() -> None:
    required = (
        MANIFEST,
        FRAMEBUFFER,
        ROUTE_RECEIVER,
        V69_SYSTEM_BUILDER,
        V70_IMAGE_VALIDATOR,
        V81_SYSTEM_BUILDER,
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("Missing required P03 inputs: " + ", ".join(missing))

    framebuffer = FRAMEBUFFER.read_text(encoding="utf-8")
    receiver = ROUTE_RECEIVER.read_text(encoding="utf-8")
    v69_builder = V69_SYSTEM_BUILDER.read_text(encoding="utf-8")
    v70_validator = V70_IMAGE_VALIDATOR.read_text(encoding="utf-8")
    v81_builder = V81_SYSTEM_BUILDER.read_text(encoding="utf-8")
    key_down = method_body(
        framebuffer,
        "public boolean onKeyDown(int keyCode, KeyEvent event)",
        "public boolean onKeyUp(int keyCode, KeyEvent event)",
    )
    key_up = method_body(
        framebuffer,
        "public boolean onKeyUp(int keyCode, KeyEvent event)",
        "private int getDpi()",
    )
    wake_route = receiver[receiver.index("private void reassertRockboxAfterWake"):]

    manifest = ET.parse(MANIFEST).getroot()
    receivers = manifest.findall("./application/receiver")
    route_manifest = next(
        (node for node in receivers
         if node.get(ANDROID_NS + "name") == ".Y2FirmwareRouteReceiver"),
        None,
    )
    actions = set()
    if route_manifest is not None:
        actions = {
            action.get(ANDROID_NS + "name")
            for action in route_manifest.findall("./intent-filter/action")
        }
    activities = manifest.findall("./application/activity")
    rockbox_activity = next(
        (node for node in activities
         if node.get(ANDROID_NS + "name") == ".RockboxActivity"),
        None,
    )

    gitlink = git("rev-parse", "HEAD:11_rockbox_android/rockbox-y1")
    source_head = git("rev-parse", "HEAD", cwd=ROCKBOX)
    implementation_ancestor = git(
        "merge-base", "--is-ancestor", WAKE_IMPLEMENTATION_COMMIT, "HEAD",
        cwd=ROCKBOX,
    )

    checks: list[tuple[str, bool, str]] = [
        (
            "pinned_source_identity",
            gitlink.returncode == 0
            and source_head.returncode == 0
            and gitlink.stdout.strip() == source_head.stdout.strip(),
            "the populated Rockbox source matches the parent repository gitlink",
        ),
        (
            "wake_implementation_ancestry",
            implementation_ancestor.returncode == 0,
            "the pinned source contains the integrated wake-owner implementation",
        ),
        (
            "screen_on_manifest_route",
            route_manifest is not None
            and route_manifest.get(ANDROID_NS + "enabled") == "true"
            and route_manifest.get(ANDROID_NS + "exported") == "true"
            and route_manifest.get(ANDROID_NS + "process") == ":route"
            and "android.intent.action.SCREEN_ON" in actions,
            "SCREEN_ON is handled by the isolated firmware-route receiver",
        ),
        (
            "existing_activity_reuse",
            rockbox_activity is not None
            and rockbox_activity.get(ANDROID_NS + "launchMode") == "singleTask"
            and all(token in wake_route for token in (
                "Intent.FLAG_ACTIVITY_NEW_TASK",
                "Intent.FLAG_ACTIVITY_CLEAR_TOP",
                "Intent.FLAG_ACTIVITY_SINGLE_TOP",
            )),
            "wake reuses the existing Rockbox task instead of replacing its screen",
        ),
        (
            "rockbox_only_post_boot_reassert",
            ordered(
                wake_route,
                "Y2BootState.isCurrentFirmwareRoute(",
                "Y2BootState.BOOT_ROCKBOX",
                "Y2FirmwareRouteProperty.isAndroidBootCompleted()",
                'Y2BootState.prepareRockboxLaunch(context, "screen-on-route-owner")',
                "context.startActivity(activity)",
            ),
            "foreground ownership is reasserted only for a completed Rockbox boot",
        ),
        (
            "centre_enter_contract",
            "private static final int CENTER_KEYCODE = KeyEvent.KEYCODE_ENTER; // 66"
            in framebuffer,
            "the physical centre control remains Android ENTER / keycode 66",
        ),
        (
            "wake_dropped_keylayouts_created",
            "mtk-tpd.kl mtk-tpd-kpd.kl" in v69_builder
            and "ENTER             WAKE_DROPPED" in v69_builder,
            "both device-specific keylayouts are created with ENTER WAKE_DROPPED",
        ),
        (
            "wake_dropped_packaged_image_checks",
            all(name in v70_validator and name in v81_builder for name in (
                "mtk-tpd.kl", "mtk-tpd-kpd.kl", "WAKE_DROPPED",
            )),
            "the packaged-system lineage reads back and verifies both wake keylayouts",
        ),
        (
            "orphan_release_suppression",
            ordered(
                key_up,
                "longPressHandler.removeCallbacks(centerLongPressRunnable)",
                "if (!centerKeyDownObserved)",
                "consumed orphan center key-up after WAKE_DROPPED wake",
                "return true",
                "centerKeyDownObserved = false",
                "buttonHandler(keyCode, true)",
                "buttonHandler(keyCode, false)",
            ),
            "a wake-only orphan release is consumed before any Rockbox click dispatch",
        ),
        (
            "awake_press_pair_preserved",
            ordered(
                key_down,
                "event.getRepeatCount() == 0",
                "centerKeyDownObserved = true",
                "longPressHandler.postDelayed",
                "return true",
            )
            and "buttonHandler(keyCode, true)" in key_up
            and "buttonHandler(keyCode, false)" in key_up,
            "an ordinary awake centre press still produces one native press/release pair",
        ),
        (
            "wake_path_does_not_control_audio",
            not any(token in wake_route for token in (
                "stopService(", "RockboxPCM", "MediaPlayer", "AudioManager",
                "MEDIA_BUTTON", "KEYCODE_MEDIA_PLAY_PAUSE",
            )),
            "the screen-on path changes task ownership only and does not touch playback",
        ),
        (
            "diagnostic_evidence_points",
            "FirmwareRoute:screen-on reasserted existing Rockbox task ownership"
            in wake_route
            and "RockboxFramebuffer:consumed orphan center key-up after WAKE_DROPPED wake"
            in key_up,
            "physical testing can identify both foreground reassert and release suppression",
        ),
    ]

    failures = 0
    for name, passed, detail in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")
        if not passed:
            failures += 1

    print(f"RESULT: {len(checks) - failures}/{len(checks)} checks passed")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
