# P15 V2 Physical Failure — Active Rockbox USB Overlay Remains

Date: 2026-08-30

Candidate:
`build-intermediates/beta2-p15-stock-overlay-regression-v2-p14-base-test.zip`

Candidate SHA-256:
`ABCC0FE6BD61BD7CCFA805E76718CACF852D867F8D85C69AFA493B405E36BAD5`

Result: **physical failure; do not merge P15 V2**

The guarded flash completed with `STEP:DONE` / `PROGRESS:100` and full
readback of all five state-preserving targets.

## Physical result

- No-button Rockbox retained P14's clean, responsive, under-30-second boot.
- Root navigation, short-Power sleep, Centre wake and Power wake passed.
- Rockbox USB Storage appeared once, mounted both expected Mac volumes and
  enabled normally.
- While Rockbox USB Storage was actively enabled, the upper-right vendor
  status artifacts appeared and remained visible for more than ten seconds.
- Disabling storage returned immediately to a clean Rockbox root. The cable
  could remain connected and then be removed without the V1 crash popup,
  foreground regression, black screen or artifact.
- A later reconnect opened USB Storage exactly once and unplug returned
  cleanly. V2 therefore repairs V1's return/unplug cleanup failure.
- Volume-Up Stock boot and its complete USB cycle were clean. In particular,
  the active Stock USB screen displayed no upper-right artifacts, proving the
  same SystemUI USB activity can be presented cleanly on this firmware.
- Volume-Down Boot Settings, selection movement, saved Stock dispatch, saved
  Rockbox dispatch and final Rockbox sleep/wake passed.
- One intermediate cold Volume-Down attempt looped before Boot Settings and
  required a pinhole reset. The immediate retry passed. This occurred before
  useful Android logging and remains an intermittent failure signal for the
  final regression.

## Returned SD evidence

Current successful Rockbox boot ID:
`f323bd1b-459e-480c-b3b8-e251d4b176a8`

The presentation log authenticates
`y2-beta2-p15-v2-p14-presentation-plus-persistent-system-broker` and records
presentation release at cycle 18. The route log records a successful Rockbox
dispatch and deferred Stock isolation. The exact active USB chronology in the
marker is:

- `UMS_CONNECTED` at elapsed 601.062 seconds;
- direct app launch of `com.android.systemui/.usb.UsbStorageActivity` is denied
  because the activity is not exported, after which the root broker remains
  authoritative and Android presents it normally;
- Rockbox pauses/stops while the USB activity owns the foreground;
- `MEDIA_EJECT` at elapsed 629.980 seconds and `MEDIA_UNMOUNTED` at 630.761;
- the USB-return shield starts Rockbox after storage remount and completes the
  return without the V1 cleanup timeout or `Y1 has stopped` popup.

The `latest` files are overwritten on each boot, so they contain no conclusive
record of the earlier pre-Android Boot Settings loop.

Returned evidence identities:

- `y2_rockbox_v98_boot_presentation_marker.txt`: 664,089 bytes,
  SHA-256 `E1A709A7BC23A981EB98B98C651A3899346B8BDD303255BB4E53F9907187D70F`;
- `y2_p14_v8_presentation_latest.txt`: 1,965 bytes,
  SHA-256 `A94027591E8DDE206A074916167EEDCD5F43E4E25F5A81D12A87CD6D10BED040`;
- `y2_p14_v8_route_latest.txt`: 5,143 bytes,
  SHA-256 `1C5C27CF7A2AE25ABC86708191F9171AF93C7E64ADFFB14C06E6D072B813E4FE`.

## Root-cause boundary

The vendor `Y1Application` starts an always-on `StateBarService`, which owns
the upper-right strip. Current code requests the privileged
`am force-stop com.innioasis.y2` cleanup only after Rockbox has returned from
USB. Nothing requests that cleanup when a Rockbox USB session first becomes
active. That exactly explains why V2 is clean after storage is disabled but
not while the SystemUI USB screen is active.

P15 V3 must suppress the hidden vendor process at the start of active Rockbox
USB, while leaving the SystemUI USB activity and every Stock-route lifecycle
untouched. Return cleanup and the accepted V7 cable-session latch must remain
unchanged. The intermittent Boot Settings loop must also be repeated in the V3
physical matrix before P15 can pass.
