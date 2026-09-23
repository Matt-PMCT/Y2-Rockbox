# P20 Beta V2.5 Reset RC4 — Physical-Test Handoff

Date: 2026-09-23 (Australia/Sydney)

Status: **offline pass; one local physical test authorized; publication blocked**

## Purpose

RC3 produced a clean, responsive 29-second Rockbox root with working screen
timeout, centre wake and power sleep/wake, but its five sequential Package
Manager disables completed after the native Rockbox title dwell. RC4 preserves
the exact physically read-back RC3 package and changes only cleanup scheduling:

- launch the five independent Stock-component disables concurrently;
- retain a separate direct-wait three-second watchdog for every command;
- join and validate all five results;
- issue the single Stock force-stop only after all five results;
- publish the current-boot cleanup ACK only if every operation succeeds.

The presentation guard differs from RC3 only by build identity. Current-boot
authentication, fail-open bounds and stock-route behavior are unchanged.

## Frozen candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc4-TEST-ONLY.zip`
- SHA-256: `3c154a219b4e44da909ef29446b8aa64e91a12282a29d47dc21c6e65ac9c66a8`
- Physically read-back RC3 base SHA-256: `e2e9203c08893d5ec7c0131e174e1ad3ed7247e77a4f9838dd4880269a1a647a`
- Writer manifest SHA-256: `b0843d4cec9a6c42ead9dbabf83a231ea32d588a0e8232acf295b50c37ff72a6`
- Approval token: `Y2-V2-STOCK-320-RESET-RC4-3C154A21`
- Device accessed during build/validation: **no**

Two complete builds produced the identical package hash.

## Exact delta and safety scope

Relative to RC3, only `boot.img` and `recovery.img` differ. In each ramdisk,
only `sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` differ; the guard change
is identity-only. Kernels, device trees, wrappers, LK, logo, Rockbox runtime,
Stock 3.2.0 system and scatter are unchanged.

The guarded writer targets and fully reads back exactly UBOOT, BOOTIMG,
RECOVERY, LOGO and ANDROID. It does not write or erase preloader, partition
tables, NVRAM, cache, userdata, FAT, protected state or MicroSD data. There is
no format, whole-USER erase or automatic retry.

## Offline evidence

Focused validation passes package identity, deterministic rebuild, ZIP CRC,
internal hashes, exact two-script delta, shell syntax, five concurrent launches
followed by five joins/results before force-stop/ACK, independent three-second
watchdogs, exact Stock 3.2.0 identity, read-only filesystem check and the
five-target state-preserving scope. Both the pinned writer binding and physical
executor pass their offline boundary checks.

## Physical gate

Start powered off and unplugged. After all five write/readback pairs pass,
unplug, press the pinhole once and cold boot with no buttons held. Require:

1. Spyce static logo and initial haptic at accepted timing.
2. Animation starts at accepted timing without prolonged spin, glitch, dim or
   abnormal buzz.
3. Rockbox title appears visibly and cleanly, with no upper-right artifact.
4. Responsive Rockbox root appears at about 28 seconds and no later than 30.
5. Screen timeout, centre wake and power sleep/wake pass.
6. USB storage mounts, turns off cleanly and returns to Rockbox.
7. Unplug leaves Rockbox foregrounded.

Any missing/artifacted title, artifact at root or USB, root later than 30
seconds, animation loop, power regression, USB regression or readback mismatch
rejects RC4. Nothing here authorizes publication, upload, Updater CE submission
or creation of `rom_y2.zip`.
