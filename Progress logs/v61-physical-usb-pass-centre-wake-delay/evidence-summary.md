# Y2 V61 Physical Evidence Summary

Date: 2026-07-18 Australia/Sydney

## Result

V61 passed its primary USB activity handoff gate.

- No-button stock boot passed.
- Volume Down Rockbox boot and automatic post-bridge return passed.
- Normal Rockbox sleep/wake passed.
- The three-second power menu passed.
- Centre press woke the display, but visible wake remained delayed by about three
  seconds.
- SystemUI USB storage remained foregrounded.
- Windows exposed both storage volumes as `D:` and `G:`.
- Turning USB storage off remounted storage and returned Rockbox.
- A brief stock `MainActivity` appearance after cable disconnect remains for V63.

## Evidence Capture

```text
source=D:\
destination=Progress logs/v61-physical-usb-pass-centre-wake-delay/sd-capture-20260718
files=53
bytes=44,326,437
source_to_copy_sha256_matches=53
mismatches=0
```

The removable `D:` volume was dismounted after capture and became inaccessible.

## Boot Handoff

The visible stock UI during Rockbox startup is the deliberate Android boot-completion
bridge, not a Rockbox crash:

```text
00:02:09.614 stock SplashActivity created by the bounded HOME bridge
00:02:10.024 stock MainActivity restarted
00:02:11.102 existing RockboxActivity resumed
```

No current Rockbox Java crash, fatal signal, ANR, force-stop, or low-memory kill
occurred during this transition.

The upper-right marks are not intended Rockbox battery or menu information. The active
Y2 configuration has `statusbar: off` and `sbs: -`. They are consistent with transient
framebuffer/surface composition residue while the Rockbox surface and Android HOME
surface exchange foreground.

## Centre Wake

The controlled Centre wake remained slow:

```text
00:04:21.501 display entered screen-off state
00:04:22.655 raw KEY_ENTER down
00:04:24.854 display entered screen-on state
raw-key-to-screen-on delay=2.199 seconds
```

This matches the operator's roughly three-second visible result. V65/V66 remain the
diagnostic/correction builds for this issue.

## USB Handoff

V61 corrected the V60 foreground-policy conflict:

```text
00:05:40.945 kernel USB state CONNECTED
00:05:41.129 kernel USB state CONFIGURED
00:05:42.465 UsbStorageActivity start requested
00:05:43.072 UsbStorageActivity displayed
```

The guard repeatedly recorded:

```text
guard=usb-storage-foreground
usb_state=CONFIGURED
action=preserve-usb-activity
```

Both Android storage volumes were shared through UMS:

```text
/storage/sdcard0
/storage/sdcard1
```

Android killed a Rockbox process with reason `unmount media` while storage was exported.
That is an expected storage-dependent process lifecycle event. Rockbox was recreated
cleanly when storage returned.

## Brief Stock Reclaim After USB

After the cable disconnected, the stock storage receiver explicitly launched stock
HOME before Rockbox was reasserted:

```text
00:07:17.920 stock MainActivity start requested by BaseReceiver.toHome()
00:07:18.128 stock MainActivity resumed
00:07:19.201 RockboxActivity return requested
00:07:19.322 RockboxActivity resumed
```

The visible stock interval was about 1.2 seconds. USB functionality passed; eliminating
this visual reclaim belongs to V63 USB return hardening.

## Stock Scanner Activity

The stock launcher/database process remained active during the Rockbox route. Its
initial `refreshDatabase` partial wake lock lasted 253,758 ms. Remounting storage
started additional stock media/database work and produced the observed media-scan and
storage-change pop-ups.

Rockbox and stock are applications within one Android firmware, not two firmware
images running side by side. The stock process is currently preserved because Android
boot, power, storage, and USB services depend on the platform reaching a valid boot
state. V64 remains responsible for suppressing only unnecessary stock launcher/database
work after boot completion.
