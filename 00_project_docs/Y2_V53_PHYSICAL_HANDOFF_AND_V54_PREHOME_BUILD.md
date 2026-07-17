# Y2 V53 Physical Handoff and V54 Pre-HOME Build

Date: 2026-07-17 (Australia/Sydney)

## V53 result

The complete V53 no-key stock gate passed. On the first Volume Down boot, stock UI was
visible for several seconds and Rockbox then launched successfully. Rockbox reached its
healthy-20-second marker with no rapid failure or relaunch block. Testing stopped and
the removable-SD `Y2_V53_DEBUG` tree was preserved.

The logs prove V53's foreground guard correction worked: after Rockbox was confirmed
foreground, the guard killed one background Innioasis PID successfully. Unlike V52,
Android did not relaunch stock into a repeated kill loop.

The remaining problem is timing. Stock splash gained focus at 00:03:50.159. V53 waited
for `sys.boot_completed`, delivered the Rockbox route at 00:03:55.401, and confirmed
Rockbox foreground immediately afterward. The approximately five-second stock display
was therefore a deterministic boot-complete handoff, not a button-selection error.

Evidence:
`Progress logs/v53-physical-stock-pass-volume-down-stock-handoff-rockbox/sd-capture-20260717/`

## V54 correction

V54 keeps the physically passing zero-HOME normal stock route unchanged. For the
Settings and Rockbox ramdisks only:

- route dispatch begins at `post-fs-data` instead of `sys.boot_completed`;
- the route script waits until Package Manager resolves `org.rockbox`;
- it broadcasts only the route fixed by LK and the selected ramdisk;
- the fail-safe guard begins after the dispatcher and still refuses cleanup until the
  selected target activity is proven foreground;
- if no target reaches foreground within 90 seconds, the guard exits without killing
  stock.

V54 continues writing early and bounded diagnostics to both
`/data/local/tmp/Y2_V54_DEBUG` and removable `/storage/sdcard1/Y2_V54_DEBUG`.

## Artifact and validation

```text
12_build_outputs/y2-v54-prehome-route.zip
SHA-256 3315591077496075BE65C60428953D2235A978C8CA0787EA93D7853FE27A26FF
```

The V54 APK, sparse system image, and complete ZIP reproduced byte-for-byte. The package
passed 25/25 checks: exact ZIP membership, exact official delta, exact ramdisk delta,
unchanged LK/kernels/container labels, early alternate-route trigger, unchanged stock
timing, foreground guard fail-safe, zero HOME registrations, all 42 native libraries
exact V42, exact compiled class delta, partition fit, no-FILL sparse validation, and the
generic complete Y2 package check.

## Physical boundary

Use only the complete ZIP with the proven Download Only workflow. Never use Format All.
V54 must first pass the complete no-key stock gate. Only then perform one Volume Down
cold boot without USB. If any stock UI appears, Rockbox fails to become stable, or a
loop occurs, power off and preserve `Y2_V54_DEBUG`. Otherwise confirm stable Rockbox,
power off, and preserve the same SD directory. Defer Rockbox USB, sleep/wake expansion,
Settings, and FASTBOOT.
