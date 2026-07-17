# V55 Physical Volume-Down Failure: Evidence Summary

Date: 2026-07-17 (Australia/Sydney)

## Physical result

- The complete V55 no-key stock boot passed.
- The first allowed Volume Down cold boot did not launch Rockbox.
- The visible sequence was the Innioasis logo/splash, a dim logo, the media-scan and
  storage-change prompts, and the stock root UI.
- The device was powered off and the removable SD was returned to the PC without a
  second V55 attempt.

## Capture integrity

The powered-off card was copied read-only from `D:` to:

`Progress logs/v55-physical-volume-down-stock-multisplash/sd-capture-20260717/`

The capture contains the complete card-visible `Y2_V55_DEBUG` and `Y2_V54_DEBUG`
trees plus the relevant V54/V55 root markers:

- 132 files;
- 38,904,040 bytes;
- 132/132 source-to-copy SHA-256 comparisons matched;
- zero mismatches.

## What worked

LK selected the intended Rockbox route and the recovery ramdisk started the correct
services:

```text
y2.firmware.route=rockbox
init.svc.y2v38rbroute=running
init.svc.y2v40routeguard=running
init.svc.y2v54earlydiag=running
```

V55's native readiness work also succeeded:

- package and activity Binder services were visible from the first sample;
- `dumpsys package org.rockbox` exposed
  `org.rockbox/.Y2FirmwareRouteReceiver` at uptime 12.78 seconds;
- `/storage/sdcard0` mounted at uptime 14.61 seconds;
- V55 reached `readiness=proven`.

The foreground guard remained fail-safe. It never saw Rockbox foreground and never
killed the stock package.

## Exact V55 failure

V55's route service starts at `post-fs-data`. That service inherited an early init
environment in which the Android `BOOTCLASSPATH` was not populated. Every attempted
`am broadcast` therefore started a Dalvik client with only `am.jar` in its boot class
path and failed:

```text
dalvikvm: boot class:
dalvikvm:   (0) am.jar
dalvikvm: ERROR: must specify non-'.' bootclasspath
AndroidRuntime: JNI_CreateJavaVM failed
```

The V55 route output contained linker warnings but no `Broadcasting:` or
`Broadcast completed:` record. The logcat contained:

- 72 `JNI_CreateJavaVM failed` events from 00:01:43.875 through 00:04:46.144;
- zero Activity Manager `org.rockbox.y2.FIRMWARE_ROUTE` broadcasts;
- zero `Y2FirmwareRouteReceiver` route deliveries;
- zero RockboxActivity starts.

This is an environment failure, not a Binder-readiness, package-registration, LK,
storage-mount, or Rockbox-native failure. A retained successful V53/V54 stock-route
client started after boot completion and inherited the full 21-entry Android boot
class path; its otherwise equivalent `am broadcast` completed normally.

## Retry-loop defect

The Y2 shell does not provide a working `expr` command in this service context. V55
used `expr` for its readiness, broadcast, and capture counters. The first counter value
was logged as `0`; later values were empty. The intended five-attempt broadcast loop
therefore did not terminate and produced all 72 failed Dalvik clients until power-off.

The shell's built-in arithmetic did work: V55's storage counter reached 771. Future
ramdisk scripts must use `$((...))` for every counter and must verify success from
command output, not only the unreliable wrapper exit code.

## Stock UI and popup correlation

The stock splash started at 00:01:43.250, after Package Manager became ready but before
V55 could deliver a route. Stock MainActivity started at 00:01:48.231 and Android began
`BOOT_COMPLETED` at 00:01:48.264. The Innioasis database refresh then enumerated the
changed SD diagnostic contents, matching the observed media-scan/storage-change
prompts.

The second boot-animation and stock-activity sequence began during power-off at
00:04:43 and was followed by the media unmount killing the stock process. It was
captured because the runaway V55 logger/dispatcher was still alive; it is not evidence
of a Rockbox launch.

## V56 correction boundary

V56 will retain exact V55 LK, normal-stock boot image, system/APK, recovery kernel,
foreground guard, early logger, USB guard, and every unrelated firmware member.

The recovery route script will:

- replace every `expr` counter with shell built-in arithmetic;
- capture the inherited environment and `/proc` process environments needed to prove
  `BOOTCLASSPATH`, `ANDROID_ROOT`, and service ancestry;
- record the exact `am` wrapper, app-process target, boot-class-path state, and a
  bounded preflight result;
- avoid any unbounded Java-client retry;
- use the physically proven post-boot environment as a bounded fallback if an early
  dispatch cannot be proven;
- record distinct pre-dispatch, per-attempt, delivery, foreground, process, storage,
  boot-animation, HOME, and completion timelines;
- copy evidence immediately to both shared-storage roots whenever mounted;
- leave stock untouched unless Rockbox is proven foreground.

The first V56 physical goal remains narrow: complete no-key stock gate, then one
no-USB Volume Down cold boot and immediate evidence preservation.
