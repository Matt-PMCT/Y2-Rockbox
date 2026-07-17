# Y2 V42 Physical Stock-Power Failure and V43 Build

Date: 2026-07-16 (Australia/Sydney)

## Decision

V42 failed physical acceptance and must not be tested further. V43 also failed its
first physical stock gate and is superseded by V44. V43 preserved the V42 USB-session
correction and confined its changes to Android-side stock display-power and Rockbox
restoration isolation, but those changes did not recover stock sleep/wake when V43 was
flashed over the failed V42 state.

Update from the later controlled reproduction: after a complete passing official-stock
baseline, the exact original V42 package failed its first no-key stock gate before
Rockbox ran. Stock UI boot and the long-power menu worked, but idle timeout, short-power
sleep/wake, and stock USB storage failed. The initial passes recorded below remain the
observed first-run history, but they were not reproducible and must not be used as a
known-good V42 boundary.

## V42 Physical Sequence

| Step | Result | Observation |
| --- | --- | --- |
| Complete V42 flash | Pass | Download Only completed without an issue. |
| First no-key stock boot | Pass | Stock root UI, sleep, and wake worked. |
| Cold Volume Down boot | Pass | Rockbox loaded without language, stock UI, scan popup, status artifact, or storage error. |
| Rockbox sleep/wake | Pass | Short power press slept and woke Rockbox. |
| First USB cycle | Pass | PC volumes mounted and Rockbox returned after storage was turned off. |
| Restart into stock | Fail | Stock loaded, but short power press no longer slept/woke the screen. |
| Full power-off and no-key stock boot | Fail | Stock loaded again; sleep/wake still failed. |
| Remaining tests | Stopped | SNAZZ3, second USB cycle, Boot Settings, and FASTBOOT were deferred. |

The full no-key stock failure after power-off makes this broader than a momentary USB
popup problem. No V42 marker was copied before the test stopped, so V43 is based on the
complete source audit and the observed transition, not a claim of marker-proven root
cause.

## V43 Audit

The Android and hosted Rockbox sources were searched for display-power and power-button
state changes.

Found:

- `RockboxActivity` set `SHOW_WHEN_LOCKED` and `TURN_SCREEN_ON` during creation.
- `RockboxActivity.onResume()` set the same flags again without rechecking the fixed
  firmware route.
- Those flags were not cleared by pause, stop, or destroy.
- The high-priority firmware HOME shield could set the same flags before the early-init
  route property was settled.
- `RockboxService` returned `START_STICKY`, explicitly allowing Android to recreate it
  after process loss.
- The stock HOME path started the stock splash but did not explicitly block the old
  Rockbox preference state, cancel delayed launch work, or stop an existing runtime.

Not found:

- no Java `PowerManager.WakeLock` or `newWakeLock()`;
- no global `SCREEN_OFF_TIMEOUT` or `STAY_ON_WHILE_PLUGGED_IN` write;
- no Java power-button interception; and
- no new V42 kernel, LK, or init change that was unique to the stock route.

The unscoped window flags and restoration paths are therefore the only identified
app-side mechanisms consistent with Rockbox state being reasserted across a stock
transition. The physical result does not prove which one was active, so V43 removes all
of them as a group.

## V43 Design

### No app-forced display wake

Rockbox and the firmware HOME shield no longer acquire `SHOW_WHEN_LOCKED`,
`TURN_SCREEN_ON`, or `KEEP_SCREEN_ON`. They explicitly clear those flags during their
relevant lifecycle transitions. Hardware power sleep/wake remains Android's authority.

### Route check on every Rockbox re-entry

`RockboxActivity` revalidates the early-init route and Rockbox launch policy while
waiting for storage, immediately before starting the service, on a new intent, and on
resume. A non-Rockbox route clears display flags, disconnects the activity from the
service, hides the window, and finishes the activity.

### No implicit service resurrection

`RockboxService` now returns `START_NOT_STICKY`. Android may keep a deliberately running
Rockbox service alive for playback, but it cannot recreate the service later without a
new explicit route-approved start.

### Explicit stock cleanup

Before dispatching stock, the firmware HOME shield:

1. clears its display wake flags;
2. records stock as the selected route and blocks Rockbox launch;
3. cancels any delayed `Y2BootLaunchService` work;
4. starts the stock splash; and
5. stops an existing `RockboxService`, if one survived long enough to be present.

Stock starts before the Rockbox service is stopped because the legacy service destroy
path deliberately exits the Rockbox app process to unload its native library.

## Preserved Behavior

V43 retains:

- V42 boot/route/native-session scoping for USB return;
- V41 user-managed theme preservation and conservative database handling;
- the two-cycle USB quiet/readiness gate and rapid relaunch circuit breaker;
- V40 stock-task guards on the Rockbox and Boot Settings routes;
- LK route/key selection and both route ramdisks;
- all kernels, logos, boot animation, partition data, cache, and userdata; and
- all 42 native Rockbox libraries byte-for-byte.

Only `system.img` differs from V42.

## Artifact

```text
12_build_outputs/y2-v43-stock-power-isolation.zip
SHA-256 D24D9887397A822BDD1616DB565DA8D4F9346C46BE11DC261A59BC71F0DD131E
```

APK:

```text
12_build_outputs/rockbox-android-y2-v43/rockbox-y2-v43-stock-power-isolation.apk
SHA-256 9968266FE855059531EA31D868C96BB073DBACD9DCF53AD057482B486B8FCC06
```

## Offline Validation

- Dedicated V43 checks: 31/31 pass.
- Generic Y2 package shape: pass; MT6582/eastaeon82 and no Y1 markers.
- Two consecutive package assemblies: byte-identical.
- Changed from V42: `system.img` only.
- Boot and recovery images: exact V42 copies and within their partition limit.
- Sparse system: RAW/DONT_CARE only; no FILL chunks.
- Embedded filesystem APK: exact V43 APK.
- All 42 native libraries: exact V42 payloads.
- DEX/source contracts: no window wake acquisition, route-safe activity re-entry,
  non-sticky service, ordered stock cleanup, and V42 USB safeguards preserved.

Evidence:

```text
Progress logs/v43-offline-validation/v43-structural-validation.md
Progress logs/v43-offline-validation/v43-structural-validation.json
Progress logs/v43-offline-validation/v43-generic-dry-run.md
Progress logs/v43-offline-validation/v43-generic-dry-run.json
Progress logs/v43-offline-validation/v43-reproducibility.md
Progress logs/v43-offline-validation/v43-reproducibility.json
```

## Staged V43 Physical Test

Use the complete V43 ZIP with the same proven SP Flash Tool `Download Only` workflow.
Never use `Format All` or `Firmware Upgrade`.

Stop immediately at the first failed gate. Do not continue to theme, USB repetition,
Boot Settings, or FASTBOOT after a stock sleep/wake failure.

### Gate A - stock before Rockbox

1. Flash the complete V43 ZIP using Download Only.
2. Boot with no volume key and wait at the stock root UI for 60 seconds.
3. Short-press power to sleep and wake three times.
4. Power off fully, keep the cable disconnected, boot with no key again, and repeat
   three sleep/wake cycles.
5. Connect USB. The normal Turn on USB storage screen must appear on the first attempt.
6. Enable storage, confirm the expected PC volumes, safely disable/eject storage, wait
   for stock, unplug, and complete one more sleep/wake cycle.

### Gate B - Rockbox then cold stock

1. Power off fully with the cable disconnected.
2. Boot holding Volume Down and wait in Rockbox for 60 seconds.
3. Require no storage error, language selector, stock root UI, scan/rescan or database
   popup, stock status-strip artifact, restart, or black-screen loop.
4. Complete three Rockbox sleep/wake cycles.
5. Power off fully from Rockbox; do not use Restart for this gate.
6. Boot with no key, wait at the stock root UI for 60 seconds, then complete three
   stock sleep/wake cycles.

Gate B directly retests the V42 release blocker. Stop if any short power press fails.

### Gate C - restart path

1. While stock is stable, use the normal long-power menu to choose Restart.
2. Allow a no-key restart into stock, wait 60 seconds, and complete three sleep/wake
   cycles.
3. Confirm the USB-storage control still appears on its first attempt, but do not export
   storage again unless needed to establish the failure.

### Gate D - Rockbox theme and two USB cycles

Only after Gates A-C pass:

1. Cold boot holding Volume Down and wait 30 seconds.
2. Select SNAZZ3, return to the Rockbox root, and wait 30 seconds.
3. Enable USB storage and confirm the expected PC volumes.
4. Safely disable/eject while leaving the cable connected. Allow 5-15 seconds for the
   remount gate. Require one Rockbox return, SNAZZ3 preserved, and no stock/database UI.
5. Repeat the complete enable/disable cycle once.
6. Safely disable/eject, wait for Rockbox, then unplug. Rockbox must remain foreground
   with SNAZZ3 still selected.
7. Power off fully, boot no-key stock, and complete three sleep/wake cycles again.

### Gate E - remaining routes

1. Power off and boot holding Volume Up. Boot Settings must remain visible for 30
   seconds without stock overlays.
2. Power off and boot with no key; stock must remain usable and sleep/wake normally.
3. Finally boot holding both volume buttons and confirm unchanged LK FASTBOOT mode.

## V43 Evidence Files

```text
y2_rockbox_v43_stock_power_isolation_marker.txt
y2_rockbox_v43_stock_power_isolation_snapshot.txt
```

At any failure, safely disable/eject storage if necessary, power off when safe, and
preserve both V43 evidence files before another prototype flash.
