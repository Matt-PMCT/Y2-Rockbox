# Overlay V7 offline validation

- Branch: `beta2/04-rockbox-stock-overlay-suppression`
- Candidate: `build-intermediates/beta2-04-overlay-v7-test.zip`
- SHA-256: `2eccd463becf733b2d222a23b6250dbf37403f0b8ef0b2fff903845975cee2ef`
- Result: offline ready; physical acceptance remains open

## Verified

- The candidate reproduced byte-for-byte across a clean second build.
- Focused validation passed 12/12 before and after rebuilding.
- Guarded-writer, binding, wrapper, and launcher validation passed 9/9.
- The guarded writer's offline preflight passed without device access.
- Only `boot.img` and `recovery.img` differ from V6.
- Within both ramdisks, only `sbin/y2v39usbguard.sh` differs; both kernels are
  byte-identical to V6.
- V6's system image, Rockbox APK, settings, user data, and every other
  partition remain byte-identical.
- The state model opens USB Storage once for a same-cable disable/reconfigure
  sequence and rearms after five stable disconnected polls.
- V6's hidden-Stock cleanup validator remains passing.

## Physical gate

V7 is not accepted until Rockbox completes USB enable/disable, remains at its
clean root UI for at least ten seconds with the cable still attached, shows no
upper-right artifact or crash popup, and opens USB Storage once after a real
unplug/wait/reconnect cycle.
