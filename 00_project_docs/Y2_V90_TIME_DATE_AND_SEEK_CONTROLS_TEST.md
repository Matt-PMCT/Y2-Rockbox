# Y2 V90 Local Feature Test

> **READY FOR AN APPROVED PHYSICAL TEST — LOCAL ONLY**
>
> This candidate compiled successfully, passed all 20 offline validation
> checks, and reproduced byte-for-byte across two complete builds. It has not
> yet passed a physical test and must not be released, uploaded, or presented
> as a public beta.

## Status and scope

V90 is a local-only physical-test candidate based on the physically accepted
V88 source. It combines the time/date, seeking, PictureFlow menu, Bluetooth
Settings, and manual USB-theme test scope requested for the next physical
build. It is not a public beta and must not be pushed or published.

The isolated development branches are:

- parent repository: `test/time-seek-controls`
- Rockbox source: `test/time-seek-controls`

V89 remains the separate, untested display-hardening candidate. V90 does not
include V89.

## Candidate

```text
File: build-intermediates/y2-v90-time-seek-controls-innioasis-full.zip
Size: 366,777,802 bytes
SHA-256: E83FAA7A18FDBB94E35141F7C8EF46E05E43B63832773001C16CAE6E1A78BA28
Offline validation: 20/20 passed
Reproducibility: identical SHA-256 across two full package builds
Physical status: ready to test; not yet physically accepted
```

Additional payload hashes:

```text
APK:
18AE2F0A4806F27A2D02F5BF4B50D5C5BFAAE253D44E5681A8CBF02368F83AA6

system.img:
72D311321E04F8E06F623FBC7405D926749C6BB431A5204838924AC3250931E1
```

The full package uses the accepted V88 ZIP as its exact base. Offline
validation confirms that `system.img` is the only changed partition and that
the other 11 selected partition payloads remain byte-for-byte V88.

## What V90 changes

### Time and date

V88's time setter was intentionally disabled when an older unrestricted root
shell command was removed. The UI reported that it was setting the time, but
the replacement Java method only wrote a log line.

V90:

- requests Android's restricted `SET_TIME` permission;
- uses `AlarmManager.setTime()` instead of a root shell;
- validates the complete `YYYYMMDD.HHMMSS` value before applying it;
- checks the time immediately after the request;
- reports `Time and date saved` or a real failure message;
- records permission, requested time, resulting time, and exceptions in
  `y2_rockbox_v90_time_seek_controls_marker.txt` on the microSD.

Rockbox is installed as a system application on this firmware. Android 4.4's
system-app permission path should allow this API, but that must be proved on
the physical Y2.

### Now Playing seek controls

The centre button opening Rockbox's main menu is intentional and global. It is
not controlled by SNAZZ3. SNAZZ3 contains no touch-button overrides and
includes its own seeking indicator.

The intended Now Playing controls are:

| Input | Expected action |
| --- | --- |
| Centre, short press | Open Rockbox main menu |
| Scroll wheel | Change volume |
| Previous, short press | Previous track or restart current track |
| Next, short press | Next track |
| Previous, hold | Seek backward |
| Next, hold | Seek forward |
| Release held previous/next | Stop seeking and resume playback |

V88 tagged held DPAD events as both release and repeat. Rockbox therefore
could not match its seek action. V90 emits a pure repeat event for a held
direction and adds the missing stop-seek mappings.

### PictureFlow menu access

V88 delays the physical centre-button click until release so short presses are
safe, but its one-second centre hold was consumed without sending an action to
Rockbox. PictureFlow therefore could not receive its `PF_MENU` action.

V90:

- dispatches one Rockbox centre-repeat event after a one-second physical hold;
- maps that event to `PF_MENU` only inside PictureFlow;
- consumes the held-button release so it cannot become a second selection;
- retains centre short press as normal PictureFlow select/enter; and
- records `RockboxButton:center-long-press dispatched` in the SD-card marker.

This does not remap the centre button globally. Its existing short-press
behaviour in lists and Now Playing remains unchanged.

### Bluetooth Settings launch

Physical V88 result: selecting `Settings -> Bluetooth Settings` produces
haptic feedback, but the Bluetooth screen does not open and Rockbox remains
visible.

Source and packaged-APK findings:

- The visible Rockbox Bluetooth menu calls
  `system("am start -a android.settings.BLUETOOTH_SETTINGS")`.
- That native menu function ignores the command result and always returns
  success, so a failed Android launch produces no error or diagnostic.
- The Y2 vendor Settings manifest exposes both the standard Bluetooth Settings
  action and an explicit Bluetooth Settings activity alias.
- A safer Java launcher already exists in the Rockbox APK. It checks whether
  the intent resolves, tries the standard action and vendor component
  fallbacks, and records launch results through `Y2Marker`. The visible
  Bluetooth menu is not wired to that launcher.
- The V88 route guard does not reject `com.android.settings`, so the evidence
  does not indicate that Rockbox is immediately reclaiming the screen.

The strongly supported cause is therefore the blind native shell launch
failing silently. Final runtime confirmation must come from V90 diagnostic
markers.

V90 must:

- replace the native shell command with a dedicated JNI/Java call using the
  existing resolved-intent and vendor-component fallback logic;
- return the real launch result to Rockbox;
- show `Could not open Bluetooth settings` when every launch route fails;
- record the requested route, resolved activity, successful start, and any
  failure or exception in the SD-card debug markers; and
- restore Rockbox cleanly when leaving Android Settings, without exposing the
  stock launcher.

### Manual theme installation

No special theme format or installer is added in V90. The required physical
test is the normal Rockbox workflow:

- enable USB Storage from the Rockbox route;
- merge a compatible theme's complete `.rockbox` directory into the existing
  `.rockbox` directory at the root of internal storage;
- safely eject, disable USB Storage, and unplug the cable;
- load the theme through Rockbox's Theme Settings; and
- prove the selected theme survives a restart.

Copy the complete tree, not only the `.cfg` file. A theme may also require
files under `.rockbox/wps`, `.rockbox/fonts`, `.rockbox/icons`,
`.rockbox/backdrops`, and `.rockbox/themes`.

## Build

From PowerShell in this isolated worktree:

```powershell
wsl bash 00_tools/build_rockbox_y2_v90_time_seek_controls_wsl.sh
wsl bash 00_tools/build_y2_rockbox_v90_system.sh
python 00_tools/build_y2_v90_innioasis_updater_full.py
python 00_tools/validate_y2_v90_time_seek_controls.py
```

Do not use the V88 wrapper for the final test package because its output and
marker names identify the wrong build.

## Focused physical test

Use a microSD card so the V90 marker can be recovered after the test.
Back up all internal files before flashing. InnioasisUpdater 1.1.2 uses a
complete format-download operation for this package.

### 1. Confirm the build

1. Verify the full ZIP's SHA-256 exactly.
2. Flash it with InnioasisUpdater 1.1.2 and require both `S_DONE(0)` and
   `Download Succeeded`.
3. Cold boot normally into Rockbox.
4. Confirm
   `y2_rockbox_v90_time_seek_controls_marker.txt` exists on the microSD.
5. Do not continue if the marker still identifies V88 or V89.

### 2. Set the time and date

1. Open Rockbox's time/date settings.
2. Select a field with the centre button.
3. Adjust it with the normal left/right or wheel controls shown by the UI.
4. Press centre to finish the adjustment.
5. Require the message `Time and date saved`.
6. Return to the root UI and confirm the displayed value is correct.
7. Wait at least two minutes and confirm the clock advances normally.
8. Sleep and wake the Y2; confirm the value remains correct.
9. Power the Y2 off for at least one minute, cold boot it, and confirm both
   date and time persisted.
10. Boot Y2 Stock with Volume Up and confirm Stock sees the same date/time.

If Rockbox reports failure, stop and recover the V90 marker before another
attempt. Search it for `RockboxTime:`. The important values are
`permission=`, `changed=`, `difference_ms=`, and any security exception.

### 3. Test seeking

Use a local track at least three minutes long and start near its middle.

1. Short-press Next. Require one track skip, not seeking.
2. Short-press Previous. Require normal previous/restart behaviour.
3. Hold Next for two seconds. Require the elapsed-time display to advance
   rapidly while held.
4. Release Next. Require seeking to stop and playback to continue at the new
   position.
5. Hold Previous for two seconds, then release. Require the corresponding
   backward seek and clean resume.
6. Repeat both holds for five seconds to expose stuck-repeat behaviour.
7. Confirm a centre press still opens the main menu.
8. Confirm the wheel still changes volume.
9. Repeat steps 3-8 with MacClassic and SNAZZ3. Behaviour must be identical.

Stop if a held key skips multiple tracks, seeking continues after release,
Rockbox becomes unresponsive, or a short press starts seeking.

### 4. Test PictureFlow centre hold

1. Ensure the Rockbox database is available and launch PictureFlow from
   Shortcuts.
2. Short-press centre and confirm normal album/select behaviour remains.
3. Return to the cover view, then hold centre for at least one second.
4. Require `PictureFlow Main Menu` to open.
5. Confirm its Settings menu is reachable.
6. Confirm `Rebuild Cache` and `Update Cache` are visible and reachable without
   accidentally starting either operation.
7. Back out of the menu and confirm PictureFlow remains usable.
8. Exit PictureFlow normally and confirm Rockbox returns to Shortcuts.
9. Confirm the V90 marker contains
   `RockboxButton:center-long-press dispatched`.

Stop if the centre hold selects an album, exits PictureFlow, toggles the
display, opens the Rockbox root menu, or produces no action.

### 5. Install and persist a theme through USB Storage

Prepare one compatible theme containing a complete `.rockbox` directory.

1. From Rockbox, enable USB Storage and connect the Y2 to the computer.
2. Back up the existing `.rockbox` directory before copying anything.
3. Merge the theme's complete `.rockbox` directory into the existing one. Do
   not delete or replace the whole existing directory.
4. Confirm the expected theme, WPS, font, icon, backdrop, and bitmap files are
   present where supplied.
5. Safely eject the Y2 in the computer's operating system.
6. Disable USB Storage, unplug the cable, and require a clean return to
   Rockbox at the full 480x360 framebuffer size.
7. Open `Settings -> Theme Settings -> Browse Themes` and load the new theme.
8. Confirm menus and Now Playing render correctly.
9. Restart the Y2 and confirm the selected theme persists.
10. Confirm existing music, settings, and bundled themes remain intact.

Stop if the computer reports filesystem errors, Rockbox does not return,
display scaling changes unexpectedly, theme assets are missing, or existing
files are lost.

### 6. Open and test Bluetooth

1. Open `Settings -> Bluetooth Settings`.
2. Confirm the Android Bluetooth screen opens instead of Rockbox remaining
   unchanged.
3. Return to Rockbox and confirm the selected theme, playback state, and
   display scaling are unchanged.
4. Inspect the SD-card debug markers and confirm they record the selected
   launch route and resolved Android activity.
5. Pair a Bluetooth audio device and confirm audio playback uses it.
6. Power-cycle the Y2 and confirm the device can reconnect.
7. Disconnect Bluetooth and confirm wired-headphone playback still works.
8. Record whether Bluetooth play/pause, previous, and next controls work.

Stop and preserve the SD-card debug files if the menu does nothing, the stock
launcher appears, Rockbox immediately returns without showing Settings, or no
launch marker is written.

### 7. Regression checks

After the focused tests pass:

1. Play music for 15 minutes.
2. Confirm pause/resume, volume, previous, next, and back navigation.
3. Confirm sleep/wake.
4. Confirm theme persistence after restart.
5. Perform one USB-storage enable/disable/unplug round trip.
6. Confirm the framebuffer returns at full size.
7. Power off normally and cold boot again.
8. Recover the complete V90 diagnostic files from the microSD.

## Decision gate

V90 can be considered for merging only after:

- the Android permission is physically granted;
- time/date persists across full power-off;
- both forward and backward seek stop correctly on release;
- short skip controls remain correct;
- MacClassic and SNAZZ3 behave identically;
- centre short press remains PictureFlow select and centre hold opens
  `PictureFlow Main Menu`;
- a complete theme installs through USB, loads, and persists without deleting
  existing files;
- Bluetooth Settings opens through a resolved Android intent and records useful
  success or failure diagnostics;
- Bluetooth pairing, A2DP playback, reconnect, wired fallback, and AVRCP
  results are recorded;
- the short regression checks pass.
