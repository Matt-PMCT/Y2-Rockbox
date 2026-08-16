# V90 Four-Feature Physical Failure Evidence

Date preserved: 2026-07-30

Raw evidence remains local under:

`evidence/v90-physical-four-feature-failures-20260730`

The returned SD card contained eight V90 marker/snapshot files, totalling
564,894 bytes. Each copied file matched its source SHA-256. The SD media was
ejected and confirmed offline before V91 source or build work began.

## Physical results

- Time/date: saving stopped on `Setting new time...`; a three-second power
  hold shut down the Y2; the requested value was absent after reboot.
- Seeking: holding Previous or Next produced no seek; release changed track.
- PictureFlow: centre-hold opened the menu; broader PictureFlow behavior
  remains a separate future issue.
- Bluetooth: the display briefly glitched and remained in Rockbox.
- Haptic intensity: changing the setting produced no observed difference.

## Marker findings

- `RockboxButton:repeat-start source=framebuffer keyCode=22` appears multiple
  times.
- `RockboxButton:repeat-start source=framebuffer keyCode=21` appears once.
- Centre-long-press dispatch markers are present.
- No `RockboxTime:` marker appears.
- No `BluetoothSettings:` marker appears.
- V90 did not include haptic-setting application/readback markers.

## Interpretation

Android repeat generation worked, so seeking failed in the downstream native
button/action sequence. Time and Bluetooth did not reach their Java handlers.
V91 therefore repairs the native queue/save bridges, bumps the APK version
code to force native-library refresh, and adds a native-core identity marker.

See:
`00_project_docs/Y2_V91_RUNTIME_FIXES_BUILD_AND_TEST.md`
