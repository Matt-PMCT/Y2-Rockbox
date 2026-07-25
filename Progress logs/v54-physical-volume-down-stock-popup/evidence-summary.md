# V54 Physical Evidence Summary

Date: 2026-07-17 (Australia/Sydney)

## Physical result

- The complete V54 no-button stock gate passed.
- The first post-flash stock boot felt slow, but it reached the stock root UI and all
  requested baseline checks passed.
- A full power-off followed by Volume Down selected the Rockbox ramdisk path, but
  Rockbox never became visible.
- The boot reached stock without the language-selection screen and displayed the
  Innioasis `storage has changed` rescan popup.
- Testing stopped and the removable SD was moved to the PC as drive D:.

## Preserved evidence

The SD source was copied read-only to:

`Progress logs/v54-physical-volume-down-stock-popup/sd-capture-20260717/`

The preserved set contains:

- 89 files under `Y2_V54_DEBUG`;
- five direct V54 marker/snapshot files;
- 94 files and 20,814,250 bytes in total.

Every copied file was compared with its D: source by SHA-256:

```text
Compared   94
Matching   94
Mismatches 0
```

## Decisive findings

Two early Rockbox-route sessions were captured:

```text
20220101-011255-rockbox-early-noid-113
20220101-011345-rockbox-early-noid-110
```

Both prove that LK/recovery ramdisk selection worked:

- `y2.firmware.route=rockbox`;
- `y2v38rbroute`, `y2v40routeguard`, and `y2v54earlydiag` started at
  `post-fs-data`;
- the first starts were at approximately 4.70 and 4.56 seconds of kernel uptime.

Neither session contains a completed route-dispatch record. The direct application
marker contains no `FirmwareRoute:received route=rockbox` event. It instead shows the
Rockbox package process starting later only for `Y2StorageReceiver`, with application
state still `selected=unset route=unset`.

Each early log contains ten `JNI_CreateJavaVM failed` events at the cadence of the
V54 `pm path org.rockbox` readiness loop. The package itself was successfully scanned,
but the early Java `pm` client could not initialize while Android services were still
starting. V54 therefore never reached its broadcast before the physical test stopped.

The foreground guard behaved safely. It logged only its start state, never observed
Rockbox foreground, and never killed the stock process. The visible stock UI and storage
popup are the expected fail-safe result of an undelivered route, not a Rockbox crash.

## Slow stock boot

The first post-flash stock capture records Package Manager scanning through about
21.5 seconds and `BOOT_Animation:END` at about 63.2 seconds. A later stock route session
began around 18.8 seconds and dispatched at 21.2 seconds. The long first boot is
consistent with the fresh-flash package/Dalvik preparation captured in the logs.
