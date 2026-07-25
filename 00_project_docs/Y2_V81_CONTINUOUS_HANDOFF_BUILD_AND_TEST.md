# Y2 V81 Continuous Handoff Build and Test

Date: 2026-07-25 (Australia/Sydney)

Status: built, reproduced and 24/24 offline validated; physical test required

## Artifact

```text
12_build_outputs/y2-v81-continuous-handoff/y2-v81-continuous-handoff.zip
size=366,778,569 bytes
SHA-256=3569C71678F772272FFB7E6036F298C80C53DAA447673A7A300322C292473C8E
```

The complete packaging stage reproduced the same byte-for-byte ZIP and SHA-256.
The workspace copy was hash-verified against the staged artifact.

## V80 evidence applied

V80's no-button path passed. Its two remaining physical defects were isolated:

- The Android animation descriptor played the 39-frame GIF once and then held a
  separate static final frame. Boot Settings was not dispatched until the global
  boot-complete gate, causing the visible pause and black interval.
- Save request `124428` was submitted correctly, but the root route guard waited
  240 seconds with an empty effective route and never entered the settings request
  loop. The app correctly timed out and restored its controls.

The complete preserved evidence and timing analysis are in:
`Y2_V80_PHYSICAL_FINDINGS_AND_V81_PLAN_20260725.md`.

## V81 changes

### Continuous SPYCE animation

- The 39 verified GIF frames remain at 20 fps / 50 ms each.
- Each Android animation part now contains three exact source cycles: 117 frames.
- The descriptor is a single continuously repeating section:

```text
480 360 20
p 0 0 part0
```

- There is no `part1`, static final-frame hold, dim section or pause command.
- The 480 x 360 black canvas and aspect ratio are unchanged.
- `logo.bin` is byte-identical to V80, so its static fallback remains GIF frame 1,
  the preferred logo frame.

### Direct Boot Settings handoff

- Boot Settings now uses its actual needs: Package Manager, Activity Manager and
  the RBOX route receiver.
- It no longer waits for `sys.boot_completed=1`.
- Rockbox still requires real boot completion plus mounted, writable primary
  storage. This preserves V80's fix for the V79 first-post-flash Starting loop.
- Stock retains the real boot-completion gate.

### Durable save and reboot broker

- The effective route is published through a root-owned Android property, with the
  atomic per-boot file retained as fallback.
- The settings broker starts immediately, does not depend on the current effective
  route, and remains alive for the Android session.
- It logs request receipt before validation.
- It accepts only a complete unique Rockbox/Stock/Settings permutation.
- It atomically writes the map with mode `0600`, rereads and exactly verifies all
  fields, writes the app acknowledgement, syncs, preserves the two-second visible
  success interval, and performs an orderly reboot.
- Foreground repair and USB routing use the authenticated property first and the
  atomic file only as fallback.

### Evidence identity

The app marker is now:

```text
buildVersion=81
y2_rockbox_v81_continuous_handoff_marker.txt
y2_rockbox_v81_continuous_handoff_snapshot.txt
```

## Preserved V80 boundaries

Only these partitions differ from the physically tested V80 ZIP:

```text
boot.img
recovery.img
system.img
```

These remain byte-identical to V80:

```text
lk.bin
logo.bin
all other firmware partitions
```

The boot/recovery kernels and labels are unchanged. Stable V65 playback libraries,
OneBitMono's full-width viewport, key layouts, partition geometry, scatter layout,
button latch and haptic implementation/timing are preserved.

## Validation

Dedicated validation: `24/24 PASS`.

It proves:

- exact ZIP members, CRC and SHA-256;
- exact three-partition delta from V80;
- unchanged LK and logo;
- no-FILL flasher-compatible sparse system image;
- unchanged boot/recovery kernels and labels;
- identical route and broker scripts in both ramdisks;
- shell syntax for every injected script;
- Settings-specific early readiness and retained Rockbox/Stock gates;
- root property plus atomic-file route handoff;
- route-independent session-long broker lifetime;
- receipt, validation, atomic write, exact reread, acknowledgement and reboot order;
- V81 APK marker, HOME contract, save UI, OneBitMono and stable native libraries;
- 117 stored animation frames as three identical 39-frame cycles, continuous
  descriptor and no static section;
- exact APK/animation embedding in the system image;
- all six valid route-map permutations;
- generic Y2 firmware-package validation.

Reports:

```text
12_build_outputs/y2-v81-continuous-handoff/validation.json
12_build_outputs/y2-v81-continuous-handoff/validation-summary.txt
```

## Physical test

1. Flash only with `Download Only`. Never use `Format All`.
2. No-button boot: require continuous SPYCE motion, at least three complete loops,
   no dim/static pause, the unchanged haptic release cue, and a direct transition to
   Rockbox without black.
3. Volume Down: require continuous SPYCE motion and a direct transition to Boot
   Settings without black.
4. Save the unchanged map. Require `Saving...`, then `Saved - restarting...`, then
   an automatic reboot.
5. Save a different valid permutation and cold-boot all three physical inputs.
6. Restore No button=Rockbox, Volume Up=Y2 Stock and Volume Down=Boot Settings;
   confirm another automatic reboot.
7. Recheck the first-post-flash Rockbox gate, OneBitMono width, sleep/centre wake,
   three-second power and USB return.
8. Power off before returning the SD card for V81 diagnostics.
