# Y2 V90 Time/Date and Seek Controls Test

> **HOLD — DO NOT FLASH THIS PACKAGE**
>
> The package recorded below was built too early. It is only a preliminary
> engineering artifact proving that the current time/date and seek changes
> compile and package correctly. More features are still being collected for
> the next physical build.
>
> V90 must be rebuilt after the remaining changes are agreed and implemented.
> Its final filename, size, hashes, validation result, and physical-test plan
> will replace the preliminary values below. Do not release, upload, flash, or
> physically qualify the existing V90 ZIP.

## Status and scope

V90 is a local-only physical-test candidate based on the physically accepted
V88 source. The existing package is now superseded before physical testing.
It is not a public beta and must not be pushed or published.

The isolated development branches are:

- parent repository: `test/time-seek-controls`
- Rockbox source: `test/time-seek-controls`

V89 remains the separate, untested display-hardening candidate. V90 does not
include V89.

## Candidate

The following values identify the superseded preliminary package only. They
are retained as an engineering record and are not the hashes of the future
final V90 build.

```text
File: build-intermediates/y2-v90-time-seek-controls-innioasis-full.zip
Size: 366,782,503 bytes
SHA-256: EE892BBDFBB365C92C6D5D9AAF6314DBBE65133C99AC04735F733B1D29F2422C
Offline validation: 17/17 passed
Reproducibility: identical SHA-256 across two full package builds
Physical status: superseded before testing — do not flash
```

Additional payload hashes:

```text
APK:
F4CBD8364B99984A92326319D3DEF78DDAA59A3201A3E22E71F13DCFCD9DCE9F

system.img:
B29D70B48BB6F3DA4CAAAA1B06F4A85F008DC2767E6B0DDFE6030F655CD8AF5E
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

### 4. Open and test Bluetooth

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

### 5. Regression checks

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
- Bluetooth Settings opens through a resolved Android intent and records useful
  success or failure diagnostics;
- Bluetooth pairing, A2DP playback, reconnect, wired fallback, and AVRCP
  results are recorded;
- the short regression checks pass.
