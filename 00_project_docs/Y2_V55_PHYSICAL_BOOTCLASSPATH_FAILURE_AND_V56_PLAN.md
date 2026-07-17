# Y2 V55 Physical BOOTCLASSPATH Failure and V56 Plan

Date: 2026-07-17 (Australia/Sydney)

## Resume point

V55 passed the complete no-key stock boot but failed its first Volume Down boot. LK,
the selected recovery ramdisk, native Binder readiness, receiver registration, and
primary-storage mount all worked. Rockbox did not start because the early route
service's `am` child inherited no Android `BOOTCLASSPATH`.

The complete SD capture is preserved at:

`Progress logs/v55-physical-volume-down-stock-multisplash/sd-capture-20260717/`

The detailed timestamp/counter analysis is:

`Progress logs/v55-physical-volume-down-stock-multisplash/evidence-summary.md`

Capture audit:

```text
files=132
bytes=38904040
source_to_copy_sha256_matches=132
mismatches=0
```

## Decisive evidence

V55 proved its native gate at uptime 14.61 seconds, then attempted the fixed route.
All 72 attempts failed before Activity Manager received anything:

```text
boot class: am.jar
ERROR: must specify non-'.' bootclasspath
JNI_CreateJavaVM failed
```

Counts:

```text
JNI_CreateJavaVM failures=72
Activity Manager FIRMWARE_ROUTE broadcasts=0
Y2FirmwareRouteReceiver deliveries=0
RockboxActivity starts=0
```

The script also exposed a second defect: `expr` blanked its counters, so the intended
five broadcast attempts became an unbounded loop. Shell built-in arithmetic worked and
is mandatory for V56.

## V56 completed build

V56 is an evidence-first recovery-route correction over exact V55:

1. Keep the already passing no-key path byte-identical.
2. Keep LK, system/APK, kernels, foreground guard, early logger, and USB guard exact.
3. Replace every external `expr` counter with `$((...))`.
4. Capture the route service's complete inherited environment before dispatch.
5. Prove and record Android boot-class-path availability before launching `am`.
6. Bound every Java preflight/dispatch attempt and validate the expected output.
7. If the early environment cannot support a Java client, wait for the physically
   proven boot-complete environment instead of issuing a retry storm.
8. Record enough process, focus, activity, storage, boot animation, HOME, route,
   app-marker, and command-output state to distinguish every remaining failure stage.
9. Preserve a completion record for success, fallback, timeout, and power-off windows.

V53 already proved that the boot-complete route can launch stable Rockbox after stock
HOME. V56 may use that proven timing as a safety fallback; it must not sacrifice route
delivery merely to chase a pre-HOME handoff.

Completed artifact:

```text
12_build_outputs/y2-v56-bootclasspath-bounded-route.zip
Size 363,888,898 bytes
SHA-256 4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7
```

The complete ZIP and all 15 member hashes reproduced exactly across two builds. The
reproduced archive passed 30/30 dedicated checks plus the generic complete-package
shape dry run. The exact firmware delta is `recovery.img` only; its exact CPIO delta is
the route, foreground-guard, and early-diagnostic scripts only.

Current restart handoff:

`00_project_docs/Y2_SESSION_HANDOFF_20260717_V56.md`

## Physical gate after build

Use only the complete V56 ZIP with the established manual Download Only workflow.
Never use Format All.

1. Restore and prove official stock.
2. Flash the complete V56 ZIP.
3. Pass the complete no-key stock gate.
4. Power off and cold-boot Volume Down once without USB.
5. Stop on any stock UI, popup, loop, crash, or Rockbox instability.
6. Power off and preserve the new V56 plus inherited V55/V54 evidence.
7. Defer Rockbox USB, sleep/wake, Settings, FASTBOOT, and repeat attempts.
