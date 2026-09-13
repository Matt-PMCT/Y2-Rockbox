# Beta V2.5 V18 Route-Handoff Physical Test

Status: V17 is physically rejected. V18 is test-only, offline-qualified, and not authorized for publication.

## V17 failure proved while connected over ADB

On boot ID `cfe393c6-51f2-4f0d-969a-0ee13fbe7fef`, Rockbox was resumed and focused underneath the boot animation. Rockbox also published a valid protocol-v3 title record for that exact boot. The physical route and dispatch acknowledgement were correct, but `y2.firmware.effective_route` was blank. The presentation guard therefore never authenticated the route and left `bootanimation` running indefinitely.

The dispatcher wrote the volatile property once without checking it. The guard had no fallback to the root-owned `effective-route-<boot-id>.txt` record, even though that record correctly identified the physical route, effective route, and current boot ID.

Evidence is local under `build-intermediates/beta-v2.5-v17-physical-fail-20260913/`.

## V18 correction

V18 retains the exact V17 Stock 3.2.0 system image, APKs, native Rockbox core, LK, logo, USB guard, and system broker. It changes only `sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` in boot and recovery.

- The route dispatcher verifies the completed atomic route record, then performs a bounded set/get loop and refuses to dispatch until both durable and volatile handoffs read back exactly.
- The presentation guard first uses a valid property. If it is missing, it accepts the root-owned route record only when its boot ID and physical route exactly match the current boot.
- A validated file fallback heals the volatile property and records the event in the internal presentation log. The guard repeats that validation/healing throughout the Rockbox session and clears its route state before every resolution attempt.
- Current-boot dispatch acknowledgement, protocol-v3 Rockbox title record, Stock-process absence checks, and pre-reveal revalidation remain mandatory.
- No component enable/disable, package clear, package stopped-state, userdata/media mutation, format, or whole-USER erase is added.

## Frozen identity

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v18-route-handoff-repair-TEST-ONLY.zip`
- Package SHA-256: `ea9a70a9110f3aa1bebef92026fc73748d0cc915074e5d5c1622dae8cc550fe2`
- Writer manifest SHA-256: `57730ef9be1707b34d4397c9d49d85a6db3ff75c1cc546163f9b2e9963bd4d16`
- Route script SHA-256: `b1ab51f7ec7bde3ccf1144b497176f95bf64e0f3435f7e23c988d58666b76be7`
- Presentation guard SHA-256: `fe88a8e0380e9fd4985940763cafd571422d87d77ac706430306a8539b13ca72`
- Decoded Android SHA-256: `2a8e20c16c6ca2be37c82a0b6fac96497bac8dda272a1b2a52358a87d18ddbf7` (byte-identical to V17)
- Approval token: `Y2-V25-V18-ROUTE-HANDOFF-EA9A70A9`

Focused validation passes 43/43 and binds the decoded/sparse Stock 3.2.0 identities in both active and legacy manifest fields. The offline writer plan permits exactly UBOOT, BOOTIMG, RECOVERY, LOGO, and ANDROID followed by five full readbacks. It writes no preloader, partition table, cache, userdata, FAT/shared storage, MicroSD, or protected device range.

## Plugged-in diagnostic boot gate

1. Flash the frozen V18 package with the exact guarded wrapper and require all five writes/readbacks.
2. Leave USB storage off. Boot with the USB cable attached so the host can begin polling ADB immediately.
3. Run `00_tools/capture_y2_v18_live_boot.py`. It records boot ID, physical/effective route, dispatch, title gate, bootanimation state, focused activity, current-boot route/title files, and logcat until presentation succeeds or the hard timeout.
4. The user records static-logo timing, animation start, haptic behavior, visible Rockbox title, root time, dimming, and artifacts.
5. Require responsive root, screen timeout, Power sleep, Centre wake, and clean USB-mode entry/return.

The connected boot is diagnostic because cable events can affect the media/USB path. If it passes, perform one unplugged no-button cold boot as the final presentation gate. Any stuck animation, artifact, missing title/root, broken sleep/wake, or USB regression rejects V18.

## Publication boundary

Do not rename V18 to `rom_y2.zip`, upload it, create a GitHub release, or update Updater CE. Publication remains blocked until the exact runtime passes both physical gates and both platform updater paths.
