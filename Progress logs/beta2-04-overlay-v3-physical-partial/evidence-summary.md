# Beta V2 Item 4 Overlay V3 Physical Partial

Date: 2026-08-14

Branch: `beta2/04-rockbox-stock-overlay-suppression`

## Physical result

- Guarded Overlay V3 flash completed with `STEP:DONE` and `PROGRESS:100`.
- No-button boot reached the Rockbox root UI.
- Rockbox USB storage opened in about three seconds, exported both `NO NAME`
  and `SD_CARD`, and both volumes were safely ejected on macOS.
- Disabling USB storage showed `Rockbox Restoring storage...` for about three
  seconds and then returned to a responsive Rockbox root UI. This fixes the V1
  and V2 permanent restoring-screen deadlocks.
- A top-right artifact remained after the Rockbox return. A brief popup appeared
  on cable removal; the artifact then cleared and Rockbox remained foreground.
- Volume-Up Stock booted and completed the same USB export/eject/disable/unplug
  lifecycle normally, including its expected media-scan popup. Stock returned
  directly to its root UI without a black screen.
- Unwanted haptic/scroll feedback was also observed on the second boot, in both
  Rockbox and Stock. That remains checklist item 6 rather than an Item 4 pass
  condition.

Item 4 remains open because the artifact and brief popup are still visible.

## Runtime finding

- No fatal exception, Android `has stopped` event, ANR, or Rockbox process death
  occurred during the artifact or popup.
- At the USB-return wake, SystemUI rendered its `StatusBar` and logged
  `setSystemUiVisibility vis=0` immediately around Rockbox focus restoration.
- Repeated WindowManager snapshots show the Rockbox application window at
  `mSystemUiVisibility=0x0`, even though V3 logged calls requesting fullscreen
  flags `5895`. The immersive request therefore did not remain attached to the
  live Rockbox window.
- The route-state marker also exposed a second race: after the Binder-authorized
  relaunch, the route service was still in `MODE_USB_RETURN` with
  `launchRequested=true`, but its shared-preference recheck observed stale
  `usbReturnPending=false`. It hid the shield as
  `storage-change-without-return` before the real framebuffer-ready event.
- The Binder launch authorization itself worked. The new main process adopted
  the exact `usb-storage-ready` authorization and reached native Rockbox.

V4 must keep the route service's already-owned USB-return transition authoritative
through the first real framebuffer, and must attach/reassert fullscreen state
after the live view/window lifecycle has settled.

## SD evidence identities

Latest route capture:
`Y2_V81_DEBUG/20220104-040858-rockbox-route-6c032c9f-6a21-4573-b16f-2f7199e5c838-121`

- `20-logcat-live.txt`: 5,445,349 bytes, SHA-256
  `55F3D800ECBD9B26E5B318D1CA2472EE8CF2B2DB4C4906C2E24B8FFCC63BA819`
- `23-activity-events-live.txt`: 24,136 bytes, SHA-256
  `3D1CAF2BE2A7C880A0C7E6A7822FA59FFA607ED213029F580262C48D9C00102C`
- `30-power-display-window.txt`: 197,215 bytes, SHA-256
  `E5156B9021515457D400F16B00E7C3EDDD7E4766FE51F63ED9CECE668C35CBA6`
- Root runtime marker `y2_rockbox_v99_runtime_completion_marker.txt`:
  1,327,643 bytes, SHA-256
  `DFC2CA49952D72656C97F14E1C8FC62D968D1DA245D3D89881C1B3C1C0550C41`
