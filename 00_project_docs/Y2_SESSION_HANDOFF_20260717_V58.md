# Y2 Session Handoff: V58 Ready for Controlled Physical Gate

Date: 2026-07-17 (Australia/Sydney)

> Superseded after physical testing. V58 launched usable Rockbox but blocked Android
> boot completion and therefore sleep/wake. Continue from
> `00_project_docs/Y2_SESSION_HANDOFF_20260717_V59.md`.

## Resume here

V57 passed its complete no-key stock gate. The operator described that boot as normal
apart from a slight transient black screen. Its first disconnected Volume Down cold boot
failed to leave Rockbox visible, and the device was powered off without another V57
attempt.

The complete V57 removable-SD evidence is preserved under:

`Progress logs/v57-physical-volume-down-failure/`

Capture integrity:

```text
files=48
bytes=54352390
source_to_copy_sha256_matches=48
mismatches=0
```

The expected removable `D:` / `SD_CARD` was safely ejected and `D:` was confirmed
absent. The operator can remove it and prepare the official-stock control. Do not assume
that new official baseline has passed until the operator confirms it.

No additional visual reconstruction is needed for the V58 design. The V57 logs contain
the complete Android-level failure sequence.

## Exact V57 finding

V57 successfully delivered the early route and proved Rockbox foreground:

```text
00:02:14.214  Rockbox receives FIRMWARE_ROUTE
00:02:14.305  Activity Manager accepts RockboxActivity start
00:02:14.310  RockboxActivity task/activity created
uptime 19.36 current-boot dispatch signal written after validated output
uptime 19.43 route process proves Rockbox focused
00:02:14.896  stock SplashActivity requests MainActivity
00:02:14.897  Activity Manager pauses Rockbox and moves stock task front
00:02:15.016  RockboxActivity onResume
00:02:15.107  RockboxActivity onPause
uptime 19.98 separate guard notices the dispatch signal
uptime 20.06 separate guard begins proof probes and sees only stock
```

Stock requested MainActivity 586 ms after RockboxActivity creation. Rockbox's measured
resumed interval was only 91 ms. The separate guard saw the signal about 620 ms after
it was created, missed the earlier route-side proof, and correctly performed zero stock
actions.

There was no Rockbox Java crash, native fatal signal, ANR, force-stop, low-memory kill,
or process death. RockboxService remained alive; later app evidence records framebuffer
construction and a healthy native-main checkpoint. This was a foreground race, not a
Rockbox crash.

Detailed debrief:

```text
Progress logs/v57-physical-volume-down-failure/evidence-summary.md
00_project_docs/Y2_V57_PHYSICAL_INLINE_GUARD_MISS_AND_V58_PLAN.md
```

## V58 physical candidate

```text
12_build_outputs/y2-v58-inline-focus-takeover.zip
Size 363,890,009 bytes
SHA-256 E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662

recovery.img
Size 5,795,840 bytes
SHA-256 266D633AF87034330C30B115C88639439BD8B7F5DB5E090B94351266299AE51D
```

Three consecutive complete builds produced the same ZIP size/hash and recovery hash.
The final package contains exactly 15 unique members and has clean CRCs. Its exact
embedded scripts parse successfully.

Final validation:

```text
dedicated structural/safety checks: 38/38 PASS
generic Y2 package shape: PASS
official comparison reference: complete
SP Flash configuration: PASS
missing required members: none
```

Reports:

```text
Progress logs/v58-offline-validation/v58-reproducibility.md
Progress logs/v58-offline-validation/v58-structural-validation.md
Progress logs/v58-offline-validation/v58-generic-firmware-validation.md
```

## Exact V58 delta

Against exact V57, only `recovery.img` changes. Within recovery, only:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Verified exact V57:

- every complete-package member other than `recovery.img`;
- LK, normal-stock boot image, system image, APK, and native libraries;
- recovery kernel, static boot-image fields, and MediaTek `RECOVERY` label;
- recovery `init.rc`, `init.environ.rc`, and USB guard;
- every unrelated recovery CPIO entry.

## What V58 changes

- Keeps the V57 validated route and full current-boot identity.
- Configures the exact selected Rockbox or Boot Settings package, class, and component.
- Uses the route process's immediate combined Activity/Window Manager snapshot.
- Requires selected target package and class in that same snapshot.
- Records the proof before any process action.
- Kills only exact `com.innioasis.y2` or `com.innioasis.y2:*` process names.
- Never force-stops/disables a package or changes persistent package state.
- Reasserts the selected activity immediately after the exact process action and records
  the complete `am start` result/output.
- Performs heavy snapshots and SD copies only after proof, action, and reassertion.
- Performs no stock cleanup if dispatch validation or selected-target proof is absent.
- Retains the independent V57 guard for fallback ownership and reassertion.
- Adds `inline-takeover-<boot-id>-<route>.txt` containing proof, exact pre/post process
  rows, PID/name, kill result, reassert output, and post-action foreground state.
- Retains route, full logcat, Activity Manager events, early, process, package, display,
  power, storage, input, dmesg, memory, app-marker, bounded-copy, and explicit-completion
  diagnostics under `Y2_V58_DEBUG`.

## Exact next physical sequence

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

1. Restore the complete official-stock package:
   `12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip`,
   SHA-256
   `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
2. Boot official stock with no held key and confirm the controlled stock baseline.
3. Fully power off and reinstall the safely ejected removable SD.
4. Flash only the complete V58 ZIP through the proven full-package Download Only
   workflow.
5. Boot V58 with no held key and pass the complete stock gate: root UI, idle timeout,
   three sleep/wake cycles, long-power menu, USB storage, and post-unplug power.
6. Stop at the first stock-gate failure.
7. Only after that pass, fully power off, disconnect USB, and perform one cold boot
   while continuously holding Volume Down from power application.
8. Any stock UI, popup, repeated logo, crash, or Rockbox instability is a failure. Do
   not retry.
9. If Rockbox remains visible, check responsiveness and stability for at least 30
   seconds. Do not test sleep/wake or USB.
10. Power off, return the SD to the PC, and preserve `Y2_V58_DEBUG` plus inherited
    evidence before any other V58 boot.
