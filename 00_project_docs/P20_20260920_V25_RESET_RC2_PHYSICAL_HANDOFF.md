# P20 Beta V2.5 Reset RC2 — Physical-Test Handoff

Date: 2026-09-20 (Australia/Sydney)

Status: **physically tested; runtime/USB/artifact gates pass, visible-title gate fails; superseded by RC3; publication blocked**

## Physical result (2026-09-23)

The guarded flash and all five full readbacks passed. The Y2 reached responsive
Rockbox in about 29 seconds with no upper-right artifact. Screen timeout,
centre wake, power sleep/wake, USB-storage entry/exit, clean unplug and Rockbox
foreground persistence all passed.

The Rockbox title was not visibly presented, so RC2 is not a release candidate.
Current-boot logs prove why: dispatch completed at uptime 16.99, title was
authenticated at 19.21, but RC2's generic bounded-command poller imposed at
least one second on each of six already-successful cleanup commands. Cleanup
and its acknowledgment therefore completed only at 26.17, followed by the
deliberate one-second compositor settle and title-gate release at 27.20. The
native 2.5-second title dwell had already elapsed. This is a presentation timing
failure, not a Rockbox, Stock 3.2.0, USB, sleep or compositor-isolation failure.

## Purpose

RC1 restored the 28-second Rockbox boot and passed timeout, wake, sleep and the
complete USB-storage cycle, but exposed an upper-right artifact while the
Rockbox title was visible. The artifact cleared at the Rockbox root.

RC2 changes only that transition ordering. The presentation guard requests the
existing one-shot Stock cleanup after authenticating the current-boot Rockbox
title. A bounded route worker disables the five known Stock relaunch sources,
force-stops only `com.innioasis.y2`, and acknowledges the exact current boot.
The guard waits for that acknowledgment plus one bounded compositor-settle
second before revealing the still-authenticated title. The 45-second Rockbox
and 75-second global fail-open bounds remain independent of the acknowledgment.

## Frozen candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc2-TEST-ONLY.zip`
- SHA-256: `3b309c2e449bf5426daaacb52c5a9921a4d603b0f8c2241e79211af433872ac2`
- Fully read-back and physically tested RC1 base SHA-256: `580f10547b86aa0baa334c5b6e76a799c75eb41800c2dd4d4d7350f2df1d01e4`
- Writer manifest SHA-256: `d0cca63745186494632408cf284ee87cf6dca3de45d55d06fd29441358b955f9`
- Approval token: `Y2-V2-STOCK-320-RESET-RC2-3B309C2E`
- Device accessed during RC2 build/validation: **no**

Two complete RC2 builds produced the same package and manifest hashes.

## Exact delta and safety scope

Relative to RC1, only `boot.img` and `recovery.img` differ. Each ramdisk has
exactly two changed files:

- `sbin/y2v36route.sh`: current-boot cleanup request worker and acknowledgment;
- `sbin/y2v40routeguard.sh`: nonblocking request/ack presentation ordering.

The kernels, second stages, device trees and MTK wrappers are unchanged. LK,
logo, Stock 3.2.0 system, scatter, Rockbox runtime and all other files remain
exactly inherited from RC1.

The package writes exactly UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID. It does
not write preloader, MBR/EBR, NVRAM, cache, userdata, FAT, protected partitions
or MicroSD data. It performs no format, whole-USER erase or automatic retry.

## Offline evidence

`00_tools/validate_y2_beta_v25_stock_320_reset_rc2.py` passes the pinned RC1
base, ZIP/internal hashes, exact two-script delta, shell syntax, boot-ID-bound
bounded cleanup handshake, independent hard bounds, Stock 3.2 identity and
five-target safety contract.

`00_tools/run_y2_beta_v25_stock_320_reset_rc2_guarded_flash.py --offline`
passes. Execution requires the exact approval token and Y2 eMMC identity,
performs read-only MBR/EBR probes, rehashes extracted payloads, writes in
scatter order and fully reads back all five targets.

## Physical gate

Start powered off and unplugged. After the guarded writer completes all five
full readbacks, unplug, press the pinhole once, and cold boot with no buttons
held.

Require all of the following:

1. Spyce static logo first with the accepted initial haptic and timing.
2. Accepted animation timing with no prolonged spin, glitch, unexpected dim or
   repeated haptic.
3. A clean Rockbox title with no upper-right artifact.
4. Responsive Rockbox root at approximately 28 seconds and no later than 30.
5. No artifact at the root.
6. Screen timeout, centre wake and power sleep/wake pass.
7. USB storage mounts, turns off cleanly and returns to responsive Rockbox.
8. Unplug leaves Rockbox foregrounded.

Any artifact, missing title/root, animation beyond 30 seconds, fail-open,
power regression, USB regression or readback mismatch rejects RC2.

Do not test Stock routing until this complete Rockbox gate passes. Nothing in
this handoff authorizes publication, GitHub upload, Updater CE submission or
creation of `rom_y2.zip`.
