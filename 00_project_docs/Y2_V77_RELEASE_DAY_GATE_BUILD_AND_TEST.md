# Y2 V77 Release-Day Gate — Build and Test

Status: reproducible offline candidate; first physical test of root-owned boot and USB.

## Why V77 exists

The SD card supplied on 2026-07-24 contained no V76 files. Its latest sessions were
V75. Those sessions reconfirmed V75's known ownership failures:

- Stock was visible before no-button Rockbox took foreground.
- Boot Settings launched, then Stock reclaimed foreground 3.65 seconds later.
- The ordinary Rockbox app UID was denied SystemUI's non-exported USB Activity.
- A later real remount recovered Rockbox, but through a multi-second shield transition.

V76 was built to fix those exact failures but was never physically run. V77 preserves
the V76 behavior unchanged and makes the test identity/evidence unmistakable:

- app, root route and SD diagnostics identify as V77;
- route and early collectors copy `usb-root-broker-<boot-id>.txt` to the SD card.

Full evidence analysis:
`00_project_docs/Y2_V75_LATE_PARTIAL_TEST_FINDINGS_20260724.md`.

## V77 behavior under test

- No button: root init starts the Rockbox bootstrap Activity; the black route shield
  covers vendor boot completion, then Rockbox becomes foreground.
- Volume Up: effective Stock route leaves the vendor HOME path alone.
- Volume Down: root init starts the Boot Settings bootstrap; the shield covers boot
  completion so Stock cannot reclaim the screen.
- On effective Rockbox routes, a root `init_shell` broker opens SystemUI's USB storage
  Activity. The ordinary app attempt is no longer authoritative.
- USB disconnect without media-export events gets one bounded Rockbox recovery.
- Each firmware route clears stale Boot Settings, boot-key and USB-grace state.

The default mapping remains:

- No button: Rockbox
- Volume Up: Y2 Stock
- Volume Down: Boot Settings

## Preserved exactly

Boot-logo work remains deferred. V77 retains V76/V75 logo, LK, boot animation, boot and
recovery kernels, haptic path, OneBitMono bundle and playback native libraries.

## Artifact

`12_build_outputs/y2-v77-release-day-gate/y2-v77-release-day-gate.zip`

Size: 365,493,669 bytes

SHA-256: `891985DFBF52F9018B14FB98C1DBD7EF6BD3C298FC6892336713850F014067F2`

Validation passed 17/17 focused gates, the generic firmware validator, embedded shell
syntax, and the V77 root-USB diagnostic-export check. A second complete package build
reproduced the exact size and SHA-256 above.

## Flash safety

Flash the complete package using **Download Only**. Never use Format All.

## Release-day physical gate

Power off fully between the first four tests.

1. Flash V77 and cold boot with no button. Rockbox must appear without a HOME chooser
   or visible Stock UI.
2. Cold boot holding Volume Up through the haptic. Stock must open cleanly and remain
   foreground.
3. Cold boot holding Volume Down through the haptic. Boot Settings must open cleanly
   and remain foreground for at least 30 seconds.
4. In Boot Settings, confirm exactly three mappings and use `Save & Exit`. Cold boot
   no-button again and confirm Rockbox.
5. Confirm OneBitMono, then perform five sleep/centre-wake cycles. Wake must not select
   the highlighted menu item. Test three-second power once.
6. Plug USB. The storage screen must appear without needing a second plug. Enable
   storage and confirm both Windows drives.
7. Safely eject both Windows drives, select `Turn off USB storage`, and confirm one
   clean Rockbox return—no Stock foreground, repeated title screen, or long black
   pause.
8. Repeat export, safely eject both Windows drives, then unplug the cable. Confirm the
   same clean return.
9. Leave Rockbox asleep for at least 20 minutes, then centre-wake. Rockbox must still
   own the foreground and remain responsive.
10. Power off before returning the SD card. The card must contain
    `Y2_V77_DEBUG`, a V77 marker, and a `usb-root-broker-<boot-id>.txt` support copy.

Do not call this release-ready unless all ten steps pass.
