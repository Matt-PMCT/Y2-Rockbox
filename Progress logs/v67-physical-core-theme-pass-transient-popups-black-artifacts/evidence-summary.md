# V67 Physical Debrief

Date: 2026-07-19

## Physical result

Passed:

- Stock UI baseline.
- Volume Down Rockbox route and responsive root UI.
- Files playback, volume up/down, sleep/wake, and three-second power menu.
- USB storage screen, both Windows drives, safe eject, disable, unplug, and responsive return.
- SNAZZ3 selection, USB return, and full cold-boot persistence.

Failed release presentation:

- Both stock media-scan windows briefly appeared at boot and after USB.
- Brief black transitions occurred during return and cold boot.
- Upper-row artifacts remained until a natural screen timeout/wake recreated the surface.

## Captured evidence

The SD capture contains 108 files / 49,029,132 bytes. All 108 copied files matched the
source byte-for-byte and by SHA-256. The card was safely ejected before build work.

The logs show `DatabaseRefreshService` starting separate refresh jobs for
`/storage/sdcard0` and `/storage/sdcard1`, then traversing both trees. V67's guard sent
successful `CANCEL_SCAN` actions, but later `ACTION_REFRESH_DATABASE` events restarted
the work. Therefore dismissing the overlay did not prove that the scan was stopped.

Android killed `org.rockbox` with the expected `unmount media` reason when mass storage
was enabled. The Rockbox return then used the deliberate five-second storage-settle
gate. No corresponding Rockbox crash, fatal exception, or ANR was found.

The upper artifact disappearing after sleep/wake matches a stale-surface defect. The
Java framebuffer copied a full native bitmap but used `lockCanvas(dirty)`, which clipped
the Android post and could leave pixels outside the dirty rectangle unchanged.

## Database answer

The Innioasis stock scan is not required by Rockbox:

- Rockbox Files reads files and folders directly.
- Rockbox Database uses its own `.rockbox/database_*.tcd` tagcache.
- `tagcache_autoupdate` is currently off by default.

Android's mount service, MediaProvider, SystemUI USB activity, and vold remain required
and must not be disabled. V68 only cancels the exact Innioasis database job on the
Rockbox route.

## V68 decision

V68 combines three changes:

1. Stream exact `ACTION_REFRESH_DATABASE` service events and immediately issue the
   stock service's own `CANCEL_SCAN` action.
2. Promote dirty framebuffer updates to full-surface black-cleared posts.
3. Reduce the guarded USB return settle from five seconds to two seconds while keeping
   primary and secondary storage-readiness checks.
