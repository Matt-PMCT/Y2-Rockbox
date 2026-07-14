# Y2 Rockbox System Prototype V23 Boot Authority Plan

Date: 2026-07-14

Status: implementation in progress.

## Intent

V23 is a boot-flow authority build based on `BOOT_FLOW_QUESTIONS.txt` and `Y2_TARGET_BOOT_FLOW_SEQUENCE.md`.

The goal is to make the saved Boot Settings mapping the source of truth for boot routing:

```text
Boot Settings rules the route.
Rockbox route means Rockbox stays foregrounded.
Stock route means Rockbox stays blocked until a later explicit Rockbox route.
Default means use the no-button route.
```

## Scope

V23 changes boot routing only.

In scope:

- V23 marker/config/resource version.
- Replace `None` action with `Default`.
- Route-based launch authority instead of timer-based Stock lockout.
- Explicit Rockbox selection clears stale Stock block/lockout state.
- Boot Settings `Save & Exit` saves mappings and requests a reboot.
- Back with unsaved changes prompts for `Save & Exit` or `Cancel`.
- Rockbox-selected route reasserts Rockbox after storage, USB, media scanner, or activity interruptions.
- Conservative system-level foreground support for Rockbox launch/reassert only.
- Marker logs for detected button, resolved action, selected route, route policy, stale lockout clearing, reboot request, and system/root foreground attempts.

Out of scope:

- FM radio changes.
- Bluetooth changes.
- PictureFlow or database feature changes.
- Disabling, killing, hiding, or modifying stock firmware apps/services.
- Guaranteed true pre-Android button detection if it cannot be achieved from the current `system.img` route.

## Target Defaults

```text
No button  -> Rockbox
MENU       -> Stock firmware
Center     -> Boot Settings
Left       -> Default
Right      -> Default
Play/Pause -> Default
```

`Default` resolves to the saved no-button action.

## Implementation Notes

The existing Android-level boot-key capture remains the practical test hook unless earlier boot/input-layer detection is proven available. For V23 it should be visually quiet: no normal Y2 countdown/help screen. Marker logs must clearly state that this is still Android-level detection if that remains true.

V22 bug to fix:

```text
prepareRockboxLaunch selected Rockbox but did not clear stockLockoutUntilMs,
so a later explicit Rockbox route could still be denied by an old Stock timer.
```

V23 should remove the timer as the source of truth. Stock remains selected until the user explicitly chooses a Rockbox route, but once Rockbox is chosen, old Stock state must not deny launch.

## Build Identity

```text
Marker: y2_rockbox_v23_boot_authority_marker.txt
APK dir: 12_build_outputs/rockbox-android-y2-v23
APK: 12_build_outputs/rockbox-android-y2-v23/rockbox-y2-v23-boot-authority.apk
Resource zip: 12_build_outputs/rockbox-android-y2-v23/rockbox-y2-v23-boot-authority-full.zip
Flash package: 12_build_outputs/y2-rockbox-system-prototype-rom-v23-boot-authority.zip
Raw package dir: 12_build_outputs/y2-rockbox-system-prototype-v23-boot-authority-fullraw
```

## Physical Test Focus After Flash

1. No-button boot follows the saved no-button action and should default to Rockbox.
2. MENU-held boot selects Stock and Rockbox does not appear afterward.
3. Center-held boot opens Boot Settings.
4. Left/Right/Play default mappings act like no-button.
5. Changing mappings in Boot Settings and pressing `Save & Exit` saves and reboots.
6. Back with unsaved settings shows the save/cancel prompt.
7. After selecting Rockbox, USB/storage/media interruptions should return to Rockbox foreground.
8. After selecting Stock, storage/media/USB events must not relaunch Rockbox.
9. Marker logs should show resolved actions and any system/root foreground attempts.

