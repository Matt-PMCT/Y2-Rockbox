# V70 Armed USB Return Guard

Status: built; 16/16 offline checks passed; two ZIP compositions were byte-identical.
Physical validation is required.

## Artifact

- ZIP: `12_build_outputs/y2-v70-usb-return-guard.zip`
- SHA-256:
  `6F2DD09D6EF2AE516BF0EEF13B1ADECC77DCD5BE50FE4947FA4A2F9C84C38437`
- Size: `363896774` bytes
- Flash mode: complete ZIP, **Download Only**. Never use Format All.

Only `system.img` differs from V69. The embedded V70 system image has SHA-256
`D0615943C09A6C95F99272F364C12CA4520C6EF61237209260B0BCD7950CBFC0`.

V69 recovery diagnostics are intentionally unchanged, so new SD evidence will still
be written under `Y2_V69_DEBUG` and use V69 recovery-session names.

## Accelerated physical gate

1. Flash V70 and cold boot Volume Down into Rockbox.
2. Confirm the clean V69 presentation remains: no stock HOME, popup, title loop,
   persistent black shield, or upper-row artifact.
3. Use Files, play a track, test both volume directions, and leave the device alone
   beyond the normal screen timeout.
4. Wake it and immediately test wheel, left/right, Centre, Back, Menu and Play/Pause.
   It must not enter the V69 unresponsive state.
5. Let it sleep and wake twice more. Confirm the three-second power menu still works.
6. Connect USB. The storage activity should appear quickly. Enable both drives,
   confirm them on the computer, safely eject, disable storage, and unplug.
7. Rockbox must return exactly once with the same theme and no stock window or
   persistent shield.
8. Power off and perform a no-key stock boot. Stock must remain fully functional.

## Stop conditions

Stop and preserve the SD card if Rockbox becomes unresponsive, the shield remains
black, stock appears on a Rockbox route, Rockbox launches repeatedly, USB return fails,
or the following stock boot is damaged.

If this short gate passes, repeat the sleep/wake and USB round trip once before calling
the route-owner defect closed. Public release still requires the remaining wider
release checks rather than treating offline validation as hardware proof.
