# Y2 V80 Release Gate

## Outcome

V80 is built, reproducible and passes 20/20 offline validation checks. It is
not yet declared releasable: the complete physical test in `V80-TEST.txt` is
the remaining gate.

Artifact:
`12_build_outputs/y2-v80-release-gate/y2-v80-release-gate.zip`

SHA-256:
`C16F8D89FFDB915E5DEAE1B00CC66F653B3E81029EE3303AEDAF2F67378D1C72`

## What the V79 evidence proved

The V79 first-post-flash failure was a premature dispatch race. The route
receiver appeared at uptime 28.60 seconds, but storage and
`sys.boot_completed` were still unavailable. Root launched the HOME router,
`am start -W` blocked for 28.344 seconds, and Rockbox never progressed beyond
its Starting screen in the captured window. The next boot succeeded after the
normal boot-complete/storage state was present.

The Boot Settings UI did submit a valid request:

`SystemControl:boot-route request submitted id=37528`

The root guard never processed it. Its log ended with an empty effective route
after a 90-second wait. The Y2's old toolbox repeatedly fails `grep` processes
on SIGPIPE when they feed `head`; V79 used that exact pattern to read the route
and every request field.

## V80 fixes

- Critical route and config reads use a shell-built-in key/value reader.
- The effective-route file is written through a temporary file and atomic
  rename.
- The non-Stock component gate is still applied as soon as Package Manager can
  verify the Stock components.
- HOME dispatch waits for `sys.boot_completed=1`; Rockbox additionally waits
  for primary storage to be mounted and proven writable.
- Boot Settings shows `Saving...`, `Saved - restarting...`, or restores the
  controls with a concrete timeout message.
- The root broker atomically writes the route map, rereads all four fields,
  verifies the exact requested permutation, acknowledges the app, syncs, waits
  two seconds, and reboots.
- OneBitMono's menu viewport is now `0,48,480,268`, replacing the inset
  `30,75,420,247` viewport.

## Branding safety

The supplied file is a genuine GIF89a animation with 39 frames at 50 ms per
frame. It is rendered on a native 480 x 360 black canvas without stretching
the source composition.

The Android boot animation contains 39 one-shot frames at 20 fps and one held
final frame. MediaTek `logo.bin` full-screen slots 0 and 38 contain the matching
RGB565 static image. Slots 1 through 37 are byte-identical to V79, preserving
all charging and error artwork.

`lk.bin` is byte-identical to V79. Therefore V80 does not change the boot-key
latch path, haptic implementation or the tested haptic release cue.

## Validation

The final package:

- has valid ZIP CRCs and the exact expected member set;
- changes only `boot.img`, `recovery.img`, `logo.bin` and `system.img` from
  V79;
- preserves the boot/recovery kernels and labels;
- passes syntax checks for every injected shell script in both ramdisks;
- contains no old `grep | head` critical route parser;
- proves save verification precedes acknowledgement and reboot;
- embeds the exact signed V80 APK and SPYCE boot animation in `system.img`;
- preserves stable V65 playback native libraries;
- uses a flasher-compatible sparse system image with no fill chunks;
- passes the generic Y2 firmware validator;
- rebuilds to the identical SHA-256 shown above.

The detailed machine-readable report is:
`12_build_outputs/y2-v80-release-gate/validation.json`.
