#!/usr/bin/env python3
"""Read-only offline validator for Beta V2 Now Playing navigation."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ROCKBOX = ROOT / "11_rockbox_android" / "rockbox-y1"
KEYMAP = ROCKBOX / "apps" / "keymaps" / "keymap-android.c"
WPS = ROCKBOX / "apps" / "gui" / "wps.c"
ANDROID_BUTTONS = (
    ROCKBOX
    / "firmware"
    / "target"
    / "hosted"
    / "android"
    / "app"
    / "button-application.c"
)
ACTION = ROCKBOX / "apps" / "action.c"
ONPLAY = ROCKBOX / "apps" / "onplay.c"
FRAMEBUFFER = (
    ROCKBOX / "android" / "src" / "org" / "rockbox" / "RockboxFramebuffer.java"
)

MAPPING_RE = re.compile(
    r"\{\s*(ACTION_[A-Z0-9_]+)\s*,\s*"
    r"(BUTTON_[A-Z0-9_]+(?:\s*\|\s*BUTTON_[A-Z0-9_]+)*)\s*,\s*"
    r"(BUTTON_[A-Z0-9_]+(?:\s*\|\s*BUTTON_[A-Z0-9_]+)*)\s*\}"
)


def normalized(expression: str) -> str:
    """Normalize a button expression without changing its token order."""
    return "|".join(part.strip() for part in expression.split("|"))


def mapping_block(source: str) -> str:
    match = re.search(
        r"static const struct button_mapping button_context_wps\[\]\s*=\s*\{"
        r"(?P<body>.*?)"
        r"LAST_ITEM_IN_LIST\s*\n\};\s*/\* button_context_wps \*/",
        source,
        re.DOTALL,
    )
    if match is None:
        raise ValueError("button_context_wps mapping block was not found")
    return match.group("body")


def parsed_mappings(source: str) -> list[tuple[str, str, str]]:
    return [
        (action, normalized(button), normalized(prerequisite))
        for action, button, prerequisite in MAPPING_RE.findall(mapping_block(source))
    ]


def mapped_action(
    mappings: list[tuple[str, str, str]], current: str, previous: str
) -> str:
    """Model the exact-prerequisite path used by action_code_worker()."""
    matches = [
        action
        for action, button, prerequisite in mappings
        if button == current and prerequisite == previous
    ]
    if len(matches) > 1:
        raise ValueError(f"ambiguous mapping for {current=} {previous=}: {matches}")
    return matches[0] if matches else "ACTION_NONE"


def main() -> None:
    required = (KEYMAP, WPS, ANDROID_BUTTONS, ACTION, ONPLAY, FRAMEBUFFER)
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise SystemExit("Missing required source: " + ", ".join(missing))

    keymap = KEYMAP.read_text(encoding="utf-8")
    wps = WPS.read_text(encoding="utf-8")
    android_buttons = ANDROID_BUTTONS.read_text(encoding="utf-8")
    action = ACTION.read_text(encoding="utf-8")
    onplay = ONPLAY.read_text(encoding="utf-8")
    framebuffer = FRAMEBUFFER.read_text(encoding="utf-8")
    mappings = parsed_mappings(keymap)

    checks: list[tuple[str, bool, str]] = []

    def check(name: str, passed: bool, detail: str) -> None:
        checks.append((name, passed, detail))

    back_mappings = [entry for entry in mappings if "BUTTON_BACK" in entry[1]]
    expected_back = [
        ("ACTION_WPS_MENU", "BUTTON_BACK|BUTTON_REL", "BUTTON_BACK"),
        ("ACTION_WPS_BROWSE", "BUTTON_BACK|BUTTON_REPEAT", "BUTTON_BACK"),
    ]
    check(
        "exclusive_back_mappings",
        back_mappings == expected_back,
        "Back has only short-root and first-repeat-browser mappings",
    )

    menu_mappings = [entry for entry in mappings if "BUTTON_MENU" in entry[1]]
    expected_menu = [
        ("ACTION_WPS_MENU", "BUTTON_MENU|BUTTON_REL", "BUTTON_MENU"),
        ("ACTION_WPS_CONTEXT", "BUTTON_MENU|BUTTON_REPEAT", "BUTTON_MENU"),
    ]
    check(
        "menu_compatibility_mappings",
        menu_mappings == expected_menu,
        "Menu keeps short-root and long-context compatibility",
    )

    centre_mappings = [
        entry for entry in mappings if "BUTTON_DPAD_CENTER" in entry[1]
    ]
    expected_centre = [
        (
            "ACTION_WPS_PLAY",
            "BUTTON_DPAD_CENTER|BUTTON_REL",
            "BUTTON_DPAD_CENTER",
        ),
        (
            "ACTION_WPS_CONTEXT",
            "BUTTON_DPAD_CENTER|BUTTON_REPEAT",
            "BUTTON_DPAD_CENTER",
        ),
    ]
    check(
        "exclusive_centre_mappings",
        centre_mappings == expected_centre,
        "Centre has only short play/pause and first-repeat context mappings",
    )

    short_back = [
        mapped_action(mappings, "BUTTON_BACK", "BUTTON_NONE|BUTTON_REL"),
        mapped_action(mappings, "BUTTON_BACK|BUTTON_REL", "BUTTON_BACK"),
    ]
    check(
        "short_back_sequence",
        short_back == ["ACTION_NONE", "ACTION_WPS_MENU"],
        f"press/release resolves once: {short_back}",
    )

    long_back = [
        mapped_action(mappings, "BUTTON_BACK", "BUTTON_NONE|BUTTON_REL"),
        mapped_action(mappings, "BUTTON_BACK|BUTTON_REPEAT", "BUTTON_BACK"),
        mapped_action(
            mappings,
            "BUTTON_BACK|BUTTON_REPEAT",
            "BUTTON_BACK|BUTTON_REPEAT",
        ),
        mapped_action(
            mappings,
            "BUTTON_BACK|BUTTON_REL",
            "BUTTON_BACK|BUTTON_REPEAT",
        ),
    ]
    check(
        "long_back_sequence",
        long_back
        == ["ACTION_NONE", "ACTION_WPS_BROWSE", "ACTION_NONE", "ACTION_NONE"],
        f"hold resolves once without release-through: {long_back}",
    )

    short_centre = [
        mapped_action(
            mappings,
            "BUTTON_DPAD_CENTER",
            "BUTTON_NONE|BUTTON_REL",
        ),
        mapped_action(
            mappings,
            "BUTTON_DPAD_CENTER|BUTTON_REL",
            "BUTTON_DPAD_CENTER",
        ),
    ]
    check(
        "short_centre_sequence",
        short_centre == ["ACTION_NONE", "ACTION_WPS_PLAY"],
        f"press/release toggles playback once: {short_centre}",
    )

    long_centre = [
        mapped_action(
            mappings,
            "BUTTON_DPAD_CENTER",
            "BUTTON_NONE|BUTTON_REL",
        ),
        mapped_action(
            mappings,
            "BUTTON_DPAD_CENTER|BUTTON_REPEAT",
            "BUTTON_DPAD_CENTER",
        ),
        mapped_action(
            mappings,
            "BUTTON_DPAD_CENTER|BUTTON_REL",
            "BUTTON_DPAD_CENTER|BUTTON_REPEAT",
        ),
    ]
    check(
        "long_centre_sequence",
        long_centre == ["ACTION_NONE", "ACTION_WPS_CONTEXT", "ACTION_NONE"],
        f"hold opens context once without play/pause release-through: {long_centre}",
    )

    check(
        "wps_destinations",
        re.search(
            r"case\s+ACTION_WPS_BROWSE\s*:\s*"
            r"gwps_leave_wps\(true\)\s*;\s*"
            r"return\s+GO_TO_PREVIOUS_BROWSER\s*;",
            wps,
        )
        is not None
        and re.search(
            r"case\s+ACTION_WPS_MENU\s*:\s*"
            r"gwps_leave_wps\(true\)\s*;\s*return\s+GO_TO_ROOT\s*;",
            wps,
        )
        is not None,
        "WPS browse returns to prior browser; WPS menu returns to root",
    )

    check(
        "android_back_translation",
        re.search(
            r"case\s+KEYCODE_BACK\s*:\s*return\s+BUTTON_BACK\s*;",
            android_buttons,
        )
        is not None,
        "Android keycode 4 reaches the Rockbox Back mapping",
    )

    check(
        "android_centre_translation_and_complete_hold",
        re.search(
            r"case\s+KEYCODE_ENTER\s*:\s*return\s+BUTTON_DPAD_CENTER\s*;",
            android_buttons,
        )
        is not None
        and "CENTER_KEYCODE = KeyEvent.KEYCODE_ENTER" in framebuffer
        and "LONG_PRESS_DURATION_MS = 1000" in framebuffer
        and re.search(
            r"centerLongPressRunnable\s*=.*?"
            r"buttonHandler\(CENTER_KEYCODE,\s*true\);\s*"
            r"buttonHandlerRepeat\(CENTER_KEYCODE\);",
            framebuffer,
            re.DOTALL,
        )
        is not None
        and re.search(
            r"if\s*\(centerLongPressDetected\).*?"
            r"buttonHandler\(keyCode,\s*false\)",
            framebuffer,
            re.DOTALL,
        )
        is not None,
        "Y2 Centre keycode 66 emits down/repeat/release around the one-second hold",
    )

    check(
        "android_centre_repeat_is_timer_owned",
        re.search(
            r"else\s+if\s*\(keyCode\s*==\s*CENTER_KEYCODE\)\s*\{.*?"
            r"return\s+true\s*;",
            framebuffer,
            re.DOTALL,
        )
        is not None,
        "Android repeat cadence is consumed so the timer emits one deterministic hold",
    )

    check(
        "prerequisite_engine_contract",
        "cur->items[i].pre_button_code == last->button" in action
        and "cur->items[i].pre_button_code == BUTTON_NONE" in action,
        "action lookup retains exact prerequisite matching",
    )

    check(
        "context_dispatch_and_bookmark_access",
        re.search(
            r"case\s+ACTION_WPS_CONTEXT\s*:\s*\{.*?"
            r"onplay\(state->id3->path,\s*"
            r"FILE_ATTR_AUDIO,\s*CONTEXT_WPS",
            wps,
            re.DOTALL,
        )
        is not None
        and "MAKE_ONPLAYMENU(bookmark_menu" in onplay
        and "&bookmark_menu," in onplay,
        "Centre hold reaches the WPS context menu containing Bookmarks",
    )

    passed = sum(result for _, result, _ in checks)
    total = len(checks)
    for name, result, detail in checks:
        print(f"{'PASS' if result else 'FAIL'} {name}: {detail}")
    print(f"Checks: {passed}/{total} passed")
    print("Device action: none")
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
