# V64 Physical Debrief: USB Session Latch Passed, Stock Unplug Flash Remained

Date: 2026-07-18 Australia/Sydney

## Result

V64 passed the established stock, Rockbox, playback, volume, power, sleep/wake,
USB-storage, safe-disable, and Rockbox-return gates. It failed the final clean physical
disconnect gate because stock `MainActivity` was visible for about one second before
Rockbox returned.

The V64 cable-session latch worked. The failure is not an expired guard window or a
Rockbox crash. It is an ordering problem: the stock launcher reacts to
`BATTERY_CHANGED` before the recovery shell can observe the later kernel USB-state
transition and run `am start`.

## Evidence Integrity

The complete final SD capture is preserved under:

```text
Progress logs/v64-physical-usb-disconnect-failure/sd-capture-20260718/
files: 161
bytes: 46,211,274
hash and byte-count matches: 161/161
mismatches: 0
```

This includes all six V64 debug sessions and six current root marker/snapshot files.
The FAT32 `D:` / `SD_CARD` volume was safely ejected after verification, and `D:` was
confirmed absent before V65 source or firmware work began.

## Exact USB Chronology

```text
00:11:49       V64 latches the configured USB cable session
00:12:07.209   Android stops Rockbox for expected "unmount media"
00:12:50       USB activity closes; V64 arms its activity-close fast window
00:12:50.513   Rockbox resumes
00:12:52.361   Rockbox is displayed
00:12:58       bounded activity-close window ends; cable remains attached
00:13:15.420   stock process starts/new-intents MainActivity on power change
00:13:15.633   stock MainActivity gains window focus
00:13:15.44    V64 detects kernel cable disconnect and arms a fresh fast window
00:13:16.323   Android reports USB mConnected=false
00:13:16.327   USB_STATE disconnect broadcast
00:13:16.714   shell guard finally executes its Rockbox am-start
00:13:16.846   Rockbox resumes
00:13:16.907   Rockbox regains window focus
```

The physical-disconnect latch therefore behaved exactly as designed, but a shell
`am start` cannot beat the stock app's in-process activity start.

## Root Cause

Decompiled stock launcher logic confirms:

```text
BaseReceiver.onReceive(BATTERY_CHANGED)
  oldPlug=2 -> newPlug=0
  BaseReceiver.toHome()
  context.startActivity(MainActivity)
```

The stock APK uses `android.uid.system` and requires the unavailable private platform
signing key. Rebuilding or replacing it is rejected. Package force-stop, component
disable, and whole-process kill are also rejected because earlier physical builds
proved they can break boot completion, sleep/wake, or later stock-route behavior.

## V65 Boundary

V65 keeps the stock process and V64 fallback guard. It moves only the unplug response
into Rockbox's existing `BatteryMonitor`, which sees the same plugged-to-unplugged
transition without shell startup overhead. It requests the existing single-task
Rockbox activity at 0, 50, 150, and 350 ms, with route/launch checks and a screen-on
guard.

V65 still requires physical proof. Initial boot HOME exposure, stock media/storage
dialogs, and centre-wake latency are separate remaining gates.
