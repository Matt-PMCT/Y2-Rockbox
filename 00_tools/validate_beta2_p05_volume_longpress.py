#!/usr/bin/env python3
"""Focused offline gate for Beta 2 P05 / original Gate 12."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
RB = ROOT / "11_rockbox_android" / "rockbox-y1"
ANDROID = RB / "firmware" / "target" / "hosted" / "android"


def main() -> None:
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append((name, passed, detail))

    settings_h = (RB / "apps" / "settings.h").read_text()
    settings_list = (RB / "apps" / "settings_list.c").read_text()
    playback_menu = (RB / "apps" / "menus" / "playback_menu.c").read_text()
    main_menu = (RB / "apps" / "menus" / "main_menu.c").read_text()
    sources = (RB / "firmware" / "SOURCES").read_text()
    button = (ANDROID / "button-android.c").read_text()
    state_source = (ANDROID / "volume-longpress.c").read_text()

    check(
        "setting_default_off",
        "bool volume_longpress_skip" in settings_h
        and "OFFON_SETTING(0, volume_longpress_skip" in settings_list
        and 'false, "volume longpress skip"' in settings_list,
        "setting is persisted and defaults to disabled",
    )
    check(
        "playback_settings_placement",
        "&volume_longpress_skip," in playback_menu
        and "&volume_longpress_skip," not in main_menu,
        "setting remains under Playback Settings only",
    )
    check(
        "state_machine_built",
        "target/hosted/android/volume-longpress.c" in sources
        and '#include "volume-longpress.h"' in button,
        "focused state machine is part of Android firmware sources",
    )
    check(
        "short_press_volume_mapping",
        "VOLUME_LONGPRESS_VOLUME_UP" in button
        and "VOLUME_LONGPRESS_VOLUME_DOWN" in button
        and "button_queue_post(button | BUTTON_REL, 0);" in button,
        "enabled short presses emit one complete volume event",
    )
    check(
        "held_skip_mapping",
        "VOLUME_LONGPRESS_NEXT ? BUTTON_MEDIA_NEXT" in button
        and "VOLUME_LONGPRESS_PREVIOUS ? BUTTON_MEDIA_PREV" in button
        and "state->triggered |= key;" in state_source,
        "held up/down map to next/previous and latch after one action",
    )

    cc = os.environ.get("CC", "cc")
    with tempfile.TemporaryDirectory(prefix="y2-p05-volume-longpress-") as tmp:
        executable = Path(tmp) / "test_y2_volume_longpress"
        compile_result = subprocess.run(
            [
                cc,
                "-std=c99",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-I",
                str(ANDROID),
                str(ROOT / "00_tools" / "test_y2_volume_longpress.c"),
                str(ANDROID / "volume-longpress.c"),
                "-o",
                str(executable),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if compile_result.returncode == 0:
            test_result = subprocess.run(
                [str(executable)], capture_output=True, text=True, timeout=30
            )
            detail = (test_result.stdout or test_result.stderr).strip()
            passed = test_result.returncode == 0
        else:
            detail = compile_result.stderr.strip()
            passed = False
        check("state_machine_unit_tests", passed, detail)

    for name, passed, detail in checks:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}: {detail}")

    passed_count = sum(passed for _, passed, _ in checks)
    print(f"P05 offline gate: {passed_count}/{len(checks)} passed")
    if passed_count != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
