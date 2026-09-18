# P20 Beta V2.5 Reset RC0 — Physical-Test Handoff

Date: 2026-09-14 (Australia/Sydney)

Status: **physical visual-gate failure; rejected; publication blocked**

## RC0 physical result — rejected

The guarded five-partition write and full byte-for-byte readback completed
successfully. Stock 3.2.0 then reached its root UI in approximately 28 seconds.
After the saved boot preference was changed back to Rockbox, Rockbox reached a
responsive root UI, but persistent upper-screen artifacts were visible.

This is a release-gate failure. RC0 must not be renamed, published, submitted to
Updater CE, or reused as the Beta V2.5 release payload.

The failure matches the project's previously measured hidden-Stock signature:
`com.innioasis.y2` remains alive after Rockbox takes foreground and its
`Y1Application` starts the vendor `StateBarService`, which draws the upper-right
residue. RC0 deliberately removed the accepted Beta V2 post-title Stock-process
cleanup; the physical result proves that removal was a regression.

The next candidate must retain RC0's Stock 3.2 first-boot compatibility repairs
but restore the narrow Beta V2 Rockbox-route cleanup: after current-boot Rockbox
title authentication, disable the Stock launch/receiver components and
force-stop only `com.innioasis.y2`. Stock-route dispatch must continue to
re-enable those components before launching Stock. No V9-V21 supervisor or
continuous overlay-kill loop should be reintroduced.

## Objective

Return to the narrow product requested for Beta V2.5:

- the accepted Beta V2 Rockbox runtime and presentation;
- official Stock UI 3.2.0 in place of Stock 3.1.7; and
- no Rockbox FM integration.

RC0 intentionally excludes the V9–V21 supervisor, vendor-process shutdown,
overlay suppression, USB overlay guard and focus-probe experiments.

## Frozen candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc0-TEST-ONLY.zip`
- SHA-256: `4f7a04116ae33a5324e399b3268809a729b25dd958a2ce16ce2bc9c9c5f6e0d1`
- Frozen V2 + Stock 3.2 base SHA-256: `70b58cebee84c0c93badfad2a1be1e7ae7d7cfc3fe4d873a936d45503e4d2e34`
- Implementation commit: `fbaed537b42c9771881d28a1a857f39cd3274b3f`
- Main ancestor: `6753236b7c89b43f09cd43a7d2061e030cff5e82`
- Device accessed during build/validation: **no**

The package is deterministic across two complete builds. Relative to the
frozen base, only `boot.img` and `recovery.img` differ. Inside both images,
only these init-owned scripts differ:

- `sbin/y2v36route.sh`
- `sbin/y2v40routeguard.sh`

LK, logo, Stock 3.2 system, kernels, device trees and MTK wrappers are exact
preserved bytes.

## Narrow compatibility repairs

1. Route dispatch waits, with a bound, for real `sys.boot_completed=1` so Stock
   3.2 cannot destroy Rockbox during first-boot package reconciliation.
2. Rockbox and Boot Settings routes do not run `pm enable` against an already
   running Rockbox package. Android 4.4 can force-stop the package during that
   mutation.
3. The Stock 3.2 vendor process is not disabled or force-stopped after the
   Rockbox title. Its wake, sleep, USB and boot-completion behavior is retained.
4. Presentation has an unconditional uptime-based 75-second fail-open. Route,
   dispatch, focus and title-record failures cannot leave the animation above
   the device forever. Reaching that fallback is still a physical gate failure.

## Offline evidence

`00_tools/validate_y2_beta_v25_stock_320_reset_rc0.py` passed:

- pinned package/base identities, ZIP CRC, inventory and internal checksums;
- exact five-target Class A scope: UBOOT, BOOTIMG, RECOVERY, LOGO, ANDROID;
- no preloader, MBR/EBR, cache, userdata, format or whole-USER erase;
- exact two-script ramdisk delta and unchanged boot-image kernels/wrappers;
- shell syntax and absence of startup Rockbox package mutation or Stock vendor
  shutdown;
- decoded Stock 3.2 raw SHA-256
  `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`;
- read-only `e2fsck`; and
- simulations of direct authenticated title release and unconditional global
  fail-open.

The guarded writer also passed offline. It performs three read-only partition
table identity probes, writes exactly five targets in scatter order, rehashes
extracted payloads before connection, and performs full readback of all five
written partitions. Execution remains locked behind the exact wrapper token.

## Starting state and write gate

Expected device state for the first test:

- official Stock 3.2 already installed;
- Y2 powered off;
- Y2 unplugged; and
- no MicroSD card required.

The write is state-preserving. It does not write or erase userdata, FAT,
MicroSD, partition tables, NVRAM or protected ranges. Internal shared storage
remains available as a log export target after Android mounts it.

Do not connect the device until the operator explicitly asks. After connection,
do not unplug until all five writes and all five full readbacks report success.

## First physical boot gate

After a successful write/readback, unplug, press the pinhole once, and cold boot
normally:

1. Spyce static logo appears first with the immediate initial haptic.
2. Spyce animation begins at accepted Beta V2 timing.
3. No upper-edge artifact, animation glitch, unexpected dim or repeated haptic.
4. Rockbox title is visible, followed by a responsive Rockbox root at the
   accepted Beta V2 timing, targeting roughly 28 seconds and no more than the
   established 30-second gate.
5. Screen timeout, centre wake and power-button sleep work.
6. USB storage turns on, mounts, turns off and returns cleanly to Rockbox.
7. Unplugging leaves Rockbox foregrounded; normal power-off works.

Any animation beyond 30 seconds, global 75-second fail-open, missing root,
artifact, unexpected dim/haptic, sleep/wake failure, USB failure or readback
mismatch rejects RC0. It remains test-only and must not be published.

## Later gates if the first boot passes

Only after the normal Rockbox gate passes:

1. Cold boot Volume Down to Boot Settings; save Stock and restart.
2. Confirm Stock root is responsive and Settings > About reports 3.2.0.
3. Confirm Stock screen timeout, centre wake and power sleep.
4. Cold boot Volume Down again; save Rockbox and restart.
5. Repeat the complete normal Rockbox and USB gate.

No release, updater-manifest update, GitHub upload or `rom_y2.zip` creation is
authorized by this handoff.
