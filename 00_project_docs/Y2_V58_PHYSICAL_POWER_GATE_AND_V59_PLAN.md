# Y2 V58 Physical Power Gate and V59 Plan

Date: 2026-07-17 (Australia/Sydney)

Status: V58 physical Rockbox route passed; V59 recovery-only correction reproduced,
validated 41/41, and ready for the controlled physical gate

## Resume point

V58 normal no-key stock boot passed. The disconnected Volume Down route then launched
Rockbox successfully, remained usable, and allowed the operator to select the SNAZZ3
theme. Sleep/wake failed, after which the device was powered off and the SD returned
to the PC.

The complete V58 evidence has been preserved and hash-verified:

```text
Progress logs/v58-physical-rockbox-pass-sleep-wake-failure/

files=48
bytes=11948973
SHA-256 matches=48/48
mismatches=0
```

The removable `D:` / `SD_CARD` was safely ejected and confirmed absent. It is safe for
the operator to remove it and perform the official-stock baseline reset.

Detailed debrief:

`Progress logs/v58-physical-rockbox-pass-sleep-wake-failure/evidence-summary.md`

## Decisive finding

V58 fixed the V57 foreground race but killed the stock HOME process before HOME could
report idle. Activity Manager remained in the booting state for the complete capture:

```text
User #0: mState=BOOTING
mBooting=true
sys.boot_completed=<empty>
```

All six short-power requests reached `goToSleepNoUpdateLocked()`, but power state
remained:

```text
mWakefulness=Awake
mScreenOn=true
mBootCompleted=false
```

This is the exact Android 4.4 sleep gate. There was no persistent Rockbox wake lock and
no Rockbox crash.

## V59 design

Working build name:

`y2-v59-boot-completion-bridge`

Base:

```text
12_build_outputs/y2-v58-inline-focus-takeover.zip
SHA-256 E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662
```

Planned complete-package delta:

```text
recovery.img only
```

Planned recovery CPIO delta:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Behavioral changes:

- retain V58's validated early route, exact target proof, and target reassert;
- replace every exact-stock kill with evidence-only process preservation;
- add a dedicated boot-completion bridge log keyed by full boot ID and route;
- preserve the initially launched stock HOME so it can perform its normal one-time
  Splash/Main handoff;
- when HOME reclaims focus before boot completion, hold the bridge rather than
  immediately fighting it;
- reassert the selected Rockbox target as soon as `sys.boot_completed=1`;
- if no natural reclaim completes boot, explicitly start the exact stock HOME intent
  once as a bounded fallback, then wait for completion and return Rockbox;
- if boot completion still times out, return Rockbox without killing or mutating
  package state and record the fail-safe outcome;
- after boot completion, reassert Rockbox only while PowerManager reports the device
  awake/screen-on; never reassert during sleep;
- reduce steady-state guard log churn while retaining transition-level detail;
- copy bridge evidence into the route and early removable-SD captures.

## V59 physical objective

The next Volume Down test must answer four things in one controlled run:

1. Does Rockbox still launch and remain functional?
2. Does `sys.boot_completed` reach `1`, and how long is any stock bridge visible?
3. Does one short power press now turn the display off?
4. Does the next short power press wake directly back to the existing Rockbox session?

No USB test is required until these four gates pass. Preserve the SD evidence after the
first failure or after completing three sleep/wake cycles.

## Safety invariants

- Complete ZIP, manual SP Flash Tool **Download Only**.
- Never use **Format All**.
- No individual-partition selection.
- Normal no-key stock boot remains on the unchanged normal boot image.
- No package force-stop, disable, clear-data, preferred-HOME mutation, or persistent
  property mutation.
- No display brightness/sysfs workaround.
- Exact V58 base hash is verified before composition.
- Final package, recovery image, embedded scripts, partition size, ZIP CRC/member set,
  and reproducibility must all be revalidated before release.
