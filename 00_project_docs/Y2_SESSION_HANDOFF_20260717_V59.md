# Y2 Session Handoff: V59 Ready for Controlled Physical Gate

Date: 2026-07-17 (Australia/Sydney)

> Pre-test handoff. For the session immediately after the V59 physical test, continue
> from `00_project_docs/Y2_SESSION_HANDOFF_20260718_V59_POST_TEST.md`.

## Resume here

V58 passed its complete no-key stock gate. Its disconnected Volume Down boot then
launched usable Rockbox and kept it foreground. The operator navigated Rockbox and
selected the SNAZZ3 theme.

Short-power sleep/wake did not work. The device was powered off and the removable SD
was returned to the PC. The complete V58 evidence is preserved under:

`Progress logs/v58-physical-rockbox-pass-sleep-wake-failure/`

Capture integrity:

```text
files=48
bytes=11948973
source_to_copy_sha256_matches=48
mismatches=0
```

Four current root marker/snapshot files were also preserved and hashed. The expected
FAT32 `D:` / `SD_CARD` was safely ejected through the Windows shell and `D:` was
confirmed absent. It is safe for the operator to remove it and perform the
official-stock baseline reset.

Detailed debrief:

```text
Progress logs/v58-physical-rockbox-pass-sleep-wake-failure/evidence-summary.md
00_project_docs/Y2_V58_PHYSICAL_POWER_GATE_AND_V59_PLAN.md
```

## Exact V58 finding

V58 solved the foreground race:

```text
00:04:01.969  Android starts stock HOME SplashActivity
00:04:02.000  stock HOME PID 1175 starts
uptime 15.29  Rockbox is proved resumed/focused/current
uptime 15.45  V58 kills exact stock PID 1175
00:04:02.766  Activity Manager records stock process death
00:04:04.619  Activity Manager reports RockboxActivity displayed
```

Rockbox attached its 480x360 framebuffer, entered native main, and reached its
20-second healthy checkpoint. It remained focused through the captured interaction.
There was no Rockbox Java crash, native fatal signal, ANR, low-memory kill, persistent
wake lock, or spontaneous process death.

All six short-power requests reached Window Manager and
`PowerManagerService.goToSleepNoUpdateLocked()`. None produced a sleep transition.
Every relevant snapshot instead showed:

```text
mWakefulness=Awake
mScreenOn=true
mBootCompleted=false
Wake Locks: size=0
mWakeLockSummary=0x0
```

Activity Manager remained:

```text
User #0: mState=BOOTING
mBooting=true
sys.boot_completed=<empty>
```

V58 killed stock HOME before its HOME-stack activity could report idle. Rockbox was in
a separate application task, so its healthy activity could not complete Android boot.
Android 4.4 rejects sleep while `mBootCompleted` is false. This is the exact cause of
the physical power failure.

## V59 physical candidate

```text
12_build_outputs/y2-v59-boot-completion-bridge.zip
Size 363,891,919 bytes
SHA-256 CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB

recovery.img
Size 5,795,840 bytes
SHA-256 43BE4755D999A1F0F5AB98BB4A9B490261777121A39E2720A185E31906A2BC34
```

Three consecutive complete builds produced the same ZIP and recovery hashes. The final
package contains exactly 15 unique members and has clean CRCs. Its exact embedded
scripts parse successfully.

Final validation:

```text
dedicated structural/safety checks: 41/41 PASS
generic Y2 package shape: PASS
official comparison reference: complete
SP Flash configuration: PASS
missing required members: none
all images fit their scatter partitions: PASS
```

Reports:

```text
Progress logs/v59-offline-validation/v59-reproducibility.md
Progress logs/v59-offline-validation/v59-structural-validation.md
Progress logs/v59-offline-validation/v59-generic-firmware-validation.md
```

## Exact V59 delta

Against exact V58, only `recovery.img` changes. Within recovery, only:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Verified exact V58:

- every complete-package member other than `recovery.img`;
- LK, normal-stock boot image, system image, APK, and native libraries;
- recovery kernel, static boot-image fields, and MediaTek `RECOVERY` label;
- recovery `init.rc`, `init.environ.rc`, and USB guard;
- every unrelated recovery CPIO entry.

## What V59 changes

- Retains V58's output-validated early route and same-snapshot selected-target proof.
- Records exact stock processes after proof but never kills them.
- Never force-stops, disables, clears, or changes preferred HOME/package state.
- Allows the existing stock HOME process one bounded natural reclaim so HOME can report
  idle and Android can publish `sys.boot_completed=1`.
- If natural completion does not occur within eight seconds, explicitly starts the
  exact stock HOME intent once and waits a further bounded 20 seconds.
- Reasserts the selected Rockbox target immediately when real boot completion appears.
- Returns Rockbox as a fail-safe even if the bounded bridge times out.
- After the bridge, reasserts a lost Rockbox target only when PowerManager reports both
  `mWakefulness=Awake` and `mScreenOn=true`.
- Performs no target start while Android is asleep or the screen is off.
- Adds `boot-completion-bridge-<boot-id>-<route>.txt` with natural/fallback bridge,
  Activity Manager boot state, PowerManager gate, focus, exact process, command result,
  completion, target-return, and sleep-hold evidence.
- Retains full route/early logcat, Activity Manager events, raw input, power, display,
  window, activity, process, package, storage, dmesg, memory, app-marker, staged-copy,
  and explicit completion diagnostics under `Y2_V59_DEBUG`.

Expected visible tradeoff: Rockbox should appear early, stock HOME may appear briefly
for the one-time boot-completion bridge, and Rockbox should return automatically. Do
not press keys during that bridge. Its exact duration will be measured from the SD log.

## Exact next physical sequence

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

1. Restore the complete official-stock package:
   `12_build_outputs/y2-official-stock-v3.1.7-20260601-full.zip`,
   SHA-256
   `AD9B935F8C1E3914821E7C3759C6030D093DFB791E7E4C8DBCCAE15CD79B1306`.
2. Boot official stock with no held key and confirm the controlled stock baseline.
3. Fully power off and reinstall the safely ejected removable SD.
4. Flash only the complete V59 ZIP through the proven full-package Download Only
   workflow.
5. Boot V59 with no held key and pass the complete stock gate: root UI, idle timeout,
   three sleep/wake cycles, long-power menu, USB storage, and post-unplug power.
6. Stop at the first stock-gate failure.
7. Only after that pass, fully power off, disconnect USB, and perform one cold boot
   while continuously holding Volume Down from power application.
8. Wait without pressing anything. Rockbox should appear; a brief stock bridge is
   expected; Rockbox must return automatically.
9. If stock remains for 30 seconds, Rockbox crashes, the device loops, or the screen
   becomes stuck, treat that as failure. Do not retry.
10. Once Rockbox has returned and remained responsive for 30 seconds, perform three
    controlled cycles:
    - short-press power;
    - verify the screen turns fully off and wait three seconds;
    - short-press power;
    - verify the same Rockbox session returns and remains responsive.
11. Do not test USB on the Rockbox route yet.
12. Power off, return the SD to the PC, and preserve `Y2_V59_DEBUG`, the V59 root
    latest markers, and inherited V58 evidence before any other V59 boot.

## What to report

Report the observations in order:

1. V59 no-key stock gate pass/failure.
2. First visible screen after the Volume Down boot.
3. Whether stock appeared during the bridge, and approximately how long.
4. Whether Rockbox returned without input.
5. Whether navigation still worked and SNAZZ3 remained selected.
6. For each short-power cycle: display off, wait, wake, and returned UI.
7. Any logo loop, popup, black screen, crash message, unexpected haptic, or stock UI.

The SD logs will determine the Android-side chronology, but the visible bridge duration
and whether the panel truly went dark still need the operator's observation.

## Repository state

The V59 source, validator, debrief, reports, documentation, and handoff are committed
separately from pre-existing unrelated workspace changes. Large firmware artifacts
remain intentionally ignored by git.
