# Y2 V36 Volume Down route — recovery reset and stock fallback

Date: 2026-07-15

## Physical result

The held Volume Down test was performed twice. Both attempts produced the same visible sequence:

```text
Innioasis logo -> black reset -> Innioasis logo -> splash -> stock root menu
```

No Rockbox UI appeared. Both completed Android boots produced new V36 `route=stock`
sessions:

- `20220101-000705-stock-1167`
- `20220101-001910-stock-1165`

No `route=rockbox` marker or session was created.

## Monitored repeat

For the second attempt, an ADB watcher was active before the device was disconnected.
ADB did not enumerate during the first logo/reset phase. It first appeared at uptime
`6.98` seconds in the fallback boot with:

```text
ro.bootmode=unknown
ro.factorytest=0
sys.boot_completed=<empty>
sys.usb.config=mass_storage,adb
```

This proves the watcher caught the normal boot before Android completed, not a transient
recovery/Rockbox boot. The recovery route reset before its root ADB daemon or V36 route
collector could start.

No `/proc/last_kmsg`, pstore record, recovery log, APANIC entry, or recovery cache log was
available after fallback.

## Flash verification

Root ADB read-only hashing confirmed the live 16 MiB slots exactly matched the padded V36
images:

- Live recovery slot MD5: `e56c28a83da1c06cd102827f862b4eec`
- Live boot slot MD5: `af427d4c0ec0ba038666ed0f15c81a33`

The failure was therefore not an incomplete or incorrect flash.

## Format finding

The proven stock image formats are:

```text
boot.img inner MTK label     = ROOTFS
recovery.img inner MTK label = RECOVERY
```

V36 built its alternate `recovery.img` from the V33 normal boot container and retained:

```text
inner MTK label = ROOTFS
outer image name = 1780305951
```

Stock recovery instead uses `RECOVERY` and a blank outer image name. The kernel and all
boot addresses are otherwise identical. V37 corrects only this recovery-container
identity while preserving the V36 kernel and compressed Rockbox-route ramdisk payload.

Do not repeat the V36 held Volume Down test. It is superseded by V37.
