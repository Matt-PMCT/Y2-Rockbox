# Y2 V52 Physical Route Failure and V53 SD-First Guard Build

Date: 2026-07-16 (Australia/Sydney)

## V52 physical result

The complete official-stock prerequisite passed. The complete V52 no-button stock gate
also passed: stock UI, idle timeout, three sleep/wake cycles, long-power menu, USB, and
post-unplug power behavior all worked.

The first allowed Volume Down cold boot did not reach Rockbox. The device repeated the
Innioasis power-up/logo sequence. Testing stopped at that first failure. Rockbox USB,
Boot Settings, FASTBOOT, another no-key boot, and further V52 attempts were not run.

The powered-off removable SD was inspected in the PC. No V52 directory or marker was
present anywhere on the card. The old V35/V36 evidence remained untouched.

## Why the V52 SD capture was absent

V52's init route collector began only after `sys.boot_completed=1`; its first shared
storage copy occurred at the 15-second sample. The failed route did not give that design
a reliable copy window. The V52 Java marker also wrote to internal-storage aliases but
did not directly include `/storage/sdcard1`, which the Y2 fstab identifies as the
removable card.

The unfamiliar partition-readback workflow was consciously waived in favor of the
already-proven V52 root ADB route. A no-key stock boot created a separately named stock
session and left the retained guard file intact. Before any further flash, ADB preserved
the complete `/data/local/tmp/Y2_V52_DEBUG` tree and Rockbox app marker/state under
`Progress logs/v52-physical-volume-down-logo-loop/adb-recovery-20260717/`.

The guard log contains one start record, 256 process-kill requests, and 256 successful
results from uptime 15.56 through 402.57 seconds. Every request targets a new exact
`com.innioasis.y2` PID. This physically confirms the relaunch/kill loop found offline.

## V52 failure mechanism

The offline boot/system audit found a direct ordering conflict:

1. V51/V52 removed the Rockbox firmware HOME registration to obtain the physically
   passing stock power behavior.
2. On alternate routes, V52 restored the V44 process-only guard.
3. The init trigger started that guard before the selected route dispatcher.
4. The stock Innioasis package was now Android's only HOME owner.
5. The guard could kill that HOME process before Rockbox was foreground; Android could
   resolve/relaunch HOME, and the guard could kill it again.

This is consistent with the observed repeating Innioasis startup/logo loop. V53 removes
that unsafe ordering rather than treating the result as a Rockbox-native failure.

## V53 correction

V53 keeps the zero-HOME stock behavior that passed in V51/V52 and changes the
alternate-route boundary:

- init starts the selected Rockbox/Settings dispatcher before the guard;
- the guard waits up to 90 seconds for the selected target activity to be proven in the
  foreground;
- if the target never reaches the foreground, the guard exits without killing stock;
- stock cleanup is allowed only while the selected target is foreground;
- if stock later steals focus, the guard requests the selected target first and waits
  for foreground confirmation before any cleanup.

The package keeps exact V52/V42 LK selection, unchanged boot/recovery kernels, zero HOME
categories, and all 42 native Rockbox libraries byte-identical to V42.

## SD-first diagnostics

Each Android route now starts a separate init-owned logger at `post-fs-data`, before
`sys.boot_completed`:

```text
/data/local/tmp/Y2_V53_DEBUG/<session>/
/storage/sdcard1/Y2_V53_DEBUG/<session>/
```

The early logger polls both shared-storage roots every second, copies immediately when
the removable card first mounts, and retries at 0, 1, 2, 3, 5, 10, 15, 30, 60, 120,
180, 300, 600, 900, and 1200 seconds. It also mirrors guard and USB support logs. The
Java marker now directly writes to both `/storage/sdcard1` and `/mnt/external_sd`.

No firmware can write a filesystem file before the card is electrically detected and
mounted, but V53 no longer waits for Android boot completion or a 15-second sample after
that mount.

## Artifact and validation

```text
12_build_outputs/y2-v53-sd-first-route-guard.zip
SHA-256 4C09329273F2F74666275F8396CD5C475B3BE70B2A524071FC38F1A848F05F87
```

The APK, system image, boot image, recovery image, and full ZIP reproduced byte-for-byte.
The final package passed 25/25 V53 structural checks and the generic complete Y2 package
check. Reports are under `Progress logs/v53-offline-validation/`.

## Physical boundary

The V52 evidence is secured. Restore official stock with the reproducible complete ZIP:

```text
12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip
SHA-256 AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306
```

Use only the same proven complete-package **Download Only** workflow and re-prove the
complete stock gate. Only after that may the complete V53 ZIP be flashed through the
same workflow. Never use **Format All**.

V53 must pass the complete no-button stock gate first. Only then cold-boot Volume Down,
confirm Rockbox becomes stable, and stop to preserve `Y2_V53_DEBUG`. Do not test Rockbox
USB, Boot Settings, or FASTBOOT in that run.
