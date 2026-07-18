# Y2 Session Handoff: V60 Rockbox USB Gate

Date: 2026-07-18 Australia/Sydney

## Resume here

V59 is a physical pass for the previous boundary. The operator reported:

```text
stock loaded no issues
official-stock baseline cleared
Volume Down loaded Rockbox
stock media scan popup appeared
storage has changed popup appeared
Rockbox loaded safely
sleep/wake is working
three-second power menu works
SD returned to PC as D:
```

The V59 SD evidence was preserved before analysis:

```text
Progress logs/v59-physical-rockbox-pass-sleep-wake-pass-stock-popups/sd-capture-20260718/
files=53
bytes=18797301
source_to_copy_sha256_matches=53
mismatches=0
```

The SD was safely ejected after verification and `D:` was confirmed absent.

Debrief:

```text
Progress logs/v59-physical-rockbox-pass-sleep-wake-pass-stock-popups/evidence-summary.md
```

## V59 finding

Current V59 session:

```text
Y2_V59_DEBUG/20220101-000129-rockbox-route-fa41493b-9045-4e0f-8531-f07016a66eff-111/
boot_id=fa41493b-9045-4e0f-8531-f07016a66eff
route=rockbox
```

The bridge succeeded without explicit stock-HOME fallback:

```text
bridge=boot-completed result=success
natural_wait=0
natural_reclaim_observed=0
fallback_used=0
fallback_wait=0
action=return-target
```

Rockbox was already foreground after Android boot completion:

```text
bridge=target-already-foreground-after-boot-completed action=no-extra-start
bridge=target-return-proof result=1 probes=0 boot_completed=1
```

Power gate fixed relative to V58:

```text
sys.boot_completed=1
dev.bootcomplete=1
service.bootanim.exit=1
mBootCompleted=true
```

Sleep is now a real Android sleep transition:

```text
mWakefulness=Asleep
mBootCompleted=true
mSystemReady=true
mScreenOn=false
lcd_brightness=0
```

The stock media/storage popups correlate with normal preserved stock media/storage
services and toast/dialog activity. They are not evidence of Rockbox process death,
uncontrolled stock takeover, or boot-bridge failure.

## V60 artifact

```text
12_build_outputs/y2-v60-rockbox-usb-gate.zip
Size 363,891,534 bytes
SHA-256 004EFAEF8A2774422A30751E193776A09AAD45E89EBF5AC51B06AA2618E208B2

recovery.img
Size 5,795,840 bytes
SHA-256 B335993CD1E49F4EA782B1F3B17966ADE3BFEE2B441A9BA95F954261BE01E8CB
```

Build assurance:

```text
base V59 ZIP SHA-256 CA5CB4B1D1CAE074E0353A791E92508C7B1B2F80C426C1E6269160FA04A5DDDB
three identical complete V60 rebuilds
structural/generic validation 18/18 PASS
generic Y2 package shape PASS
official comparison reference complete
SP Flash configuration PASS
all images fit their scatter partitions
```

Validation reports:

```text
Progress logs/v60-offline-validation/v60-reproducibility.txt
Progress logs/v60-offline-validation/v60-structural-validation.md
Progress logs/v60-offline-validation/v60-generic-firmware-validation.md
Progress logs/v60-offline-validation/final-validation-console.txt
```

## Exact V60 delta

V60 starts from exact V59. Only `recovery.img` changes. Inside recovery, only these
three scripts change:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

The change is identity/debug namespace only:

```text
y2-v59-boot-completion-bridge -> y2-v60-rockbox-usb-gate
Y2_V59_DEBUG -> Y2_V60_DEBUG
y2_v59_* root latest markers -> y2_v60_* root latest markers
```

Intentional non-changes:

- no LK change;
- no boot image change;
- no system image change;
- no APK or native payload change;
- no recovery kernel change;
- no recovery init/environment change;
- no USB guard change;
- no stock-process kill;
- no package force-stop, disable, clear, or preferred-HOME mutation;
- no forged boot-completion property;
- V59 bounded boot-completion bridge behavior retained;
- V59 sleep-aware foreground guard retained.

## Next physical gate

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

1. Restore/pass the complete official-stock package first.
2. Boot official stock with no held key and confirm the controlled stock baseline.
3. Fully power off and reinstall the SD.
4. Flash the complete V60 ZIP through the proven full-package Download Only workflow.
5. Boot V60 with no held key and pass the stock gate.
6. Fully power off, disconnect USB, then cold boot while continuously holding Volume
   Down from power application.
7. Wait without pressing anything until Rockbox is returned and stable.
8. Confirm one short power sleep/wake cycle still works.
9. Run exactly one Rockbox USB export/return cycle.
10. Do not repeat a failed USB cycle. Stop at first failure.
11. Power off, return the SD to the PC, and preserve `Y2_V60_DEBUG`, `y2_v60_*`, and
    current `y2_rockbox_*` root files before any retry.

## What to report

Report in this order:

```text
V60 no-key stock gate pass/failure:
Volume Down first visible screen:
did Rockbox return after bridge:
did media/storage popup appear:
one sleep/wake pre-USB result:
USB export request method:
Windows drive(s) that appeared:
Y2 visible state during USB export:
USB return/unplug method:
did Rockbox return after USB:
sleep/wake after USB, if attempted:
popup/crash/black screen/haptic/logo loop:
final power state:
SD location in PC:
```

## Evidence preservation after V60

If the SD is in the PC:

1. Enumerate removable volumes; do not assume the drive letter.
2. Copy complete `Y2_V60_DEBUG/`.
3. Copy root `y2_v60_*_latest.txt`.
4. Copy root `y2_rockbox_*_marker.txt` and `y2_rockbox_*_snapshot.txt`.
5. Record source/destination paths, file count, total bytes, and per-file SHA-256.
6. Verify every copied file against the SD original.
7. Safely eject the removable volume.
8. Analyze only the verified workspace copy.

Do not delete, rename, repair, format, or write new diagnostic files onto the SD.
