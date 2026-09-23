# P20 Beta V2.5 Reset RC3 — Physical-Test Handoff

Date: 2026-09-23 (Australia/Sydney)

Status: **physical runtime pass except title visibility; superseded by RC4; publication blocked**

## Physical result

The guarded five-target write and every full readback passed. The cold boot
reached a responsive, artifact-free Rockbox root at 29 seconds. Screen timeout,
centre wake and power sleep/wake all passed. The Rockbox title was not visible,
so RC3 is not a release candidate.

The captured current-boot timeline isolates the remaining issue:

- route start: uptime 4.76;
- Android boot complete: 15.96;
- Rockbox dispatch accepted: 18.01;
- cleanup began: 18.07;
- authenticated title requested: 20.23;
- five sequential `pm disable` calls plus force-stop completed: 23.28;
- presentation release: 23.35.

RC3 removed the artificial polling and compositor delays, but the five real
Package Manager command startups still consumed about five seconds. The native
title dwell ended before the isolation ACK. RC4 therefore changes only those
five independent disables to concurrent execution, joins and validates all
five results, and retains force-stop last plus ACK-on-total-success.

## Purpose

RC2 passed boot timing, artifact removal, power behavior and the complete USB
cycle, but its cleanup timing hid the Rockbox title. RC3 preserves RC2's exact
payload and isolation scope while removing that artificial delay:

- the current-boot cleanup request is armed immediately after successful
  Rockbox/settings dispatch;
- completed cleanup commands return immediately instead of waiting for the
  generic one-second polling interval;
- every command retains an independent three-second watchdog;
- the extra one-second post-ack settle is removed;
- current-boot title authentication and the independent 45/75-second fail-open
  bounds remain unchanged.

## Frozen candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-reset-rc3-TEST-ONLY.zip`
- SHA-256: `e2e9203c08893d5ec7c0131e174e1ad3ed7247e77a4f9838dd4880269a1a647a`
- Physically tested RC2 base SHA-256: `3b309c2e449bf5426daaacb52c5a9921a4d603b0f8c2241e79211af433872ac2`
- Writer manifest SHA-256: `38b628972fc62cc9c3bf2886163470b99ce3d097f265bf9b109816cb1dd9d531`
- Approval token: `Y2-V2-STOCK-320-RESET-RC3-E2E9203C`
- Device accessed during RC3 build/validation: **no**

Two complete builds produced identical package and writer-manifest hashes.

## Exact delta and safety scope

Relative to RC2, only `boot.img` and `recovery.img` differ. In each ramdisk,
only `sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` differ. Kernels, device
trees, wrappers, LK, logo, Rockbox runtime, Stock 3.2.0 system and scatter are
unchanged.

The package writes and fully reads back exactly UBOOT, BOOTIMG, RECOVERY, LOGO
and ANDROID. It does not write or erase preloader, partition tables, NVRAM,
cache, userdata, FAT, protected state or MicroSD data. There is no format,
whole-USER erase or automatic retry.

## Offline evidence

The focused validator passes package identity, deterministic inventory,
internal hashes, exact two-script delta, shell syntax, Stock 3.2.0 identity,
five-target scope and manifest safety. Its executable watchdog test proves the
successful-command path returns in under one second and a hung command returns
124 at the three-second bound. The pinned guarded writer and physical executor
both pass offline planning.

## Physical gate

Start powered off and unplugged. After the guarded writer completes all five
full readbacks, unplug, press the pinhole once, and cold boot with no buttons
held. Require:

1. Spyce static logo and initial haptic at accepted timing.
2. Animation starts at accepted timing and does not spin, glitch, dim or buzz
   abnormally.
3. Rockbox title is visibly clean, with no upper-right artifact.
4. Responsive Rockbox root appears at about 28 seconds and no later than 30.
5. Screen timeout, centre wake and power sleep/wake pass.
6. USB storage mounts, turns off cleanly and returns to Rockbox.
7. Unplug leaves Rockbox foregrounded.

Any missing or artifacted title, artifact at root/USB, root later than 30
seconds, animation loop, power regression, USB regression or readback mismatch
rejects RC3. Nothing here authorizes publication, upload, Updater CE submission
or creation of `rom_y2.zip`.
