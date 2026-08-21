# Overlay V6 first-boot evidence

- Branch: `beta2/04-rockbox-stock-overlay-suppression`
- Build: `beta2-04-overlay-v6`
- Boot ID: `e35abfff-47b9-43ce-a69f-5c2f97cc380a`
- Test: first no-button cold boot immediately after flashing Overlay V6
- Physical result: Rockbox root UI reached, but the presentation was slow and included black-screen transitions

## Timing

- Preloader: 0.418 seconds
- LK: 1.525 seconds
- Kernel init complete: 2.370 seconds
- Android init begins: 4.038 seconds
- Android boot animation begins: approximately 5.660 seconds
- Android reports `mSystemReady=true`: approximately 56.660 seconds
- Root route readiness: approximately 59.120 seconds
- First V6 app marker: 62.408 seconds
- Rockbox native main begins: 66.584 seconds
- First Rockbox framebuffer: 66.761 seconds
- Rockbox root menu ready: 68.236 seconds

The Rockbox application path took about 5.8 seconds from its first app marker to the root menu. Approximately 62 seconds elapsed before the V6 application path could begin.

## First-boot work

The Android log records 81 system packages as changed and 79 package pre-dex operations. This is consistent with first-boot reconciliation after flashing `system.img`. Android remained not system-ready during this work and only became system-ready near 56.7 seconds.

The Overlay V6 USB cleanup gate did not run during this cold-boot interval. Its root broker only observed the disconnected USB state. The boot delay therefore predates the V6 Rockbox overlay path and is not evidence of a cleanup-gate wait.

## Next verification

Perform a second full cold boot without reflashing. That test will use the reconciled package state and is the valid comparison for ordinary boot duration. The boot-presentation issue remains a separate Beta 1.2.0 gate even if the second boot is faster.

## Captured files

The directory contains the exact early summary, boot profile, early timeline, early logcat, route summary, route dispatch, route outcome timeline, state timeline, root broker log, and Rockbox runtime marker copied read-only from the SD card.
