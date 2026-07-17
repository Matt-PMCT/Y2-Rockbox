# Y2 Session Handoff: Superseded by Completed V58

Date: 2026-07-17 (Australia/Sydney)

V57 has now been physically tested and rejected for the Volume Down route. Resume from:

`00_project_docs/Y2_SESSION_HANDOFF_20260717_V58.md`

The remainder of this file is retained as the historical pre-test V57 handoff.

## Resume here

V56 passed its complete no-key stock gate. On its first disconnected Volume Down cold
boot, Rockbox appeared for about one second and stock then reclaimed the root UI. The
tester powered off without retrying and returned the removable SD.

The full V56 capture is preserved under:

```text
Progress logs/v56-physical-rockbox-brief-stock-reclaim/
```

Capture integrity:

```text
files=36
bytes=4663114
source_to_copy_sha256_matches=36
mismatches=0
```

The SD was safely ejected after collection. Windows reports `D:\` inaccessible. The
tester intends to restore and pass official stock next; do not assume that baseline has
passed until the tester confirms it.

## Exact V56 finding

V56 fixed the V55 Java environment failure and proved the entire early route:

```text
00:06:31.552 Activity Manager receives FIRMWARE_ROUTE
00:06:34.886 Y2FirmwareRouteReceiver receives it
00:06:34.961 RockboxActivity start requested
00:06:35.621 RockboxActivity resumed
00:06:36.138 RockboxActivity gained focus
00:06:36.218 RockboxActivity reported displayed
00:06:36.717 stock SplashActivity starts MainActivity
00:06:36.897 RockboxActivity paused
00:06:37.853 stock MainActivity reported displayed
```

Rockbox remained alive and continued through service startup, resource extraction,
native-main entry, framebuffer construction, and framebuffer attachment. There are
zero matching Rockbox crashes, ANRs, force-stops, low-memory kills, or process deaths.

V56's guard never proved foreground, so it safely performed no stock cleanup. The
guard's snapshot pipeline used `head`, which is absent from this recovery userspace,
and its shorthand component comparison did not accept Window Manager's expanded
component. Its one-second cadence could also miss the observed 0.68-second focus
window. The failed diagnostic pipelines generated 14 `grep` SIGPIPE events and
15 tombstone-copy events; those were diagnostic noise, not Rockbox crashes.

Detailed analysis:

```text
00_project_docs/Y2_V56_PHYSICAL_FOREGROUND_RECLAIM_AND_V57_PLAN.md
Progress logs/v56-physical-rockbox-brief-stock-reclaim/evidence-summary.md
```

## V57 physical candidate

```text
12_build_outputs/y2-v57-focus-proof-guard.zip
Size 363,889,339 bytes
SHA-256 BFCB33BB733A618278F8CC9CC16FEEB72EADE9A74E608E2EE7DBEAB6C694593A

recovery.img
Size 5,793,792 bytes
SHA-256 3229F3B9F1BE822DFE0FB578C054288C382AFA0382688B6B3338D4EA58296DE2
```

Three consecutive complete builds produced the same ZIP hash. The final independent
pair contained the same 15 members, all 15 member hashes matched, both CRC checks
passed, and there were zero mismatches.

The final package passed 35/35 dedicated checks. The exact embedded recovery scripts
were extracted and parsed successfully. Generic validation confirms a valid complete
Y2 package shape, complete official reference, expected SP Flash layout, and no missing
required member.

Reports:

```text
Progress logs/v57-offline-validation/v57-reproducibility.md
Progress logs/v57-offline-validation/v57-structural-validation.md
Progress logs/v57-offline-validation/v57-generic-firmware-validation.md
```

## Exact V57 delta

Against exact V56, only `recovery.img` changes. Within recovery, only:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Verified exact V56:

- LK and every other complete-package member;
- normal-stock `boot.img`;
- `system.img`, APK, and all Rockbox native libraries;
- recovery kernel, static header fields, and MediaTek `RECOVERY` label;
- recovery `init.rc`, `init.environ.rc`, and USB guard;
- every unrelated recovery CPIO entry.

## What V57 changes

- Removes every `head`, `cut`, and `expr` invocation from the changed scripts.
- Uses the full kernel boot ID for current-boot correlation.
- Publishes a current-boot signal only after output-validated route delivery.
- Requires both that signal and positive Activity/Window Manager foreground proof
  before any stock process action.
- Matches target package and activity class separately, accepting shorthand or expanded
  components.
- Performs a bounded rapid proof sweep around dispatch instead of relying on one-second
  sampling alone.
- Records the exact proof before killing only exact `com.innioasis.y2` processes.
- Retains selected-target reassertion if foreground is subsequently lost.
- Begins lightweight outcome capture before expensive full snapshots.
- Adds command-availability and Activity Manager events-buffer evidence.
- Retains V56's bounded environment, readiness, dispatch, activity, process, package,
  power, display, storage, memory, app-marker, guard, logcat, input, dmesg, copy, and
  explicit-completion diagnostics under `Y2_V57_DEBUG`.

The fail-safe remains strict: no validated current-boot signal or no target proof means
no stock cleanup.

## Exact next physical sequence

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

1. Restore the complete official-stock package:
   `12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip`,
   SHA-256
   `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
2. Boot official stock with no held key and confirm the controlled stock baseline.
3. Fully power off and reinstall the safely ejected removable SD.
4. Flash only the complete V57 ZIP through the proven full-package Download Only
   workflow.
5. Boot V57 with no held key and pass the complete stock gate: root UI, idle timeout,
   three sleep/wake cycles, long-power menu, USB storage, and post-unplug power.
6. Stop at the first stock-gate failure.
7. Only after that pass, fully power off, disconnect USB, and perform one cold boot
   with Volume Down held using the same proven button procedure.
8. Any stock UI, popup, repeated logo, crash, or Rockbox instability is a failure. Do
   not retry.
9. If Rockbox remains visible, check only responsiveness and stability for at least
   20 seconds. Do not test sleep/wake or USB.
10. Power off, return the SD to the PC, and preserve `Y2_V57_DEBUG` plus inherited
    evidence before any other boot.
