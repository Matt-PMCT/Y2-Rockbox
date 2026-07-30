# Y2 V91 Runtime Fixes Build and Physical Test

Status: local-only V91 package built and reproduced; 17/17 focused offline
checks passed; physical test required before any push or beta release

Final local artifacts:

- APK:
  `build-intermediates/rockbox-android-y2-v91-runtime-fixes/rockbox-y2-v91-runtime-fixes.apk`
  (SHA-256
  `7A57607D2D7A8AF21EE31A2A3F2D7F17270593334A806523879CC5582EF18712`)
- System image:
  `build-intermediates/y2-rockbox-system-prototype-v91-runtime-fixes/system.img`
  (SHA-256
  `A3E40B19C45E656DB82D07E2EF5E8B753DF710513C06B18B89AE7FA44EF014DF`)
- Complete Innioasis updater package:
  `build-intermediates/y2-v91-runtime-fixes-innioasis-full.zip`
  (417,690,659 bytes; SHA-256
  `9638B76FC8F6796E9856C76CD295D1FEF4B25424B1CBAE647C9E175ED591511B`)

The APK and complete package reproduced byte-for-byte. The package contains
all 12 selected restore images, changes only `system.img` from the physically
accepted V88 full package, contains no sparse FILL chunks, and passes all five
read-only filesystem check phases.

## Why V91 Exists

V90 retained the accepted V88 boot and playback baseline, but its physical
feature test found four runtime failures:

1. Holding Previous or Next did not seek. Releasing still changed tracks.
2. Bluetooth Settings briefly redrew Rockbox but did not open Android
   settings.
3. Saving time/date stopped on `Setting new time...`; a forced power-off was
   needed and the requested value was not retained.
4. Changing Wheel Vibration Intensity produced no observable difference.

PictureFlow's centre-hold menu repair worked. Broader PictureFlow rendering
and usability issues remain outside V91.

## Returned V90 Evidence

The SD card was copied to the ignored local evidence store before source work:

`evidence/v90-physical-four-feature-failures-20260730`

Eight returned marker/snapshot files were copied, totalling 564,894 bytes.
Every source/destination SHA-256 matched. The card media was then ejected and
Windows reported it offline before V91 work began.

Evidence interpretation:

- No `RockboxTime:` entry exists. The time editor never reached the Java
  system-time handler.
- No `BluetoothSettings:` entry exists. The visible Rockbox menu never
  reached the Java Bluetooth launcher.
- `RockboxButton:repeat-start` exists for key codes 21 and 22. Android
  generated held Previous/Next repeats, so the seek failure was downstream in
  Rockbox's native button/action state.
- V90 had no haptic setting/readback marker, so it could not distinguish a
  setting-application failure from a vibrator-call failure.

## V91 Repair Outline

### Native-core identity and refresh

- Bump the APK `versionCode` from 1 to 91 so Android treats the system APK as
  an updated package and refreshes its extracted native library.
- Emit `NativeCore:ready build=91 versionCode=91` from native button
  initialization. Its presence on the returned SD card is the proof that the
  V91 `librockbox.so`, not an older extracted copy, actually ran.

### Track seeking

- Emit a complete D-pad press, repeat, and release sequence.
- Queue the initial base-key press explicitly without exposing a duplicate
  held state to the polling layer.
- Require the initial press for short Previous/Next track changes.
- Require a repeat before the release is interpreted as stop-seek.

Expected behavior: short press changes one track; hold seeks while held and
stops on release without also changing track.

### Bluetooth

- Retain the V90 native-to-Java bridge and the three resolved Android routes:
  action, Settings activity component, and Bluetooth activity alias.
- Prove the bridge is running with the V91 native-core marker.
- Keep route-by-route SD diagnostics and an on-screen failure message when no
  route launches.

Expected behavior: Rockbox Settings > Bluetooth Settings opens the Y2 Android
Bluetooth screen and records the selected route.

### Time and date

- Do not save while adjusting an individual field.
- Centre enters/exits adjustment mode; Back exits the complete editor and
  performs exactly one save.
- Route `rtc_write_datetime()` through the existing RockboxService instance,
  avoiding class lookup from the native thread.
- Show a truthful saved/not-saved result and log permission, request, and
  readback details.

Expected behavior: one save request, no frozen splash, time advances normally,
and the value survives reboot if the Y2 grants `SET_TIME`.

### Haptic feedback

- Correct the default choice from invalid index 25 to index 5 (25 ms).
- Remove adaptive boost so the selected 0–50 ms value is deterministic.
- Preview the selected duration immediately while changing the setting.
- Log setting index, base duration, boost, and total duration.

Expected behavior: 0 ms produces no vibration, 5 ms is light, and 50 ms is
clearly longer/stronger; the choice persists after restart.

## Simple Physical Test Order

1. Verify the package SHA-256 before flashing.
2. Boot Rockbox normally and confirm basic playback.
3. Play a track longer than two minutes:
   - short Next once;
   - short Previous once;
   - hold Next for two seconds and release;
   - hold Previous for two seconds and release.
4. Open Settings > Time & Date:
   - change several fields;
   - use Centre to finish the current field;
   - press Back once to save the complete value;
   - confirm the clock advances;
   - power off, reboot, and confirm persistence.
5. Open Settings > Bluetooth Settings and confirm Android Bluetooth opens.
   Pair/playback remains a separate Bluetooth qualification after the menu
   route works.
6. Change Wheel Vibration Intensity to 0 ms, then 50 ms:
   - confirm immediate preview differs;
   - scroll several menu items;
   - restart and confirm the selected behavior persists.
7. Confirm PictureFlow centre-hold menu still works.
8. Confirm normal boot selection, Stock via Volume Up, playback, controls,
   sleep/wake, USB Storage return, theme persistence, and power-off did not
   regress.
9. Return the SD card for marker inspection before any V91 release decision.

## Acceptance Gate

V91 remains local. Do not push or publish it until:

- the returned log contains the V91 native-core marker;
- seeking passes in both directions;
- time/date saves without a freeze and persists;
- Bluetooth Settings opens or its route failure is conclusively logged;
- 0 ms and 50 ms haptic settings are observably different and persist;
- the existing V88/V90 regression baseline still passes.

Offline validation:
`Progress logs/v91-offline-validation/validation.json`
