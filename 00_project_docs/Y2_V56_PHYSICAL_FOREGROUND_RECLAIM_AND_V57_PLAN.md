# Y2 V56 Physical Foreground Reclaim and V57 Plan

Date: 2026-07-17 (Australia/Sydney)

## Decision

V56 passed its complete no-key stock gate and then failed its first Volume Down boot.
Unlike V55, V56 successfully delivered the early route and made Rockbox visible. Stock
reclaimed the foreground less than a second later because the recovery guard failed to
recognise the proven Rockbox window.

V56 is superseded. V57 is a recovery-script-only guard-proof and diagnostic correction.

## What V56 proved

- LK selected the alternate recovery path.
- Recovery `post-fs-data` execution worked.
- Native package/activity readiness and receiver registration worked.
- The repaired Android `BOOTCLASSPATH` worked.
- The output-validated broadcast reached Activity Manager and
  `Y2FirmwareRouteReceiver`.
- `RockboxActivity` started, resumed, gained focus, and was reported displayed.
- `RockboxService` and the native Rockbox process remained healthy after the focus
  loss.

The remaining boundary is stock foreground ownership:

```text
Rockbox displayed                 00:06:36.218
stock Splash starts MainActivity  00:06:36.717
Rockbox paused                    00:06:36.897
stock MainActivity displayed      00:06:37.853
```

## Root cause

The V56 foreground guard used an unavailable `head` command, so every focus snapshot
was blank. It also compared only the shorthand activity component even though Window
Manager exposed the expanded component. The guard therefore never reached its
target-proven state and correctly refused to kill stock.

The one-second polling cadence alone was too coarse for the observed 0.68-second
Rockbox focus window. There is no evidence of a Rockbox crash.

Detailed evidence:

`Progress logs/v56-physical-rockbox-brief-stock-reclaim/evidence-summary.md`

## V57 implementation contract

V57 must be exact V56 except for:

```text
recovery.img
  sbin/y2v36route.sh
  sbin/y2v40routeguard.sh
  sbin/y2v54earlydiag.sh
```

Required corrections:

1. Remove all `head`, `cut`, and `expr` dependencies from the three changed scripts.
2. Use the full `/proc/sys/kernel/random/boot_id` value for current-boot correlation.
3. Publish a route-dispatch signal only after the broadcast output contains both
   `Broadcasting:` and `Broadcast completed:`.
4. Around that signal, perform a bounded high-frequency proof sweep over
   `mResumedActivity`, `mFocusedActivity`, `mCurrentFocus`, and `mFocusedApp`.
5. Match both the package (`org.rockbox`) and activity class (`RockboxActivity` or
   `Y2BootSettingsActivity`) instead of one component rendering.
6. Record the exact proof before any cleanup.
7. Kill only exact stock package processes and only after that proof.
8. Reassert the selected target if it later loses foreground while the firmware route
   property is still authoritative.
9. Begin lightweight outcome sampling immediately after dispatch, before expensive
   full snapshots.
10. Add the Activity Manager events buffer, recovery command availability, proof-loop,
    process-action, and reassert-result evidence while retaining all bounded V56
    diagnostics.

## Safety boundary

V57 must not alter:

- LK or key selection;
- normal-stock `boot.img`;
- `system.img`, APK, or native libraries;
- recovery kernel, header fields, MediaTek label, `init.rc`, or `init.environ.rc`;
- the USB guard;
- any complete-package or recovery entry outside the three named scripts.

The guard remains fail-safe: absent a current-boot validated dispatch signal and a
positive target foreground proof, it must never kill stock.

## Next physical gate

After V57 is built and independently validated:

1. Restore and pass complete official stock.
2. Reinstall the removable SD.
3. Flash only the complete V57 ZIP with manual **Download Only**.
4. Pass the complete no-key stock gate.
5. Perform one disconnected cold boot with Volume Down held.
6. Do not retry any failure.
7. If Rockbox remains visible, test only responsiveness and stability for 20 seconds.
8. Power off and return the SD for V57 evidence collection.

Never use **Format All**, the automatic updater, or individual partition selections.
