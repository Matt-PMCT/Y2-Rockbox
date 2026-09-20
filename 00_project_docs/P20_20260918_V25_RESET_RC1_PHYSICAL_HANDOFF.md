# P20 Beta V2.5 Reset RC1 — Physical-Test Handoff

Date: 2026-09-18 (Australia/Sydney)

Status: **physically rejected for transient title artifact; functional regression gates passed; publication blocked**

## Physical result — 2026-09-20

The guarded write and all five full readbacks passed. On the normal Rockbox
route the device reached a responsive Rockbox root in 28 seconds. The
upper-right artifact appeared only when the Rockbox title became visible and
cleared when the Rockbox root took the foreground. That visible transition
defect rejects RC1.

The remaining regression gates passed:

- screen timeout;
- centre-button wake;
- power-button sleep and wake;
- USB-storage screen and macOS mass-storage mount;
- clean USB-off return to Rockbox; and
- clean unplug with Rockbox remaining responsive.

Live evidence showed `sys.boot_completed=1`, a current-boot Rockbox dispatch,
the USB storage activity in the foreground, and successful sharing of
`/storage/sdcard0`. RC1 therefore remains the tested functional base for RC2;
it is not a release candidate itself.

## Purpose

RC0 proved that the Beta V2 route can run with the exact Stock 3.2.0 system,
but failed the visual gate because the hidden Stock launcher remained alive on
the Rockbox route and its `StateBarService` left upper-screen artifacts.

RC1 is deliberately one repair beyond RC0. After current-boot Rockbox title
authentication it restores the accepted Beta V2 one-shot cleanup: disable the
Stock boot/play/SD/home/main components and force-stop only
`com.innioasis.y2`. Selecting Stock re-enables those components before launch.
There is no continuous process-kill loop and no V9-V21 supervisor lineage.

## Frozen candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc1-TEST-ONLY.zip`
- SHA-256: `580f10547b86aa0baa334c5b6e76a799c75eb41800c2dd4d4d7350f2df1d01e4`
- Fully read-back RC0 base SHA-256: `4f7a04116ae33a5324e399b3268809a729b25dd958a2ce16ce2bc9c9c5f6e0d1`
- Writer manifest SHA-256: `b39894d6339212dc8977dcce23a1806c88b7da74fafda6a5c420ad1e40fb46e4`
- Approval token: `Y2-V2-STOCK-320-RESET-RC1-580F1054`
- Device accessed during build/validation: **no**

Two complete builds produced the same package and manifest hashes.

## Exact scope

Relative to the fully read-back RC0 package, only `boot.img` and
`recovery.img` differ. In each ramdisk only these files differ:

- `sbin/y2v36route.sh`: build identity plus the one-shot hidden-Stock cleanup;
- `sbin/y2v40routeguard.sh`: build identity only.

Preserved exact from RC0:

- LK and logo;
- Stock 3.2 sparse system SHA-256
  `6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098`;
- decoded Stock 3.2 raw SHA-256
  `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`;
- kernels, second stages, device trees and MTK wrappers; and
- the exact five-target scatter.

The package writes only UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID. It does not
contain or write preloader, MBR/EBR, NVRAM, cache, userdata, FAT, protected
partitions or MicroSD data. It performs no format, whole-USER erase or retry.

## Offline evidence

`00_tools/validate_y2_beta_v25_stock_320_reset_rc1.py` passes eight focused
contracts, including ZIP/internal hashes, exact RC0 delta, shell syntax,
one-shot cleanup scope, unchanged kernels/wrappers, five-target safety metadata,
decoded Stock 3.2 identity and read-only filesystem checking.

`00_tools/run_y2_beta_v25_stock_320_reset_rc1_guarded_flash.py --offline`
passes. The wrapper requires the exact Y2 eMMC identity, performs read-only
MBR/EBR1/EBR2 probes, rehashes extracted payloads before connection, writes in
scatter order, and performs full readback of all five targets. A wrong approval
token fails before device access.

## Starting state

- Y2 powered off normally;
- Y2 unplugged;
- saved normal route is Rockbox; and
- MicroSD state may remain unchanged.

Do not connect until the operator explicitly starts the guarded writer. Once
connected, do not disconnect until all five full readbacks pass.

## First physical gate

After write/readback completion: unplug, press the pinhole once, then cold boot
normally with no buttons held.

Require:

1. Spyce static logo first with immediate initial haptic.
2. Normal accepted animation start and duration.
3. Rockbox title visible.
4. Responsive Rockbox root at the established approximately 28-second target,
   no more than 30 seconds.
5. No upper artifacts, animation glitch, unexpected dim or repeated haptic.
6. Screen timeout, centre wake and power-button sleep pass.
7. USB storage on/mount/off/clean Rockbox return passes.
8. Unplug leaves Rockbox foregrounded and normal power-off works.

Any artifact, animation beyond 30 seconds, 75-second fail-open, missing title or
root, power/sleep/wake failure, USB failure or readback mismatch rejects RC1.

Only after the complete Rockbox gate passes: enter Boot Settings with Volume
Down, save Stock, verify Stock 3.2.0 plus sleep/wake, then return the saved route
to Rockbox and repeat the Rockbox cold-boot gate.

Nothing in this handoff authorizes publication, GitHub upload, Updater CE
submission, `rom_y2.zip` creation, or release-manifest changes.
