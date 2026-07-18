# Y2 Session Handoff: V64 USB Session Latch

Date: 2026-07-18 Australia/Sydney

## Current State

V63 passed stock boot, Rockbox boot, playback, volume, sleep/wake, the three-second
power menu, and usable USB mass storage. It failed the clean-return gate because stock
HOME remained briefly visible after physical cable disconnect.

The complete V63 SD evidence is preserved and hash-verified:

```text
Progress logs/v63-physical-playback-volume-pass-usb-disconnect-stock-flash/
source files verified: 56/56
mismatches: 0
```

The SD card was safely dismounted. `D:` was inaccessible before V64 work began.

## V64 Artifact

```text
12_build_outputs/y2-v64-usb-session-latch.zip
size: 363,892,757 bytes
SHA-256: 9AFB5AED2C61DA2871B8C5622BC6CA00509326189844D2BAB241195CD12F0443
```

Three complete builds were byte-identical. Structural validation passed 20/20.

## Exact Delta

V64 is exact V63 except `recovery.img`. Within recovery only these scripts change:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

The route script changes identity only. The guard adds the USB-session latch. The
early diagnostic window expands from 600 to 1200 seconds.

Unchanged from V63:

- preloader, partition tables, LK, boot, system, cache, userdata, secro, and logo;
- Rockbox APK, native libraries, themes, configuration behavior, and keymap;
- recovery kernel, `init.rc`, environment, and USB launcher;
- stock-process preservation, real boot completion, and sleep policy.

## V64 Behavior

When the Rockbox route observes USB `CONNECTED` or `CONFIGURED`, it latches the session.
Closing the USB activity retains V63's bounded eight-second return guard. The latch
remains set while the cable is still physically connected.

When the cable later becomes disconnected, V64:

1. starts a fresh bounded eight-second rapid foreground guard;
2. clears the USB-session latch;
3. returns to the existing one-second idle cadence after the bounded window.

There is no permanent rapid polling and no stock process kill, force-stop, disable,
package clear, or forged boot-completion property.

## Physical Test

1. Pass the official stock baseline.
2. Flash the complete V64 ZIP using Download Only. Never use Format All.
3. Power on with no button and require normal stock UI.
4. Power off, then cold boot while holding Volume Down.
5. Require stable Rockbox after the known boot-completion bridge.
6. Play one track and verify both volume directions.
7. Verify normal sleep/wake and the three-second power menu.
8. Connect USB and require the storage page to remain visible.
9. Enable storage, wait ten seconds, safely eject on the computer, and disable storage.
10. Require Rockbox return. Keep the cable attached for ten more seconds.
11. Physically unplug and require no visible stock root screen.
12. Reconnect, wait for the storage page, then unplug before enabling storage.
13. Require Rockbox return with no visible stock root screen.
14. Power off and preserve `Y2_V64_DEBUG` plus current root marker files.

MacClassic is expected after the controlled stock-baseline/full-package sequence unless
the theme is reinstalled. Theme persistence across a normal public update is a separate
installer/profile gate.

## Remaining Release Gates

- suppress initial stock HOME exposure and stock media/storage dialogs on Rockbox route;
- preserve themes/settings through a public update flow;
- make centre wake device-wide and sub-second;
- map the physical Back/Menu control from Now Playing directly to root;
- implement editable No Button, Volume Down, and Volume Up boot settings;
- complete battery, recovery, security, and long-duration regression gates.
