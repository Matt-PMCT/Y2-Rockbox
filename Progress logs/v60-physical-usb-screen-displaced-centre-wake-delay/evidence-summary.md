# V60 Physical Evidence Summary

Date: 2026-07-18 Australia/Sydney

## Result

V60 passed the no-key stock route, Volume Down Rockbox route, Android boot completion,
ordinary sleep/wake, three-second power menu, and centre-button wake. It failed the USB
gate because the steady Rockbox foreground guard displaced the legitimate SystemUI USB
storage activity after roughly one second.

The centre button wakes the screen, but the visible response is too slow. The operator
reported about four seconds. Captured raw events show repeated centre `KEY_ENTER` input
approximately 2.2 to 2.6 seconds before Android logged `Waking up from sleep`, confirming
that the latency is systematic and not a missed press.

## Preserved Evidence

```text
Source: D:\ (SD_CARD, FAT32, removable)
Destination:
Progress logs/v60-physical-usb-screen-displaced-centre-wake-delay/sd-capture-20260718/
Evidence files: 55
Evidence bytes: 51,942,147
SHA-256 matches: 55
SHA-256 mismatches: 0
```

The card was detached after verification and `D:\` became inaccessible before the
safe-removal confirmation page was displayed.

Current V60 session:

```text
Y2_V60_DEBUG/20220101-000314-rockbox-route-8333b50e-294b-449e-90f5-12ba26cdd3b5-111/
boot_id=8333b50e-294b-449e-90f5-12ba26cdd3b5
route=rockbox
```

## Boot Finding

The apparent Rockbox crash during loading was not a crash. No Rockbox process death,
fatal signal, Java crash, ANR, force-stop, or low-memory kill appears in the capture.

Rockbox first gained foreground, then the preserved stock HOME task reclaimed foreground
long enough to complete Android boot:

```text
bridge=natural-home-reclaim-observed waited_seconds=4
bridge=boot-completed result=success
natural_wait=5
natural_reclaim_observed=1
fallback_used=0
action=return-target
bridge=target-return-proof result=1 probes=0 boot_completed=1
```

The same Rockbox process resumed after the bridge. The upper-right artifact and brief
stock root view correlate with this deliberate HOME-idle transition.

## USB Finding

The USB launcher worked. On both attempts, SystemUI successfully started:

```text
com.android.systemui/.usb.UsbStorageActivity
```

The V60 steady guard then sampled that activity as the resumed/focused screen and
immediately executed:

```text
guard=target-lost-foreground
action=request-target
reason=steady-guard-awake-focus-loss
```

This brought the existing Rockbox task to the front. The failure is therefore a guard
policy conflict, not a missing USB activity, cable-detection failure, or Rockbox crash.

## Battery and Process Finding

Rockbox and the stock Innioasis UI are Android applications inside one Android firmware;
they are not two complete firmware images executing side by side. V60 deliberately
preserves the stock process because its HOME-idle transition is currently required for
real Android boot completion.

The stock process is not harmless during early runtime. In this capture it performed
theme checks and a complete media database scan. Its partial wake locks lasted:

```text
com.innioasis.y1:checkThemeDirExist = 110,294 ms
com.innioasis.y1:refreshDatabase   = 349,928 ms
```

This justifies a later route-specific quiescence and battery gate. It must disable or
suppress only unnecessary stock UI/database work after boot completion, while retaining
Android SystemUI, storage, Bluetooth, Wi-Fi, audio, power, and other platform services.
Whole-package force-stop/disable is rejected because earlier builds proved that it can
break boot completion, sleep/wake, USB return, and later stock boots.

## V61 Response

V61 keeps V60 exact except `recovery.img`. Its steady Rockbox guard preserves focused
`UsbStorageActivity` while `/sys/class/android_usb/android0/state` reports `CONNECTED`
or `CONFIGURED`. Normal sleep holding and Rockbox return enforcement remain unchanged.
