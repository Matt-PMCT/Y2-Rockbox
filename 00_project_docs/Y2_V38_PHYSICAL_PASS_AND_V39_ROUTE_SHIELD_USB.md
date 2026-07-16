# Y2 V38 Physical Pass and V39 Route Shield/USB Build

Date: 2026-07-16

## V38 physical result

V38 physically passed the fixed Volume Down route:

```text
Volume Down -> LK RECOVERY_BOOT -> recovery.img -> y2v38rbroute -> Rockbox
```

The remaining visible boot path was not a route failure. The Innioasis HOME task had
already started before the V38 handoff at `sys.boot_completed=1`, so its splash, media
scan, and root UI were briefly visible underneath Rockbox.

USB evidence also showed two separate behaviors:

1. The lingering stock splash/task later started stock `MainActivity`, bringing the stock
   root menu over Rockbox.
2. When USB storage was enabled, MountService killed Rockbox because Rockbox had runtime
   files open on the exported storage. That stop is required for mass-storage export.

Evidence is preserved under:

```text
Progress logs/v38-physical-volume-down-rockbox-pass-usb-stock-fallback/
```

## V39 design

V39 adds a high-priority `Y2FirmwareHomeActivity` HOME target. It renders only black and
does not read buttons or choose a route. Each already-selected init file publishes one
fixed property during `early-init`:

| Selected init | Property |
| --- | --- |
| normal `boot.img/init.rc` | `y2.firmware.route=stock` |
| factory `boot.img/factory_init.rc` | `y2.firmware.route=settings` |
| recovery `recovery.img/init.rc` | `y2.firmware.route=rockbox` |

The HOME shield accepts only that property. A mismatched Android broadcast is rejected,
so stale shared preferences cannot override LK.

For the Rockbox route, recovery init also starts `y2v39usbguard` after boot completion.
The root guard observes `/sys/class/android_usb/android0/state` and opens
`com.android.systemui/.usb.UsbStorageActivity` on the first `CONNECTED` or `CONFIGURED`
state. This is necessary because the SystemUI activity is not exported to an ordinary
application, while the proven root `init_shell` context can start it.

Rockbox is not relaunched on `UMS_CONNECTED`, `MEDIA_EJECT`, `MEDIA_UNMOUNTED`, or
`MEDIA_SHARED`. It is eligible to return after `MEDIA_MOUNTED`, scanner completion, or
`UMS_DISCONNECTED`.

## Artifact

```text
12_build_outputs/y2-v39-route-shield-usb.zip
SHA-256 2794F5553C321AB42714117360725A14DA3E8202953261A0D9C92126F086FDCF
```

Partition hashes:

```text
boot.img     52C47678DB40576D26E0992F562E8270D3FC88867779C5AD17BCCF5DAA2FDA85
recovery.img 07C1621571918F157666AF15BCF90BD4BA8145A4118938E7905E39F47668A328
system.img   61848CC0DD38A9D7A4E72891AFBCBF37992C1D954F04FC9029CFB941C907470A
Rockbox APK  D5B596AB522F35D49CB85E9867FB627047C29B9CF487C71C6B78EC0B855833B3
```

Changed from V38: `boot.img`, `recovery.img`, and `system.img` only.

## Offline validation

- V39 structural checks: 29/29 pass.
- Generic Y2 package shape: pass.
- MTK labels: `ROOTFS` boot and `RECOVERY` recovery, preserved.
- Both kernels and all outer boot headers: V38-identical.
- All init service names: within the Android 4.4 16-character limit.
- Sparse system image: valid, no fill chunks.
- Injected APK dump: exact match.
- All 42 native Rockbox libraries: V36-identical.
- Consecutive V39 package builds: byte-identical.

Validation evidence:

```text
Progress logs/v39-offline-validation/
```

## Physical test contract

1. Flash the complete V39 ZIP using the same Download Only workflow as V38. Never use
   Format All.
2. Cold boot while holding Volume Down.
3. The Innioasis boot logo/animation may remain because `logo.bin` and boot animation are
   unchanged. After Android HOME resolution, expect a brief black shield and Rockbox.
4. The stock media scan popup, language screen, and stock root menu must not appear.
5. After Rockbox is stable, connect USB once.
6. Expect the SystemUI USB storage screen on that first connection. The stock root menu
   must not appear.
7. Turn on USB storage and confirm the PC sees the volumes. Rockbox stopping during this
   export is expected.
8. Turn off USB storage or disconnect the cable. After storage remounts, expect Rockbox
   to return without the stock UI.
