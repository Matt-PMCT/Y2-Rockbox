# Y2 V37 Volume Down route — selection passed, init service rejected

Date: 2026-07-15

## Video result

Source video:

```text
Original operator-supplied video (not committed)
SHA-256 ADB18F9B50B9A14915A385894AA75F8E3CECAAB9E4968F7E0FBC875F0FCDEDB7
Duration 30.066667 seconds
```

Frame-by-frame inspection shows one continuous boot:

```text
black -> Innioasis logo/splash animation -> media scan -> stock root UI
```

Unlike V36, there is no black reset, second logo cycle, or fallback reboot. Contact sheets
and one-frame-per-second extracts are under the sibling folder:

```text
Progress logs/v37-physical-volume-down-stock-video/
```

## Live route proof

After USB connection, root ADB showed:

```text
/init.rc: service y2v36rockboxroute /system/bin/sh /sbin/y2v36route.sh rockbox
/init.rc: start y2v36rockboxroute
bootprof.lk_t=2045
sys.boot_completed=1
```

The active root filesystem therefore came from V37 `recovery.img`, not normal `boot.img`.
This proves that Volume Down, the V36/V37 LK map, and the corrected recovery container all
worked. The stock UI was not evidence of a missed key.

The route service was absent from `init.svc.*`, `y2.firmware.route` remained empty, no
Rockbox route session was written, and a manual `start y2v36rockboxroute` was ignored.
The visible `org.rockbox` process began only when USB/storage broadcasts reached its
storage receiver; it was not the fixed route launch.

Captured live files include the active `init.rc`, `factory_init.rc`, route script,
properties/activity state, logcat, and dmesg.

## Root cause

Android 4.4 init's `valid_name` rejects service names longer than 16 characters. V37 had:

| Route | Service name | Length | Result |
| --- | --- | ---: | --- |
| Stock | `y2v36stockroute` | 15 | registered and ran |
| Rockbox | `y2v36rockboxroute` | 17 | rejected |
| Settings | `y2v36settingsroute` | 18 | would be rejected |

AOSP source for the matching legacy init parser checks `strlen(name) > 16` before adding
the service:

```text
https://android.googlesource.com/platform/system/core/+/829dd45fe9556dac5996969c30b90f1be6c47c47/init/parser.c#375
```

V38 shortens the two invalid names while preserving LK-owned route selection.
