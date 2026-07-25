# Y2 V36 physical no-key route — pass

Date: 2026-07-15

## Observed result

- The Y2 cold-booted with no button held and displayed the stock root menu.
- After boot completed, enabling USB storage exposed both internal storage and the SD card to Windows.
- ADB serial `0123456789ABCDEF` was online in state `device`.
- Both mounted volumes contained `y2_v36_stock_boot_marker.txt` and session `20220101-000007-stock-1485` under `Y2_V36_DEBUG`.

## Diagnostic result

- `route=stock`
- `selection_owner=LK keypad matrix plus selected boot ramdisk`
- `android_button_detection=disabled`
- `sys.boot_completed=1`
- `sys.usb.config=mass_storage,adb`
- The stock firmware activity stack was active.
- The explicit `org.rockbox.y2.FIRMWARE_ROUTE` broadcast completed with `result=0`.
- The ADB, internal-storage, and SD-card copies of all 11 session files are byte-identical by SHA-256.

This passes V36 physical Test 1. The next isolated test is a cold boot while holding Volume Down, which should route through `recovery.img` to Rockbox.
