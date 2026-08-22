# Beta V2 Item 4 Overlay V1 Physical Failure

Date: 2026-08-14

## Physical result

- No-button boot reached the Rockbox root UI.
- USB Storage opened, enabled, and exported both `NO NAME` and `SD_CARD`.
- Both Mac volumes were safely ejected.
- Disabling USB Storage left the Y2 indefinitely on
  `Rockbox Restoring storage...`.
- Menu/Back, cable removal, and a screen sleep/wake attempt did not recover the
  Rockbox UI. A complete power-off was required.

## Preserved evidence

- Full SD marker:
  `y2_rockbox_v99_runtime_completion_marker.txt`
- Size: `921905` bytes
- SHA-256:
  `79A4C694129DBB56D4E4AD2D1C91B981357AF5CD60F93C3D2F6F10B51961F97A`

## Diagnosis

The route process observed live mounted storage and committed
`MEDIA_MOUNTED` with `returnCandidate=true`. The newly launched Rockbox main
process retained its earlier cross-process `MEDIA_UNMOUNTED` preference with
`returnCandidate=false`, even though `/storage/sdcard0` and
`/storage/sdcard1` were mounted and readable. `RockboxActivity` therefore
rejected 20 consecutive storage checks, emitted `storage unavailable`, and
was repeatedly destroyed and relaunched. The route shield correctly remained
visible while it waited for a Rockbox-ready signal that could never arrive.

There was no native crash, fatal Java exception, ANR, damaged SD filesystem,
or unavailable volume. Overlay V2 must use verified live mount/readability as
the authoritative USB-return gate rather than depend exclusively on Android
4.4 cross-process `SharedPreferences` freshness.
