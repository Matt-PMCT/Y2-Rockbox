# Y2 V90 Time/Date and Seek Controls Test

## Status and scope

V90 is a local-only physical-test candidate based on the physically accepted
V88 source. It is not a public beta and must not be pushed or published until
the tests below pass.

The isolated development branches are:

- parent repository: `test/time-seek-controls`
- Rockbox source: `test/time-seek-controls`

V89 remains the separate, untested display-hardening candidate. V90 does not
include V89.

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

## Build

From PowerShell in this isolated worktree:

```powershell
wsl bash 00_tools/build_rockbox_y2_v90_time_seek_controls_wsl.sh
```

Do not use the V88 wrapper for the final test package because its output and
marker names identify the wrong build.

## Focused physical test

Use a microSD card so the V90 marker can be recovered after the test.

### 1. Confirm the build

1. Cold boot normally into Rockbox.
2. Confirm
   `y2_rockbox_v90_time_seek_controls_marker.txt` exists on the microSD.
3. Do not continue if the marker still identifies V88 or V89.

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

### 4. Regression checks

After both focused tests pass:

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
- the short regression checks pass.
