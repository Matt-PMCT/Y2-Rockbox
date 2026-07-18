# Y2 V63 Physical Evidence Summary

Date: 2026-07-18 Australia/Sydney

## Result

V63 made measurable progress but did not pass the clean USB-return gate.

- No-button stock boot passed.
- Volume Down selected Rockbox and reached a stable root menu.
- Playback and both volume directions passed with visible Now Playing feedback.
- Normal Rockbox sleep/wake and the three-second power menu passed.
- Centre wake remained conditional and visibly delayed by about three seconds.
- USB storage appeared after about three seconds, stayed open, and exported storage.
- Stock UI still appeared briefly after both a normal physical disconnect and an
  unplug/cancel path.
- The stock media-scan and storage-change dialogs still appeared in the Rockbox route.

No Rockbox crash, fatal signal, ANR, force-stop, or low-memory kill explains the
initial stock interval. The boot evidence shows the preserved stock HOME task
reclaiming foreground while Android completes boot, followed by the same Rockbox
process returning.

## Evidence Preservation

```text
source: D:\
destination: sd-capture-20260718
source files compared: 56
source-to-copy SHA-256 matches: 56
mismatches: 0
capture files including manifest: 57
capture bytes including manifest: 61,855,699
```

Windows safely dismounted `D:` after verification.

## Theme Reset

MacClassic was the expected fallback for this test, not an accidental theme choice.
At first Rockbox startup:

```text
/storage/sdcard0/.rockbox/config.cfg exists=false
OneBit_OLED resources present=false
RockboxService:writing v26 default config
activeWps=/.rockbox/wps/MacClassic.wps
```

The custom scatter does not download the FAT partition, so the evidence does not show
V63 directly overwriting FAT. The controlled process includes a complete official
stock baseline before each custom flash, and the complete custom package also writes
Android `userdata`. The current test procedure therefore cannot preserve a previously
installed theme. A public update flow must preserve both user storage and Android app
state; users must not need the destructive stock-baseline procedure for normal
updates.

## Boot And Popups

The initial stock UI interval is the current Android boot-completion bridge:

```text
00:03:06.040 Rockbox displayed
00:03:09.400 stock MainActivity created
00:03:10.264 stock MainActivity displayed
00:03:11.920 Rockbox resumed
```

The media-scan and storage-change dialogs are normal for the currently preserved
stock launcher/database process. They are not a permanent release decision. V65 is
assigned route-aware launcher/database quiescence after real boot completion.

## USB Interpretation

Rockbox on Y2 is hosted as an Android application. Android MountService, SystemUI, and
the kernel USB gadget own safe unmounting and USB mass storage; this is why the current
flow opens Android's `UsbStorageActivity`. Native Rockbox targets can own their USB
stack directly, but this Y2 port does not yet do so.

The release goal is still a Rockbox-facing experience: Android may provide the storage
service underneath, but stock HOME must not become visible.

The V63 eight-second rapid window began when the USB activity closed. In the normal
test, Rockbox returned and the cable remained connected for at least ten seconds, so
that window had expired before physical disconnect. V64 retains a USB-session latch
until the cable itself disconnects and starts a fresh bounded guard at that event.

## Controls And Wake

Rockbox volume control is accepted. Standard Rockbox Back from Now Playing returns to
the file-browser context, which explains the repeated Back presses. The requested Y2
behavior is a direct root-menu action from the physical Back/Menu control and remains
a pre-release keymap correction.

Centre wake must be device-wide, not Rockbox-only. It remains assigned to a lower-level
Android input/power-policy investigation with a sub-second visible-wake target and no
select-through.
