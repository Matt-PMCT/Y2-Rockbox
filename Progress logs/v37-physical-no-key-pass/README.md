# Y2 V37 physical no-key route — pass

Date: 2026-07-15

## Observed result

- The full V37 package was flashed using the same updater workflow as V36.
- The first no-key boot showed the regular Innioasis logo and splash sequence, a brief
  black screen, the stock media-scan popup, and the language-selection screen.
- The stock Y2 root menu loaded successfully.
- USB storage exposed both internal storage and the SD card.
- Root ADB serial `0123456789ABCDEF` was online in state `device`.

The longer first boot and language screen followed the full-package flash. They did not
prevent the stock route from completing.

## Route evidence

The current diagnostic session was `20220101-000006-stock-1492` and reported:

```text
route=stock
selection_owner=LK keypad matrix plus selected boot ramdisk
android_button_detection=disabled
ro.bootmode=unknown
ro.factorytest=0
sys.boot_completed=1
sys.usb.config=mass_storage,adb
```

Both mounted volumes contained `y2_v36_stock_boot_marker.txt`. V37 intentionally retains
V36 marker names because the Android route payload is unchanged. The ADB, internal, and
SD copies of all 11 diagnostic files are byte-identical by SHA-256.

## Live partition verification

Read-only root ADB hashing of the complete 16 MiB slots matched the expected padded V37
images exactly:

```text
recovery live/expected MD5 = b6392e8cd5e76ce77cdb34af98a33583
boot live/expected MD5     = af427d4c0ec0ba038666ed0f15c81a33
```

This proves the corrected V37 `recovery.img` is live on the device. V37 physical Test 1
passes. The next isolated test is a cold boot while holding Volume Down.
