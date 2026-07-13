# Y2 V8 Auto-Launch Physical Result

Date: 2026-07-13

## Result

V8 physically passed its main launch goal.

The Y2 booted through the normal startup animation and stock UI, completed its normal file scan, then automatically opened the probe activity. The visible title was:

```text
Y2 V8 Launch / Key / Storage Probe
```

The activity was rotated sideways on the Y2 display, but it was readable and confirmed the probe UI was foregrounded.

## Package Tested

```text
12_build_outputs/y2-probe-system-prototype-rom-v8-autolaunch.zip
```

Expected package behavior:

```text
Stock UI boots normally.
BOOT_COMPLETED starts the probe boot service.
The service writes boot markers at start, 15 seconds, and 60 seconds.
After the 60-second marker, the service starts MainActivity.
```

## Observed Storage

The probe UI reported:

```text
Environment external: /storage/sdcard0

/storage/sdcard0
  exists=true directory=true canRead=true
  canWriteReported=true
  entries=15
    LOST.DIR
    Music
    Podcasts
    Ringtones
```

Windows exposed:

```text
F:\  internal/shared storage
G:\  microSD card
```

`F:\y2_probe_v8_launch_marker.txt` existed and was 2324 bytes.

## Marker Contents

```text
2022-01-01 00:00:10.487 +0000 reason=BOOT_COMPLETED:start package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:00:10.487 +0000 reason=BOOT_COMPLETED:start package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:00:10.487 +0000 reason=BOOT_COMPLETED:start package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:00:10.487 +0000 reason=BOOT_COMPLETED:start package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:00:25.568 +0000 reason=BOOT_COMPLETED:15s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:00:25.568 +0000 reason=BOOT_COMPLETED:15s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:00:25.568 +0000 reason=BOOT_COMPLETED:15s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:00:25.568 +0000 reason=BOOT_COMPLETED:15s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.582 +0000 reason=BOOT_COMPLETED:60s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.582 +0000 reason=BOOT_COMPLETED:60s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.582 +0000 reason=BOOT_COMPLETED:60s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.582 +0000 reason=BOOT_COMPLETED:60s package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.590 +0000 reason=BootLogService:launchActivity package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.590 +0000 reason=BootLogService:launchActivity package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.590 +0000 reason=BootLogService:launchActivity package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.590 +0000 reason=BootLogService:launchActivity package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.878 +0000 reason=MainActivity:onCreate package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.878 +0000 reason=MainActivity:onCreate package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.878 +0000 reason=MainActivity:onCreate package=org.y2rockbox.probe sdk=19 externalState=mounted
2022-01-01 00:01:10.878 +0000 reason=MainActivity:onCreate package=org.y2rockbox.probe sdk=19 externalState=mounted
```

The repeated lines are expected because the marker writer attempts several storage paths that resolve to the same exposed storage root on the Y2.

## Input Finding

Hardware input remains unresolved.

While the probe activity was focused:

- button presses did not visibly update the key log
- wheel scrolling did not visibly update the key log
- the screen could not be scrolled with buttons or touch
- the power/lock button still turned the display off and woke it

This means V8 proves launch and storage, but not Rockbox-ready input handling.

## Interpretation

V8 is a major project breakthrough.

Confirmed:

- stock firmware still boots after the prototype flash
- stock `MyLauncher.apk` does not need to be replaced for a system app to launch
- the injected system app receives boot flow
- shared storage is mounted and writable from the probe
- the probe can foreground its own UI after boot

Not confirmed:

- app-level hardware key delivery to a simple third-party/system activity
- wheel event delivery to the probe
- touch or scroll usability in the probe UI

## Next Step

Build a V9 input-capture probe before flashing Rockbox.

V9 should:

- keep input results visible near the top of the screen
- write input results to storage so scrolling is not required
- test `dispatchKeyEvent`, `onKeyDown`, `onKeyUp`, media-button broadcasts, focus/window flags, and motion/generic-motion callbacks
- avoid `/proc/tpd_keys_enable`
- preserve stock `MyLauncher.apk`
- continue changing only `system.img`
