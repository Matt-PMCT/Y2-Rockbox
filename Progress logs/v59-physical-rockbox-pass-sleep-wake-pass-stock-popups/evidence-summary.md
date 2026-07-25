# V59 Physical Debrief: Rockbox Pass, Sleep/Wake Pass, Stock Popups Observed

Date: 2026-07-18 Australia/Sydney

## Operator Report

V59 stock loaded with no issues and the official-stock baseline cleared. On the
Volume Down route, Rockbox loaded safely. The stock media scan popup appeared and a
storage-changed popup appeared, but Rockbox stayed usable. Sleep/wake is working, and
the three-second power menu works. The SD card was returned to the PC as drive `D:`.

## Evidence Preservation

Source volume:

```text
D:\, label SD_CARD, FAT32, removable
```

Workspace copy:

```text
Progress logs/v59-physical-rockbox-pass-sleep-wake-pass-stock-popups/sd-capture-20260718/
```

Capture integrity:

```text
files=53
bytes=18797301
source_to_copy_sha256_matches=53
mismatches=0
```

The SD was safely ejected through the Windows shell after verification, and `D:` was
confirmed absent.

## Log Chronology

Current session:

```text
Y2_V59_DEBUG/20220101-000129-rockbox-route-fa41493b-9045-4e0f-8531-f07016a66eff-111/
boot_id=fa41493b-9045-4e0f-8531-f07016a66eff
route=rockbox
```

The route guard waited for the current-boot dispatch signal and confirmed it after 15
seconds. Rockbox was proven foreground at `00:01:44`:

```text
event=target-first-foreground
target_component=org.rockbox/.RockboxActivity
```

The boot-completion bridge succeeded without explicit stock-HOME fallback:

```text
bridge=boot-completed result=success
natural_wait=0
natural_reclaim_observed=0
fallback_used=0
fallback_wait=0
action=return-target
```

At bridge completion, Rockbox was already foreground, so no extra target start was
needed:

```text
bridge=target-already-foreground-after-boot-completed action=no-extra-start
bridge=target-return-proof result=1 probes=0 boot_completed=1
```

Android boot completion and the PowerManager gate were corrected relative to V58:

```text
sys.boot_completed=1
dev.bootcomplete=1
service.bootanim.exit=1
mBootCompleted=true
mWakefulness=Awake
mScreenOn=true
```

Sleep is now a real Android sleep transition. Later snapshots show:

```text
mWakefulness=Asleep
mBootCompleted=true
mSystemReady=true
mScreenOn=false
lcd_brightness=0
```

The observed stock popups correlate with normal preserved stock/media/storage activity,
including `MediaScannerService`, `DatabaseRefreshService`, storage mount activity, and
`Toast` surface events. This is not evidence of Rockbox process death or uncontrolled
stock takeover.

## Result

V59 is a physical pass for the previous boundary:

- no-key stock gate passed;
- Volume Down route launched usable Rockbox;
- stock process preservation allowed real Android boot completion;
- Rockbox remained the selected foreground target;
- sleep/wake works;
- three-second power menu works;
- no crash, loop, or persistent stock takeover was reported.

## Next Boundary

Promote V59 behavior to the next controlled gate: one Rockbox USB export/return cycle
with fresh evidence. The next build, if produced, should preserve V59 behavior and use
a new debug namespace so the USB-gate evidence is isolated from the V59 pass.
