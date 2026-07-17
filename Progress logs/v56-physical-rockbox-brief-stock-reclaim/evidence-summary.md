# V56 Physical Volume-Down Debrief

Date: 2026-07-17 (Australia/Sydney)

## Physical result

- The complete V56 no-key stock gate passed.
- On the first disconnected cold boot with Volume Down held, the device showed the
  Innioasis logo, splash, dim logo, and haptic feedback.
- Rockbox appeared for about one second.
- The stock root UI then replaced Rockbox.
- The device was powered off without retrying and the removable SD was returned to the
  PC.

This is a failed V56 early-route gate, but it is the first build in this sequence to
prove the complete early broadcast-to-visible-Rockbox path.

## Capture integrity

The complete `Y2_V56_DEBUG` directory and both V56 root markers were copied read-only
from the FAT32 `SD_CARD` volume into `sd-capture-20260717/`.

```text
files=36
bytes=4663114
source_to_copy_sha256_matches=36
mismatches=0
```

## Proven event sequence

The early full logcat gives an unambiguous sequence:

```text
00:06:31.552 Activity Manager receives org.rockbox.y2.FIRMWARE_ROUTE
00:06:34.886 Y2FirmwareRouteReceiver receives the route
00:06:34.961 Activity Manager starts org.rockbox/.RockboxActivity
00:06:35.621 RockboxActivity reports onResume
00:06:36.138 Window Manager gives RockboxActivity focus
00:06:36.218 Activity Manager reports RockboxActivity displayed
00:06:36.717 the still-running Innioasis SplashActivity starts MainActivity
00:06:36.897 RockboxActivity reports onPause
00:06:37.224 Innioasis MainActivity reports onResume
00:06:37.853 Activity Manager reports Innioasis MainActivity displayed
```

The `org.rockbox` process remained alive after losing focus. There are zero matching
Rockbox crashes, ANRs, force-stops, low-memory kills, or process deaths. App diagnostics
subsequently record resource extraction, service startup, native-main entry, framebuffer
construction, and framebuffer attachment. This was foreground displacement, not a
Rockbox crash.

## Exact V56 guard failure

V56's guard was designed to wait for proven Rockbox foreground before killing the
background stock process. It never saw the proof, so it correctly performed no stock
cleanup.

Two implementation mistakes explain the miss:

1. `focus_snapshot()` ended its pipeline with `head -n 2`, but this recovery userspace
   has no `head` executable. The function therefore returned an empty snapshot.
2. The target comparison used the shorthand component
   `org.rockbox/.RockboxActivity`, while Window Manager logged the expanded component
   `org.rockbox/org.rockbox.RockboxActivity`.

Rockbox held visible focus for roughly 0.68 seconds. A one-second guard cadence was also
not sufficient as the only proof mechanism for that short window.

The unsupported `head` pipelines caused collateral diagnostic noise:

```text
captured_head_not_found=4
diagnostic_grep_SIGPIPE=14
tombstone_copy_events=15
```

Those SIGPIPE events were from diagnostic `grep` writers losing their downstream
consumer; they were not Rockbox failures.

## V57 decision

V57 must remain exact V56 except for the same three recovery scripts. It will:

- remove every `head` and `cut` dependency from the changed recovery scripts;
- use the full kernel boot ID without an external truncation tool;
- match target package and activity class independently so shorthand and expanded
  component formats both work;
- have the route script publish a current-boot dispatch-complete signal immediately
  after the output-validated broadcast;
- make the guard perform a bounded high-frequency Activity Manager and Window Manager
  proof sweep around that signal;
- kill only exact `com.innioasis.y2` processes and only after the target foreground
  proof is recorded;
- immediately retain the proof snapshot, stock-process action, and target reassert
  output;
- start route outcome sampling before expensive full snapshots;
- add a dedicated Activity Manager events-buffer capture and a recovery-tool
  availability audit;
- retain the complete bounded V56 environment, readiness, dispatch, focus, activity,
  process, package, power, display, storage, memory, app-marker, logcat, input, dmesg,
  guard, copy, and completion evidence.

V57 must not change LK, normal `boot.img`, `system.img`, the APK, any Rockbox native
library, the recovery kernel, recovery init files, the USB guard, or any unrelated
recovery entry.
