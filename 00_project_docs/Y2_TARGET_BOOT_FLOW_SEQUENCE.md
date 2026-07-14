# Y2 Target Boot Flow Sequence

Date: 2026-07-14

Status: target behavior defined from `BOOT_FLOW_QUESTIONS.txt`; not yet implemented.

## Primary Goal

The boot settings page is the authority for boot routing. The device should boot according to the saved mapping for the button state detected at power-up. Once a route is selected, that route must win over stock launcher behavior, media scanner dialogs, USB/storage broadcasts, and stale state from earlier boots.

## Target User Flow

1. User powers on or reboots the Y2.
2. The boot layer reads the currently held button state as early as possible.
3. No Y2 boot-choice/countdown screen should be shown during normal boot.
4. The saved boot settings mapping is applied:
   - no button uses the saved no-button/default firmware choice
   - MENU uses the saved MENU action
   - Center uses the saved Center action
   - Left uses the saved Left action
   - Right uses the saved Right action
   - Play/Pause uses the saved Play/Pause action
5. The selected action is executed:
   - `Rockbox` launches Rockbox and keeps it in the foreground
   - `Stock firmware` leaves/launches stock and blocks Rockbox until Rockbox is manually selected again
   - `Boot settings` opens the boot settings page
   - `Default` behaves exactly like the saved no-button action

## Default Mapping

Initial defaults:

```text
No button  -> Rockbox
MENU       -> Stock firmware
Center     -> Boot settings
Left       -> Default
Right      -> Default
Play/Pause -> Default
```

The boot settings page must let the user edit every row. Each physical button row should offer:

```text
Rockbox
Stock firmware
Boot settings
Default
```

`Default` means "do whatever no-button power-up currently does." It is not a separate destination.

## Boot Settings Rules

Boot Settings is only reachable during power-up when the configured Boot Settings button is held. It should not be exposed as a normal Rockbox shortcut or stock launcher route in the target flow.

Changes do not take effect while editing. They take effect only after `Save & Exit`.

Save/back behavior:

1. `Save & Exit` saves mappings and forces a device restart.
2. After restart, the normal power-up button detection runs again and applies the saved settings.
3. If the user presses Back with unsaved changes, show a prompt:
   - `Save & Exit` saves settings and restarts.
   - `Cancel` dismisses the prompt and returns to the Boot Settings landing page.
4. Back with no unsaved changes should return to the Boot Settings landing page or exit without launching Rockbox.

Boot Settings must not launch Rockbox just because it was opened or closed. Rockbox launches only when the resolved selected action is `Rockbox`.

## Rockbox Authority Rules

When Rockbox is selected:

1. Rockbox must launch using the strongest available mechanism, including root access if required.
2. Rockbox must stay in the foreground after USB, storage, media scanner, activity pause/stop, and launcher interruptions.
3. The stock firmware should not become visible after a Rockbox-selected boot unless the user explicitly selects Stock firmware at a later power-up or changes the no-button/default mapping to Stock firmware.
4. Storage/media reassert logic should aggressively foreground Rockbox when the selected route is Rockbox.

## Stock Authority Rules

When Stock firmware is selected:

1. Rockbox must be blocked until the user manually selects Rockbox again through a later power-up button route or saved boot setting.
2. This should not be a fixed timer lockout. A stale Stock lockout must not prevent a later explicit Rockbox selection.
3. Storage/media/USB events must not relaunch Rockbox while Stock firmware is the selected route.

## Required State Model

Persistent settings:

```text
noButtonAction = rockbox|stock|settings
menuAction     = rockbox|stock|settings|default
centerAction   = rockbox|stock|settings|default
leftAction     = rockbox|stock|settings|default
rightAction    = rockbox|stock|settings|default
playAction     = rockbox|stock|settings|default
```

Session state:

```text
bootSessionId
detectedButton = none|menu|center|left|right|play|unknown
resolvedAction = rockbox|stock|settings
selectedRoute = rockbox|stock|settings
rockboxLaunchAllowed = true|false
stockSelectedUntilManualRockbox = true|false
bootSettingsActive = true|false
rootLaunchAttempted = true|false
rootLaunchSucceeded = true|false
```

Important correction from V22:

```text
An explicit Rockbox selection must clear any previous Stock lockout.
```

The V22 marker showed `prepareRockboxLaunch` could set `selected=rockbox` while an older `stockLockoutUntilMs` still denied the launch. The target flow must remove that timer-based contradiction.

## Implementation Direction

The current V22 Android-level boot-key screen is useful for testing, but it is not the final desired UX. The target implementation should move toward earlier held-button detection and no visible boot-choice UI. If true pre-Android held-button detection is not possible from a `system.img`-only build, the next prototype should state that limitation explicitly and choose the closest testable Android-level approximation.

Root/system-level control is allowed only for reliable Rockbox launch and foreground control. Do not stop, hide, disable, or modify stock firmware apps/services by default. Only consider targeted stock-process suppression later if marker logs prove a specific stock process is causing the problem.
