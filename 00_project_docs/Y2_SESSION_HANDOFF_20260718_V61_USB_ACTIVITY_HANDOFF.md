# Y2 Session Handoff: V61 USB Activity Handoff

Date: 2026-07-18 Australia/Sydney

## V60 Physical Result

V60 passed stock, Rockbox boot/return, sleep/wake, three-second power menu, and centre
wake. Centre wake was visibly delayed by about four seconds. V60 failed USB because its
steady foreground guard displaced SystemUI `UsbStorageActivity` after roughly one
second.

The apparent Rockbox crash during startup was the deliberate Android boot-completion
bridge, not a process failure. The same Rockbox process resumed after stock HOME
completed the Android boot gate.

Evidence:

```text
Progress logs/v60-physical-usb-screen-displaced-centre-wake-delay/evidence-summary.md
files=55
bytes=51942147
source_to_copy_sha256_matches=55
mismatches=0
```

## V61 Artifact

```text
12_build_outputs/y2-v61-usb-activity-handoff.zip
Size 363,891,894 bytes
SHA-256 226F8CBAA1D0999502E4EA78B096350F34F50F343AB8A6A5A5B66DE57848C9BA

recovery.img
Size 5,797,888 bytes
SHA-256 2009CC9518FA3574F2F55BDBC4F3565A6687EF77AA4312EB224E9520C731FA0B
```

Build assurance:

```text
base V60 ZIP SHA-256 004EFAEF8A2774422A30751E193776A09AAD45E89EBF5AC51B06AA2618E208B2
three identical complete V61 rebuilds
structural/generic validation 20/20 PASS
generic Y2 package shape PASS
official comparison reference complete
SP Flash configuration PASS
all images fit their scatter partitions
```

## Exact V61 Delta

V61 starts from exact V60. Only `recovery.img` changes. Inside recovery, only:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Only `sbin/y2v40routeguard.sh` receives a behavior change. When the Rockbox route is
active, it now preserves focused:

```text
com.android.systemui/.usb.UsbStorageActivity
```

while the kernel USB state is `CONNECTED` or `CONFIGURED`. Once that condition ends,
normal V60 Rockbox return enforcement resumes.

Intentional non-changes:

- no LK, boot, system, APK, native payload, or recovery-kernel change;
- no recovery init/environment or USB-launcher change;
- no process kill, package force-stop/disable/clear, or boot-property forgery;
- V60 boot-completion bridge retained;
- V60 sleep-aware foreground guard retained.

## Physical Test

Use only complete-package manual **Download Only**. Never use **Format All**, the
automatic updater, or individual partition selections.

1. Restore/pass official stock first.
2. Flash the complete V61 ZIP.
3. Pass no-key V61 stock and one sleep/wake check.
4. Fully power off and cold-boot while holding Volume Down.
5. Let the boot-completion bridge finish without input; require stable Rockbox.
6. Confirm one normal short-power sleep/wake cycle.
7. Connect USB while Rockbox is awake.
8. Require the USB-storage screen to remain visible for at least ten seconds.
9. Enable USB storage exactly once.
10. Record every Windows volume that appears; do not copy a theme in this build.
11. Safely eject the Windows volumes, then turn USB storage off on the Y2.
12. Require storage remount and automatic Rockbox return.
13. Confirm one post-USB sleep/wake cycle.
14. Stop at the first failure; do not repeat a failed USB cycle.
15. Power off and return the SD to the PC for evidence preservation.

Preserve `Y2_V61_DEBUG`, root `y2_v61_*_latest.txt`, and current
`y2_rockbox_*_marker.txt`/`snapshot.txt` files before any retry.
