# Y2 Session Handoff: V59 Post-Test Intake

Date: 2026-07-18 (Australia/Sydney)

## Start here tomorrow

Treat the operator's first message as the result of the just-completed V59 physical
test. Do not make them repeat project history. Extract the visible chronology from
their report, then preserve the SD evidence before proposing or building V60.

The actual V59 result is deliberately not invented in this handoff. Record the
operator's report verbatim under a new physical-test debrief, then use the debug files
to reconstruct the Android-side chronology.

At the time this handoff was prepared:

```text
latest committed build=V59
latest commit=3bca4b2 Build and validate V59 boot completion bridge
removable D: present=false
V59 physical result=pending operator's next report
```

The SD had already been safely ejected after the V58 evidence copy. The operator may
reinsert it for the V59 test. On resume, discover the actual removable drive rather
than assuming it is still `D:`.

## V59 artifact just tested

```text
12_build_outputs/y2-v59-boot-completion-bridge.zip
Size 363,891,919 bytes
SHA-256 CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB

recovery.img
Size 5,795,840 bytes
SHA-256 43BE4755D999A1F0F5AB98BB4A9B490261777121A39E2720A185E31906A2BC34
```

Build assurance:

```text
three identical complete builds
dedicated structural/safety checks=41/41 PASS
generic Y2 package shape=PASS
official comparison reference=complete
SP Flash configuration=PASS
all images fit their scatter partitions=PASS
```

V59 is exact V58 except `recovery.img`. Inside recovery, only these three scripts
change:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

LK, normal-stock boot, system image, APK/native payload, recovery kernel, recovery init
and environment, USB guard, and every unrelated firmware/ramdisk entry are exact V58.

## What V59 was designed to prove

V58 successfully launched usable Rockbox, let the operator navigate and select SNAZZ3,
and remained healthy. Sleep failed because V58 killed stock HOME before its HOME-stack
activity reported idle:

```text
sys.boot_completed=<empty>
Activity Manager mBooting=true
User #0 mState=BOOTING
PowerManager mBootCompleted=false
mWakefulness=Awake
mScreenOn=true
```

All six V58 short-power requests reached `goToSleepNoUpdateLocked()`, but Android 4.4
rejected them because boot was incomplete. There was no persistent Rockbox wake lock
and no Rockbox crash.

V59 therefore:

- retains V58's validated early Rockbox launch and target proof;
- observes and preserves every stock process instead of killing it;
- allows an eight-second bounded natural stock-HOME idle bridge;
- starts the exact stock HOME intent once only as a 20-second bounded fallback;
- waits for real `sys.boot_completed=1`;
- returns Rockbox automatically after completion;
- returns Rockbox as a fail-safe if the bounded bridge times out;
- never force-stops, disables, clears, or changes preferred HOME/package state;
- never forges `sys.boot_completed`;
- reasserts Rockbox after the bridge only when PowerManager reports both
  `mWakefulness=Awake` and `mScreenOn=true`;
- holds all target starts while Android is asleep or the screen is off.

Expected physical sequence:

```text
Rockbox appears early
stock HOME may appear briefly for the one-time boot-completion bridge
Rockbox returns automatically
short power sleeps
next short power wakes to the existing Rockbox session
```

## First response intake

Extract and record these facts from the operator's next message:

```text
no-key V59 stock gate:
first visible screen on Volume Down boot:
did Rockbox appear:
did stock appear during the bridge:
approximate stock/black-screen duration:
did Rockbox return automatically:
did navigation work:
was SNAZZ3 still selected:
sleep cycle 1 off/wake/result:
sleep cycle 2 off/wake/result:
sleep cycle 3 off/wake/result:
logo loop/popup/haptic/crash/black screen:
final power state:
SD location in PC:
```

The debug files can determine route delivery, focus, boot completion, process
lifecycle, PowerManager state, and input delivery. The operator is still needed for:

- whether the panel visibly went fully dark;
- approximate duration and appearance of the bridge;
- whether the returned screen was the same usable Rockbox session;
- any visual corruption not represented in Android logs.

Do not ask them to repeat details already present in their message.

## Immediate evidence-preservation sequence

If the operator says the SD is in the PC:

1. Enumerate removable volumes and verify the expected FAT32 `SD_CARD`; do not assume a
   drive letter.
2. Inventory these before changing anything:

```text
Y2_V59_DEBUG/
y2_v59_*_latest.txt
y2_rockbox_*_marker.txt
y2_rockbox_*_snapshot.txt
```

3. Copy the complete evidence to a result-specific directory, for example:

```text
Progress logs/v59-physical-<concise-result>/sd-capture-20260718/
```

4. Preserve every V59 route and early session, root latest marker, bridge/guard record,
   inherited V58 support record, app marker, and snapshot. Do not select only the files
   that fit the first theory.
5. Record source path, destination path, file count, total bytes, and per-file SHA-256.
6. Verify every copied file against its SD original before ejecting.
7. Safely eject the verified removable volume through the Windows shell.
8. Confirm the drive path is absent.
9. Tell the operator clearly that the SD is safe to remove and they can restore the
   official-stock control.
10. Perform all subsequent analysis from the verified workspace copy.

Do not delete, rename, repair, format, or write new diagnostic files onto the SD.

If the operator has not inserted the SD, continue the visible-result debrief but do not
design V60 as final until the removable evidence is collected.

## Files to correlate first

Use the current V59 session and full boot ID. Start with:

```text
00-summary.txt
07-native-readiness.txt
08-route-dispatch.txt
09-route-outcome-timeline.txt
10-state-timeline.txt
20-logcat-live.txt
21-input-events-live.txt
23-activity-events-live.txt
30-power-display-window.txt
31-activity-process-package.txt
support-inline-takeover-*.txt
support-guard-rockbox.txt
support-boot-completion-bridge-*.txt
boot-completion-bridge-*.txt
y2_v59_rockbox_latest.txt
y2_v59_rockbox_early_latest.txt
y2_rockbox_*_marker.txt
y2_rockbox_*_snapshot.txt
```

Root latest files may be newer than the last bounded session copy if the device was
powered off before a scheduled full checkpoint. Preserve and compare both.

## Required V59 chronology

Reconstruct these events with wall time and uptime:

1. route selection and full boot ID;
2. receiver readiness and output-validated broadcast;
3. RockboxActivity create/resume/focus/display;
4. inline proof and exact stock processes preserved;
5. natural stock HOME reclaim, if any;
6. fallback stock HOME request, if used;
7. first `sys.boot_completed=1`;
8. Activity Manager `mBooting`/user-state transition;
9. PowerManager `mBootCompleted=true`;
10. automatic Rockbox return and proof;
11. each raw power key down/up;
12. each `goToSleepNoUpdateLocked()` call;
13. each real transition to `mWakefulness=Asleep` and `mScreenOn=false`;
14. each wake transition and Rockbox lifecycle return;
15. any guard `action=hold-for-sleep`;
16. any guard target request during an intended sleep interval;
17. final long-power shutdown and last copied checkpoint.

Specifically distinguish:

- Rockbox process death versus ordinary activity pause/resume;
- a stock HOME bridge versus an uncontrolled stock reclaim;
- sleep rejection versus successful sleep followed by failed wake;
- Android wake success versus Rockbox failing to regain focus;
- guard-induced wake/relaunch versus normal Activity Manager resume.

## Result branches

### A. Full V59 pass

Criteria:

- no-key stock gate passes;
- Volume Down launches Rockbox;
- any stock bridge is bounded;
- Rockbox returns automatically;
- navigation works;
- three sleep/wake cycles return the same usable Rockbox session;
- no crash, loop, popup takeover, or unwanted guard start during sleep.

Action:

- do not automatically build V60;
- finish the V59 debrief and prove the log chronology;
- promote V59 to the next controlled gate;
- the next physical boundary is one Rockbox USB export/return cycle, still with deep
  evidence and a fresh official-stock baseline;
- make a new build only if the evidence identifies a defect that requires code change.

### B. Rockbox returns, but sleep still does not turn the panel off

Check:

- whether `sys.boot_completed` reached `1` before the first short press;
- whether PowerManager changed to `mBootCompleted=true`;
- whether the press reached `goToSleepNoUpdateLocked()`;
- wake-lock state at the exact press;
- Rockbox window flags/lifecycle;
- guard activity at the press;
- display state and brightness.

Do not add display/sysfs workarounds or remove diagnostics without proof.

### C. Sleep succeeds, but wake does not restore Rockbox

Check:

- raw wake key delivery;
- `wakeUpNoUpdateLocked` and `mWakefulness=Awake`;
- screen-on state;
- RockboxActivity pause/stop/resume/new-intent;
- Rockbox process/service continuity;
- guard's power classification and target request;
- framebuffer surface recreation.

Constrain V60 to the failed wake/foreground boundary.

### D. Stock bridge appears and Rockbox never returns

Check:

- natural bridge versus explicit fallback;
- `sys.boot_completed`;
- exact `am start` result/output;
- target-return proof probes;
- Rockbox process/service state;
- rapid-relaunch guard state;
- current/focused/resumed activities.

Do not restore stock-process kills. Preserve the boot-completion correction and fix only
the return path supported by evidence.

### E. Rockbox never appears, or the device loops/crashes

Check route delivery, receiver/activity creation, exact process deaths, Java/native
fatal events, Activity Manager events, and bridge start ordering. Do not assume the
bridge caused an earlier delivery failure.

### F. V59 no-key stock gate fails

Stop the alternate-route test. V59 changes recovery only, so compare the complete flash
and baseline procedure before expanding code scope. Preserve the first failure; do not
retry it away.

## V60 boundary, if a build is actually required

Start from the exact V59 ZIP and verify:

```text
CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB
```

Default scope remains recovery-only. Preserve these invariants unless physical evidence
directly disproves them:

- unchanged normal-stock boot path;
- no Rockbox HOME manifest registration;
- no stock process kill loop;
- no package force-stop/disable/clear;
- no preferred-HOME mutation;
- no forged boot-completion property;
- no brightness or display-sysfs masking;
- output-validated route delivery;
- same-snapshot target proof;
- full boot ID;
- bounded bridge and diagnostic windows;
- sleep-aware guard;
- complete input, Activity Manager, power, display, process, storage, dmesg, memory,
  marker, copy, and completion evidence.

Before building:

1. write the physical evidence summary;
2. write the exact failure mechanism and proposed delta;
3. state what remains byte-identical;
4. update this handoff or create the V60 handoff;
5. then implement and validate proportionally to risk.

## Repository and documentation

Current committed handoff/build commit:

```text
3bca4b2 Build and validate V59 boot completion bridge
```

Primary existing documents:

```text
00_project_docs/Y2_SESSION_HANDOFF_20260717_V59.md
00_project_docs/Y2_V58_PHYSICAL_POWER_GATE_AND_V59_PLAN.md
Progress logs/v58-physical-rockbox-pass-sleep-wake-failure/evidence-summary.md
Progress logs/v59-offline-validation/v59-reproducibility.md
Progress logs/v59-offline-validation/v59-structural-validation.md
Progress logs/v59-offline-validation/v59-generic-firmware-validation.md
```

The workspace contains pre-existing unrelated modified/untracked files and a dirty
Rockbox submodule. Preserve them. Stage and commit only the post-V59 debrief, scoped
implementation, validation reports, and pointer updates belonging to the next result.

Large firmware artifacts remain intentionally ignored by git.
