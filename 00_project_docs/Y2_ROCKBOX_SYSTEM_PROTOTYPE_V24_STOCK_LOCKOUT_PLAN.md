# Y2 Rockbox System Prototype V24 Stock Lockout Plan

Date: 2026-07-14

V24 responds to the physical V23 result. V23 proved Rockbox still launches, but it also proved the boot router starts too late and misses buttons already held at power-up. The device reached stock UI, language selection, and storage/media scan popups before the Rockbox route could take control.

## V23 Physical Findings

- First captured boot started with `default=ask selected=unset`.
- `Y2BootLaunchService` launched `Y2BootChoiceActivity`, causing the visible three-option boot screen.
- The chooser timed out to stock after 15 seconds.
- Later boots launched `Y2BootKeyCaptureActivity`, but no Android key events were logged for center or menu.
- Every captured decision resolved as `button=no-button action=rockbox`.
- Rockbox itself launched successfully after the route was selected.
- `su` was not available through the V23 app path, and normal `am start` returned exit code 1.
- Storage and UMS broadcasts happened before or around boot routing, allowing stock UI and popups to appear.

## V24 Route Changes

- Normal boot no longer falls back to `Y2BootChoiceActivity`.
- V24 migration forces boot defaults back to:
  - no button: Rockbox
  - MENU: Stock
  - Center: Boot Settings
  - Left/Right/Play: Default
- `Y2BootKeyCaptureActivity` is also registered as a high-priority HOME/default activity, so the Rockbox-owned router can start from launcher resolution instead of only after `BOOT_COMPLETED`.
- Boot capture timeout increases from 2.5 seconds to 6 seconds.
- Boot capture starts a short raw `getevent -lt` probe and logs raw input lines, where available.
- Rockbox routes force-stop and attempt to disable stock package `com.innioasis.y2`.
- Stock routes re-enable and launch stock package `com.innioasis.y2/com.innioasis.y1.activity.SplashActivity`.

## Expected V24 Marker

Marker file:

```text
y2_rockbox_v24_stock_lockout_marker.txt
```

Useful lines to check:

```text
Y2BootLaunchService:launched Y2BootKeyCaptureActivity mode=forced-router-no-chooser
BootKey:onCreate mode=quiet-android-level-capture timeoutMs=6000
RawInput:start label=normal-getevent
RawInput:start label=root-getevent
RawInput:line ...
RawInput:detected button=...
BootKey:onKeyDown keyCode=...
BootKey:applyAction reason=...
SystemControl:suppressStockForRockbox begin
SystemControl:root-pm-disable-stock ...
SystemControl:normal-pm-disable-stock ...
SystemControl:enableStockForStockRoute begin
```

## Flash Test Checklist

1. No buttons held at power-up:
   - Expected: Rockbox route.
   - Must not show the old three-option Y2 boot chooser.
   - Record whether stock language selection, media scan, or storage-rescan popups still appear.

2. Center held before and during power-up/restart:
   - Expected: Boot Settings.
   - Marker should show either `BootKey:onKeyDown` or `RawInput:detected button=center`.

3. MENU held before and during power-up/restart:
   - Expected: Stock route.
   - Marker should show either `BootKey:onKeyDown` or `RawInput:detected button=menu`.
   - Stock package should be re-enabled if V24 previously disabled it on a Rockbox route.

4. If any route is wrong:
   - Plug USB in.
   - Copy both marker files from storage root and `Android/data/org.rockbox/files`.
   - Check whether the wrong route was caused by no key event, raw key event mismatch, or stock package control failure.
