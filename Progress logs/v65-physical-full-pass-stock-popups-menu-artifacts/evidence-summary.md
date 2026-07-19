# Y2 V65 Physical Result

Date: 2026-07-19 Australia/Sydney

## Verdict

V65 passed its complete physical unplug gate.

The operator confirmed:

- official-stock baseline passed before V65;
- no-button V65 boot reached normal stock;
- cold Volume Down boot reached stable Rockbox without visible stock root UI;
- the stock media-scan and storage popups still appeared during Rockbox startup;
- playback worked from the file browser;
- Volume Up and Volume Down both changed audible volume;
- normal sleep/wake worked;
- the three-second power menu worked;
- USB storage appeared after about three seconds;
- both Windows volumes mounted;
- safe eject and storage disable returned to responsive Rockbox;
- physical unplug after the full USB cycle remained in Rockbox with no visible stock
  root UI;
- unplug-before-enable also returned directly to responsive Rockbox with no visible
  stock root UI; and
- brief upper-menu artifacts appeared after the second USB return.

## Preserved Evidence

The complete removable-SD capture is under:

```text
Progress logs/v65-physical-full-pass-stock-popups-menu-artifacts/sd-capture-20260719/
```

Verification:

```text
files=49
bytes=46522765
byte_count_matches=49/49
sha256_matches=49/49
```

The source SD was safely ejected only after all comparisons passed. Windows then
confirmed `D:` absent.

Current route session:

```text
build=y2-v65-android-unplug-reassert
route=rockbox
boot_id=d7b20bed-07ac-4018-a3f4-b1d43895c3ff
session=20220101-000125-rockbox-route-d7b20bed-07ac-4018-a3f4-b1d43895c3ff-111
```

## Boot and Power

The bridge reached real Android boot completion and retained the existing Rockbox
task:

```text
00:01:42  bridge=boot-completed result=success
            natural_wait=0 fallback_used=0 action=return-target
```

The Activity Manager events show normal Rockbox pause/resume transitions for sleep
and wake. The physical power-menu and audible playback/volume results are operator
observations. The capture contains no matching Rockbox Java fatal exception, ANR,
native fatal signal, force-stop, or low-memory kill.

## USB and Unplug

The route guard recorded two distinct physical cable disconnects:

```text
00:05:51  trigger=cable-disconnected usb_state=DISCONNECTED
00:06:54  trigger=cable-disconnected usb_state=DISCONNECTED
```

The second path briefly lost target foreground and successfully requested the existing
Rockbox activity:

```text
00:06:54  guard=target-lost-foreground power=awake-screen-on
00:06:56  request-target reason=post-usb-fast-focus-loss result=0
```

The operator saw no stock root UI on either path. Rockbox remained responsive, and
sleep/wake still worked after the first full USB cycle. This accepts the V65 Android
unplug reassert plus the retained shell fallback as the new baseline.

## Residual Popup Root Cause

The visible media/storage dialogs are not Rockbox failure. They correlate with the
preserved platform-signed Innioasis process and its exact database scan service.

Initial Rockbox boot:

```text
00:01:44.928  window focus Rockbox -> com.innioasis.y2 overlay
00:01:45.773  DatabaseRefreshService scanLoadingDialog show
00:01:47.250  DatabaseRefreshService scanLoadingDialog show
00:01:56.237  stock overlay exits; focus returns to Rockbox
```

USB storage remount:

```text
00:05:26.347  DatabaseRefreshService scanLoadingDialog show
00:05:26.361  window focus SystemUI USB -> com.innioasis.y2 overlay
00:05:27.961  stock com.innioasis.y2 Toast enqueued
00:05:28.988  DatabaseRefreshService scanLoadingDialog show
00:05:28.991  stock overlay takes focus again
00:05:32.072  stock Toast surface destroyed
```

Android's `MediaScannerService`, MountService, SystemUI, and USB stack remain required.
The unnecessary foreground work is the stock app's
`com.innioasis.y1.service.DatabaseRefreshService` and its dialog, not the platform
media provider.

## V66 Boundary

V66 may cancel and stop only that exact stock database service, only on the Rockbox
route, only after real `sys.boot_completed=1`, and only in bounded windows. It must
preserve the stock process, HOME task, power behavior, SystemUI, Android media
provider, USB, audio, Bluetooth, FM, and storage services.

Package force-stop, whole-process kill, component disable, stock APK modification,
and forged boot completion remain prohibited.

The brief upper-menu artifact is recorded but is not combined with V66. It remains a
separate Rockbox display/framebuffer-clear issue so the route-quiescence safety gate
stays narrow.
