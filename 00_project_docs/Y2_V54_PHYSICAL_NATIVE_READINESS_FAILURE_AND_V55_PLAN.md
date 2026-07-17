# Y2 V54 Physical Native-Readiness Failure and V55 Plan

Date: 2026-07-17 (Australia/Sydney)

## V54 result

V54 passed the complete no-button stock gate. Its first post-flash stock boot was slow,
but the retained boot profile shows Package Manager work through about 21.5 seconds and
boot animation completion around 63.2 seconds.

The first allowed Volume Down test did not launch Rockbox. It reached the stock root UI,
skipped the language-selection screen, and displayed the stock storage-change/rescan
popup. Testing stopped and the removable-SD evidence was preserved.

## Physical cause

LK and the selected recovery ramdisk worked. Two independent early sessions record:

```text
y2.firmware.route=rockbox
init.svc.y2v38rbroute=running
init.svc.y2v40routeguard=running
start_trigger=post-fs-data
```

The failure occurred inside V54's early readiness gate. The dispatcher used
`pm path org.rockbox` once per retry. Each early Rockbox log contains ten
`JNI_CreateJavaVM failed` events while Android's Package Manager and system services
were starting. No route session reached `06-route-dispatch.txt`, and the direct app
marker has no `FirmwareRoute:received route=rockbox` event.

The Rockbox package was present and later started only because its storage receiver saw
media events. Its boot state remained `selected=unset route=unset`, so neither
RockboxActivity nor RockboxService started.

V54's fail-safe guard worked as designed: because Rockbox never became foreground, it
did not kill Innioasis. This explains the stable stock UI and popup.

Evidence:
`Progress logs/v54-physical-volume-down-stock-popup/sd-capture-20260717/`

## V55 correction boundary

V55 will be a recovery-only readiness correction based on the exact V54 package:

- LK, boot image, system image, APK, and all other firmware members remain exact V54;
- only the Rockbox `recovery.img` ramdisk route script changes;
- the recovery kernel, MediaTek ramdisk label, init trigger, V54 foreground guard, and
  V54 early logger remain exact;
- the new route script writes a distinct bounded `Y2_V55_DEBUG` session;
- it avoids `pm` entirely during early boot;
- it waits through native Binder/storage checks until:
  - Package Manager's native `dumpsys package org.rockbox` output exposes
    `org.rockbox/.Y2FirmwareRouteReceiver`;
  - Activity Manager's native service is available; and
  - `/storage/sdcard0` is mounted for Rockbox;
- after the receiver is visible, it polls `/proc/mounts` with shell built-ins instead
  of a one-second sleep because V54 measured only about 450 ms from the primary-storage
  mount event to stock HOME start;
- only then does it issue the fixed route broadcast;
- it records and copies readiness and broadcast results immediately, including a
  fail-safe exit without stock cleanup if readiness is never proven.

This keeps the already passing no-button V54 stock path byte-for-byte unchanged and
changes only the failed Volume Down payload.

## V55 artifact and validation

```text
12_build_outputs/y2-v55-native-readiness-route.zip
Size 363,886,529 bytes
SHA-256 8B9F6CCA32820A4C402FEC990BC69E0CCA81EC4B43F9CB6F0DB5A54A916A555A

recovery.img SHA-256
A2966475846EBCBCD97CAA9CB84CDB7134808D557B809A8F14AC59F8CB61B26C

embedded route script SHA-256
113B41789D88E20C454F2D710E1573D44AB0DAB0E31A890E8120EA78200F236F
```

The final archive reproduced byte-for-byte: the two complete-ZIP hashes matched and all
15 output members were identical. The reproduced artifact passed 20/20 structural and
safety checks plus the generic complete-Y2-package validation.

The exact firmware delta against V54 is `recovery.img` only. Its exact CPIO delta is
`sbin/y2v36route.sh` only. The recovery kernel, static header fields, MediaTek ramdisk
label, init configuration, foreground guard, early logger, USB guard, and every other
CPIO entry are exact V54.

Reports:

```text
Progress logs/v55-offline-validation/v55-reproducibility.md
Progress logs/v55-offline-validation/v55-structural-validation.md
Progress logs/v55-offline-validation/v55-generic-firmware-validation.md
```

## Next physical gate

1. Restore and pass official stock first.
2. Flash only the complete V55 ZIP through the proven manual Download Only workflow.
3. Repeat the complete no-button stock gate even though its boot payload is exact V54.
4. Only after that pass, power off and cold-boot Volume Down once without USB.
5. Any stock UI, popup, loop, or Rockbox instability is a failure; do not retry.
6. Preserve both `Y2_V55_DEBUG` and the inherited `Y2_V54_DEBUG` early/guard evidence.
7. Defer Rockbox USB, sleep/wake, Settings, and FASTBOOT.
