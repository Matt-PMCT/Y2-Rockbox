# Overlay V7 physical acceptance

- Branch: `beta2/04-rockbox-stock-overlay-suppression`
- Commit: `bcf8583`
- Candidate SHA-256: `2eccd463becf733b2d222a23b6250dbf37403f0b8ef0b2fff903845975cee2ef`
- Boot ID: `7f0d8f1d-b377-4b2a-a6f0-e22925e4930b`
- Result: physical pass

## Visible hardware result

- Guarded flash: `STEP:DONE`, `PROGRESS:100`, partition table verified.
- No-button Rockbox boot reached the root UI.
- Initial USB Storage prompt appeared in about three seconds.
- Both macOS volumes mounted and were safely ejected.
- Storage disable showed the restoring screen for about six seconds, then
  returned to a responsive Rockbox root UI.
- More than ten seconds on the same attached cable produced no prompt
  regression, upper-right artifact, or crash popup.
- Physical unplug caused no visible disturbance and Rockbox remained usable.
- Reconnect after a stable unplug opened USB Storage once in about three
  seconds.

## SD evidence

The exact broker log identifies build
`y2-beta2-overlay-v7-usb-session-latch`. It records:

- two `session-latched reason=new-stable-connection` events;
- two successful `root-start result=0 has_error=0` events;
- one `session-rearmed reason=stable-disconnect stable_cycles=5` event;
- no extra launch in the first cable session.

The first physical session remained configured until the real unplug in this
run, so no transient-reconfigure event needed suppression. The offline state
model separately proves that a shorter disconnect/reconfigure cycle keeps the
session latched.

The Rockbox marker records cleanup request `199503`, successful hidden-Stock
cleanup, Rockbox root readiness, and shield removal only after both completed.
Targeted log checks found no Rockbox/Y1 crash, actual ANR, or filesystem
failure. Generic vendor `RemoteViews` "ANR Warning" strings are advisory log
text, not ActivityManager ANR events. ADB I/O errors coincide with physical
cable removal and are not storage errors.

## Preserved files

- `usb-root-broker.txt` — complete V7 root-broker log for the accepted boot.
- `route-summary.txt` — route and boot identity captured by the device.
