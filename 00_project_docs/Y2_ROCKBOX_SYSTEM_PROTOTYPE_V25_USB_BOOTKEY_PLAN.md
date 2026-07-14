# Y2 Rockbox System Prototype V25 USB Boot-Key Plan

Date: 2026-07-14

V25 responds to the physical V24 result. V24 proved no-button boot reaches Rockbox and avoids the old chooser/media-scan/language-selection path, but it also proved two problems:

- Boot-held MENU and Center were not detected; every decision resolved as `no-button`.
- Rockbox foreground reassertion made stock USB mass-storage access difficult.

## V24 Physical Findings

- `F:` was the Y2 internal storage volume with no label.
- `G:` was the `SD_CARD` volume.
- Marker: `F:\y2_rockbox_v24_stock_lockout_marker.txt`.
- Boot actions: 9 total, all `detectedButton=no-button`.
- Center detections: 0.
- MENU detections: 0.
- Normal `getevent` captured no input lines.
- Root `getevent` and root stock-control commands failed with permission denied.
- Rockbox framebuffer initialized at 480x360, so the upper-right artifact is likely Android/stock overlay bleed-through rather than a smaller Rockbox framebuffer.

## V25 Route Changes

- V25 marker is `y2_rockbox_v25_usb_bootkey_marker.txt`.
- USB/media broadcasts no longer reassert Rockbox.
- `RockboxActivity.onPause()` and `onStop()` no longer force Rockbox back to foreground.
- USB/media broadcasts now set a two-minute diagnostic USB-storage window and log the event.
- Boot-key capture no longer force-stops stock at capture start.
- Boot-key capture now logs `dispatchKeyEvent` with action, key code, scan code, repeat count, flags, source, device id, down time, and event time.
- Early `ACTION_UP` during the capture window is treated as held-at-boot evidence. This is meant to catch the case where Android only delivers the release event because the button was already held before the activity existed.

## Expected V25 Marker Lines

```text
BootKey:captureWindow startElapsedMs=... timeoutMs=6000
BootKey:dispatchKeyEvent action=... keyCode=... scanCode=...
BootKey:onKeyDown keyCode=...
BootKey:onKeyUp keyCode=...
BootAction:detectedButton=center action=settings resolvedAction=settings reason=dispatch-early-up-held
BootAction:detectedButton=menu action=stock resolvedAction=stock reason=dispatch-early-up-held
Y2StorageReceiver:skip reassert reason=usb-storage-access
BootState:usbStorageWindow reason=...
RockboxActivity:onPause no foreground reassert in v25
RockboxActivity:onStop no foreground reassert in v25
```

## Flash Test Checklist

1. No buttons held at power-up:
   - Expected: Rockbox route.
   - Check whether the upper-right battery/status artifact is still present.
   - Check whether stock language selection/media scan popups remain absent.

2. Center held before and during restart/power-up:
   - Expected if Android exposes held release: Boot Settings.
   - Marker should show `BootKey:dispatchKeyEvent` or `BootKey:onKeyUp` followed by `detectedButton=center`.
   - If it still boots Rockbox, keep holding Center until Rockbox is visible, then release; the marker will show whether Android ever delivered the key-up.

3. MENU held before and during restart/power-up:
   - Expected if Android exposes held release: stock route.
   - Marker should show `detectedButton=menu`.
   - If it still boots Rockbox, release MENU after Rockbox is visible and preserve the marker.

4. USB storage:
   - Boot Rockbox, then plug in USB and start/use the Y2 stock USB storage path.
   - Expected: Windows should be able to mount internal storage and SD card without Rockbox immediately forcing itself back over the USB screen.
   - Marker should show `Y2StorageReceiver:skip reassert reason=usb-storage-access`.

5. After testing:
   - Connect USB storage.
   - Preserve `y2_rockbox_v25_usb_bootkey_marker.txt` from the internal storage root and `Android/data/org.rockbox/files` if present.
