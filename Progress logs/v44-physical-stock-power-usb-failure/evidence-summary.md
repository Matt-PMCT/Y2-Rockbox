# V44 Clean-Stock Power and USB Failure Evidence

Date: 2026-07-16 (Australia/Sydney)

## Reported physical sequence

1. Official stock was restored and passed short-power sleep/wake, long-power menu,
   configured idle timeout, stock USB enable/disable, and post-USB sleep/wake.
2. V44 was flashed with the manual `Download Only` workflow.
3. The first no-key boot completed normal stock operations and reached the stock root UI.
4. Short-power sleep/wake did not work and the configured idle timeout did not turn the
   display off.
5. A three-second power hold still opened the normal power menu.
6. The stock USB-storage UI could not enable storage.
7. No Rockbox, Settings, FASTBOOT, or Rockbox USB test was run.

## Host observation

With V44 connected, Windows enumerated the Y2 composite device as:

- `USB\VID_0BB4&PID_0C03&MI_00`: USB Mass Storage;
- `USB\VID_0BB4&PID_0C03&MI_01`: WinUSB ADB device; and
- two `Linux File-CD Gadget USB Device` disks with zero partitions/no media.

The second interface was running, but the current non-elevated Windows session was not
permitted to open the WinUSB path. No driver was changed.

## SD-card capture

The current collector reused/overwrote session `20220101-002557-1149` under
`Y2_V35_DEBUG`. Its key files differ from every archived copy, while the other card
session (`20220101-000006-1461`) remains byte-identical to the archived V35 capture.

Preserved path:

```text
Progress logs/v44-physical-stock-power-usb-failure/
  sd-card-Y2_V35_DEBUG/20220101-002557-1149/
```

The snapshot confirms:

- normal `boot.img` stock-route interpretation;
- `com.innioasis.y2` running as the system UID;
- `screen_off_timeout=30000`;
- `ro.adb.secure=0`, root ADB enabled, and `adbd` running;
- `sys.usb.config=mass_storage,adb` and matching `sys.usb.state`; and
- both internal and external storage mounted during the boot snapshot.

The collector snapshot ends near 20 seconds of uptime, before the later physical power
and USB actions. Its boot-time wake locks also occur in an earlier power-working V35
capture, so they are not assigned as the V44 root cause.

## Decision

V44 failed Gate A and is rejected. Because official stock passed immediately before
V44, stale V42/V43 runtime state is no longer a sufficient explanation. The first V42
stock gate physically passed, while V44's first clean stock gate inherited V43's
`system.img` and failed before an alternate route ran. The leading regression boundary
is therefore the V43 system image, not the V44 route-guard script.
