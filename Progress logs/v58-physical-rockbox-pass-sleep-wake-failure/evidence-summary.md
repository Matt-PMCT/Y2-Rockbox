# V58 Physical Debrief: Rockbox Pass, Android Boot-Completion Power Gate

Date: 2026-07-17 (Australia/Sydney)

## Result

V58 is the first physical build in this sequence to keep Rockbox foreground long
enough for normal interaction. The operator navigated Rockbox and changed the theme
to SNAZZ3. Normal no-key stock boot also passed.

Short-power sleep and wake did not work. This was not a Rockbox crash, input failure,
display-driver failure, or persistent wake-lock fault. V58 prevented Android from
finishing boot by killing the stock HOME process before its HOME activity reported
idle. Android 4.4 consequently rejected every sleep request while keeping the display
on.

## Evidence preservation

The removable SD evidence was copied to:

`Progress logs/v58-physical-rockbox-pass-sleep-wake-failure/sd-capture-20260717/`

Integrity audit:

```text
files=48
bytes=11948973
source_to_copy_sha256_matches=48
mismatches=0
```

Four current root marker/snapshot files were also preserved and hashed. The expected
FAT32 `D:` / `SD_CARD` volume was then safely ejected through the Windows shell and
`D:` was confirmed absent.

## What passed

- The selected route was `rockbox`.
- The validated early broadcast completed on the first attempted dispatch path after
  native receiver readiness.
- V58 proved `org.rockbox/.RockboxActivity` simultaneously resumed and focused.
- The route-side inline takeover acted before the stock launcher could reclaim focus.
- Rockbox was reported displayed.
- Rockbox attached its 480x360 framebuffer.
- Native main began and reached the 20-second healthy checkpoint.
- Rockbox remained the resumed/focused activity throughout the captured interaction
  window.
- There is no Rockbox Java exception, native fatal signal, ANR, low-memory kill, or
  spontaneous process death in the captured route window.
- Physical navigation and the operator's SNAZZ3 theme selection establish a stronger
  functional pass than a static splash-screen observation.

## Exact takeover chronology

```text
00:04:01.969  Android starts stock HOME SplashActivity
00:04:02.000  stock HOME process PID 1175 starts
uptime 15.29  route proves Rockbox resumed/focused/current
uptime 15.42  route identifies exact stock process PID 1175
uptime 15.45  route kills PID 1175 successfully
00:04:02.766  Activity Manager records stock process death
00:04:04.619  Activity Manager reports RockboxActivity displayed
```

Two later `com.innioasis.y2` processes were launched only for the stock SD receiver.
The V58 guard killed both:

```text
PID 1455  started 00:04:03.635, killed/died 00:04:05.116
PID 1800  started 00:04:06.552, killed/died 00:04:07.437
```

The initial HOME activity remained in Activity Manager history with `app=null`.
Repeated final snapshots still showed:

```text
User #0: mState=BOOTING
mBooting=true
sys.boot_completed=<empty>
```

## Exact sleep failure

The live input trace contains five early short power presses and one later short power
press before the long-power shutdown. All six reached Window Manager and
PowerManagerService:

```text
interceptKeyTq keycode=26 ... screenIsOn=true ... isWakeKey=true
goToSleepNoUpdateLocked: eventTime=... reason=0
```

There is no corresponding:

```text
Going to sleep by user request
mWakefulness=Asleep
mScreenOn=false
```

Every relevant power snapshot instead reports:

```text
mWakefulness=Awake
mSystemReady=true
mDisplayReady=true
mScreenOn=true
mBootCompleted=false
```

Wake locks were commonly empty:

```text
Wake Locks: size=0
mWakeLockSummary=0x0
```

Android 4.4.2's `PowerManagerService.goToSleepNoUpdateLocked()` returns `false` when
`!mBootCompleted`. This exactly matches the V58 state and explains why the entry log
appeared without a sleep transition.

Primary source:

`https://android.googlesource.com/platform/frameworks/base/+/ed108f3d125b0a4cc465057e3514caf781cdea19/services/java/com/android/server/power/PowerManagerService.java`

## Why Rockbox could not complete Android boot

The Android 4.x Activity Manager finishes boot when an activity in its main/HOME stack
reports idle. The same source path clears `mBooting` and calls `finishBooting()`, which
publishes `sys.boot_completed=1`.

V58's Rockbox task was a separate application task above the HOME stack. Its healthy
activity lifecycle therefore did not replace the missing HOME-idle transition. Killing
stock HOME solved the foreground race but removed the event Android needed to enable
normal power transitions.

Primary sources:

`https://android.googlesource.com/platform/frameworks/base/+/ed108f3d125b0a4cc465057e3514caf781cdea19/services/java/com/android/server/am/ActivityStack.java`

`https://android.googlesource.com/platform/frameworks/base/+/ed108f3d125b0a4cc465057e3514caf781cdea19/services/java/com/android/server/am/ActivityManagerService.java`

## V59 correction boundary

V59 must retain the V58 early route and target proof, but must not kill any stock
process. It will:

1. preserve the exact stock HOME process after Rockbox foreground proof;
2. observe the expected one-time stock HOME reclaim without fighting it;
3. allow a bounded HOME-idle/boot-completion bridge;
4. reassert Rockbox immediately after `sys.boot_completed=1`;
5. use an explicit stock-HOME start only as a bounded fallback if the preserved HOME
   never reaches the bridge;
6. never force-stop, disable, clear, or mutate either package;
7. suppress target reassertion while Android is asleep so the guard cannot wake the
   display during the physical sleep/wake test;
8. retain and extend route, guard, boot, Activity Manager, input, power, display,
   process, storage, memory, dmesg, and app-marker diagnostics.

The expected tradeoff is a brief stock HOME appearance during the one-time bridge.
That is preferable to hiding the transition with unproven brightness or display
manipulation. The physical test will measure its duration and determine whether the
bridge can later be shortened safely.
