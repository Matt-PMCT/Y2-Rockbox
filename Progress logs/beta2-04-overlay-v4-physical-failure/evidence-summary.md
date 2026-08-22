# Beta V2 Item 4 Overlay V4 Physical Failure

Date: 2026-08-14

Branch: `beta2/04-rockbox-stock-overlay-suppression`

## Physical result

- Guarded Overlay V4 flash completed with `STEP:DONE` and `PROGRESS:100`.
- No-button boot reached the Rockbox root UI.
- The USB Storage screen appeared in about three seconds. One centre press made
  its grey button active; the second enabled storage.
- macOS mounted both `NO NAME` and `SD_CARD`; both were safely ejected.
- Device-side `Turn off USB storage` changed the button back to `Turn on USB
  storage`, but no Rockbox restoring shield appeared. After ten seconds the USB
  screen and upper-right artifacts remained.
- Physical cable removal caused a brief black screen, then returned a responsive
  Rockbox root UI and cleared the artifacts. Unlike V3, no popup appeared.

Item 4 remains open because Rockbox did not reclaim the foreground while the
cable remained connected.

## Runtime finding

- V4's fullscreen lifecycle repair worked: every recorded on-resume,
  post-resume, focus, and settle pass observed the requested flags `5895` on the
  Rockbox window.
- The remaining failure happened before V4's route-shield ownership repair
  could run. At native-main start, the Binder-authorized Rockbox process logged
  `rockboxUsbSessionReady ... owner=binder-launch-authorization`, but that path
  did not persist or transfer readiness to the long-lived route process.
- The launch authorization is intentionally valid for only 15 seconds. By the
  later USB export, the route process saw `rockboxUsbSessionReady=false`.
- Both `MEDIA_EJECT` and `MEDIA_UNMOUNTED` were therefore logged as `ignore
  media hold before Rockbox session`; `usbReturnPending` was never armed and no
  route shield owned the storage return.
- When the cable was finally removed, Android emitted an unarmed
  `UMS_DISCONNECTED` and independently recreated Rockbox. This explains the
  brief black screen and why the artifacts cleared only after unplug.
- There was no storage deadlock, crash popup, fatal exception, ANR, or
  filesystem failure.

V5 must transfer USB-session readiness through the existing single-owner Binder
provider and have the route receiver query that boot-bound authority. It must
not rely on expiring process-local launch authorization or Android 4.4
cross-process SharedPreferences.

## SD evidence identity

- Root runtime marker `y2_rockbox_v99_runtime_completion_marker.txt`:
  1,444,707 bytes, SHA-256
  `BDB0B86A9CB83301558001F925BBF36E4273CDA0261637FA8120E2E84D714067`.
