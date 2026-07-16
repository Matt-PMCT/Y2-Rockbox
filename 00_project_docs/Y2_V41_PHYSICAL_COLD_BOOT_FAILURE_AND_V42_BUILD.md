# Y2 V41 Physical Cold-Boot Failure and V42 Build

Date: 2026-07-16 (Australia/Sydney)

## Decision

V41 failed physical acceptance and must not be flashed or tested further. The user chose
to restore official stock using the proven recovery workflow. V42 is an offline-built,
physically rejected build. Its boot-scoped USB fix worked, but stock power-button
sleep/wake failed after the Rockbox transition. V43 supersedes it.

## V42 Physical Result

| Step | Result | Observation |
| --- | --- | --- |
| Flash V42 complete ZIP | Pass | Proven Download Only workflow; no flash error. |
| First no-key stock boot | Pass | Stock root UI loaded; power sleep/wake worked. |
| Cold Volume Down Rockbox boot | Pass | Rockbox loaded without storage error or stock overlays; sleep/wake worked. |
| First Rockbox USB cycle | Pass | Volumes mounted and Rockbox returned after storage was disabled. |
| Restart to stock | Fail acceptance | Stock loaded, but short power press no longer slept or woke the display. |
| Full power-off, no-key stock boot | Fail acceptance | Stock loaded again and power sleep/wake still did not work. |
| SNAZZ3/two-cycle and route tests | Stopped | Theme persistence, second cycle, Volume Up, and FASTBOOT were not tested. |

This proves that V42 fixed the V41 cold Rockbox storage failure, but did not isolate
stock display-power behavior after a Rockbox session. No V42 marker was captured before
testing stopped, so the precise runtime sequence remains an inference from the physical
transition and source audit rather than a marker-proven cause.

## V41 Physical Result

| Step | Result | Observation |
| --- | --- | --- |
| Flash V41 complete ZIP | Pass | Proven Download Only workflow; no reported flash error. |
| First no-key boot | Pass initially | Stock reached its normal root UI. |
| Cold boot holding Volume Down | Fail | Black screen after Innioasis splash, then `Storage is not ready for Rockbox.` |
| Reboot to stock | Fail acceptance | Stock appeared, but short power press no longer slept the display. |
| Connect stock USB | Fail acceptance | Multiple attempts were needed and the Turn on USB storage screen did not appear reliably. |
| Host read-only check | No connection | Neither root ADB nor removable storage volumes enumerated. |
| Remaining V41 tests | Stopped | No Rockbox USB, Volume Up, or FASTBOOT testing. |

No V41 marker could be copied because neither ADB nor USB storage became available. The
visible error and source path still narrow the Rockbox failure strongly.

## Root-Cause Analysis

The displayed sentence comes only from `RockboxActivity.waitForStorageAndInit()` after
20 one-second attempts. At the last attempt, the microSD fallback can no longer block,
and the firmware HOME shield had already required primary storage to be mounted,
readable, and writable before launching Rockbox. The added V41 condition was therefore
the likely blocker: its USB quiet-return gate.

V41 stored these values persistently:

```text
usb_return_pending
storage_return_candidate
storage_event_action
storage_event_elapsed_ms
expected_rockbox_exit
```

Its storage receiver processed broadcasts on stock, Settings, and Rockbox routes.
`MEDIA_UNMOUNTED`, `MEDIA_EJECT`, or `MEDIA_SHARED` armed a pending Rockbox exit without
checking that Rockbox had ever reached native main. Mounted events changed the candidate
but did not complete it on a non-Rockbox route, while `UMS_DISCONNECTED` could leave the
last event marked as a non-return event. Nothing cleared this state at a new fixed-route
cold boot.

That makes the observed sequence possible and consistent:

1. normal flash/stock boot media broadcasts leave persistent V41 return state;
2. the next Volume Down boot is a genuine cold Rockbox launch;
3. RockboxActivity sees the old pending USB return;
4. the latest event is not an eligible quiet mounted candidate; and
5. the activity waits 20 seconds and displays the exact observed storage error.

The later stock power/USB behavior is a release-blocking observation but cannot be
assigned one proven cause without device evidence. V42 removes both plausible app-side
contributors: non-Rockbox storage events no longer mutate/start return handling, and the
firmware HOME shield no longer requests `TURN_SCREEN_ON` on the stock route.

## V42 Design

### One state boundary per physical boot and fixed route

`beginFirmwareRouteSession()` runs before the selected payload. It records the fixed
route and boot identity and clears stale USB-return state exactly once when either
changes. It uses `/proc/sys/kernel/random/boot_id` when available and a boot-time
signature fallback, so a later cold boot cannot inherit an earlier USB session.

### Rockbox-only USB state

The storage receiver reads the early-init route first. Stock and Boot Settings return
immediately, before any state mutation or service launch.

On the Rockbox route, native main must begin before `rockbox_usb_session_ready` becomes
true. Media unmount/eject/shared events before that point are treated as normal cold-boot
storage activity and ignored.

Mounted/scanner events are return candidates only when a real Rockbox USB return is
already pending. `UMS_DISCONNECTED` is neutral: it cannot launch Rockbox by itself and
cannot overwrite a valid mounted candidate that is settling.

### Preserved V41 work

V42 retains:

- user-managed theme/config preservation;
- default `tagcache_autoupdate: off`;
- conservative empty tagcache-temp cleanup;
- the five-second mounted/readable return gate after a real USB export; and
- the rapid unexpected-process-loss circuit breaker.

## Artifact

```text
12_build_outputs/y2-v42-boot-scoped-usb.zip
SHA-256 EB7851903E8C6AA752364AF9E82CB580F23ED0CDFE249785D65AA87A4BC48E3A
```

APK:

```text
12_build_outputs/rockbox-android-y2-v42/rockbox-y2-v42-boot-scoped-usb.apk
SHA-256 4CA3BFA799449CB5A30D7DC652DD269A9723CE47868E74C779C2736A352B36BD
```

V42 changes only `system.img` from V41. LK, boot, recovery, route-guard scripts,
kernels, partition data, logo, boot animation, cache, userdata, and all 42 native
Rockbox libraries are byte-identical to V41.

## Offline Validation

- Dedicated V42 checks: 22/22 pass.
- Generic Y2 package shape: pass; correct MT6582/eastaeon82 markers and no Y1 markers.
- Consecutive deterministic package builds: byte-identical.
- Sparse system image: RAW/DONT_CARE only; no FILL chunks.
- Injected APK dump: exact.
- All 42 injected/dumped native libraries: exact V41 payloads.
- V42 DEX markers and source contracts prove boot reset, stock-route isolation,
  native-session eligibility, cold-mount rejection, and neutral `UMS_DISCONNECTED`.

Evidence:

```text
Progress logs/v42-offline-validation/v42-structural-validation.md
Progress logs/v42-offline-validation/v42-structural-validation.json
Progress logs/v42-offline-validation/v42-generic-dry-run.md
Progress logs/v42-offline-validation/v42-generic-dry-run.json
Progress logs/v42-offline-validation/v42-reproducibility.md
Progress logs/v42-offline-validation/v42-reproducibility.json
```

## Physical Preconditions

Before V42 is flashed, official stock must pass all of these:

1. Boot to the normal stock root UI.
2. Short-press power to sleep and wake the display three times.
3. Connect USB once and require the normal Turn on USB storage screen.
4. Enable storage, require the expected PC volumes, safely disable/eject storage, and
   require normal stock return.
5. Unplug and confirm short-press sleep/wake still works.

If official stock fails any item, do not flash V42; investigate the device/cable/host
baseline first.

## Staged V42 Physical Test

Use the same complete-ZIP SP Flash Tool `Download Only` workflow. Never use `Format All`
or `Firmware Upgrade`.

### Gate A - V42 stock isolation

1. Boot with no key and leave the stock root UI visible for 60 seconds.
2. Run three short-press sleep/wake cycles.
3. Connect USB and require the Turn on USB storage screen on the first attempt.
4. Enable storage, confirm both expected volumes, safely disable/eject, and return to
   stock.
5. Unplug and run one more sleep/wake cycle.

Stop if any stock power or USB behavior differs from the restored official baseline.

### Gate B - clean cold Rockbox boot

1. Power off fully with the cable disconnected.
2. Boot holding Volume Down and release after the route is selected.
3. Leave Rockbox for 60 seconds.
4. Require no `Storage is not ready for Rockbox`, language selector, stock UI,
   scan/database prompt, status-strip artifact, restart, or black-screen loop.
5. Do not connect USB during this gate.

### Gate C - return to stock after Rockbox

1. Power off and boot with no key.
2. Confirm stock root UI, one sleep/wake cycle, and first-attempt USB-storage control.
3. Do not continue if the preceding Rockbox boot disturbed stock behavior.

### Gate D - Rockbox theme and USB return

Only after Gates A-C pass:

1. Cold boot Volume Down and wait 30 seconds.
2. Select SNAZZ3, return to root, and wait another 30 seconds.
3. Enable USB storage and confirm both PC volumes.
4. Safely disable/eject with the cable connected; allow 5-15 seconds for the deliberate
   quiet/readiness gate.
5. Require one Rockbox return, SNAZZ3 preserved, and no database/stock UI.
6. Repeat the complete USB enable/disable cycle once.
7. Safely disable/eject, wait for Rockbox, then unplug; Rockbox must remain foreground.

Only after Gate D passes should Volume Up Boot Settings and both-volume FASTBOOT be
retested.

## V42 Evidence Files

```text
y2_rockbox_v42_boot_scoped_usb_marker.txt
y2_rockbox_v42_boot_scoped_usb_snapshot.txt
```

At any failure, stop the current gate, safely disable/eject storage if necessary, power
off when safe, and preserve both V42 files before another prototype flash.
