# Beta V2.5 V13 Physical Test Handoff

Status: local physical test only. Publication is blocked.

## Purpose

V12 reached Rockbox while Android User 0 was still `BOOTING`. The observed
`sys.boot_completed` value was empty and `mBootCompleted=false`, which explains
the failed screen sleep and empty USB mass-storage LUN even though Rockbox was
visible.

V13 restores the physically accepted Beta V2 ordering:

1. Publish the selected route without launching an activity.
2. Wait for `sys.boot_completed=1` and the Rockbox route receiver.
3. On the Rockbox route, also require a writable `/storage/sdcard0`.
4. Only then dispatch the router HOME activity.
5. Retain the byte-identical V12 authenticated presentation guard.

No Stock 3.2 system payload, Rockbox APK, native library, USB policy, logo, or
boot animation was changed from V12. Only `sbin/y2v36route.sh` in `boot.img`
and `recovery.img` differs.

## Locked Candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v13-post-boot-dispatch-TEST-ONLY.zip`
- Package SHA-256: `118b349459176addd9430ab058b68a57be6857c7f280689cc48ac8e398d64f17`
- Writer manifest SHA-256: `66dd5f6bea0503d6de82f4d5d6fbbb7b34df7dd75db187506b3d9d35b530a946`
- Approval token: `Y2-V25-V13-POST-BOOT-DISPATCH-118B3494`

The guarded writer performs exactly five writes and five full payload
readbacks in this order: UBOOT, BOOTIMG, RECOVERY, LOGO, ANDROID. It does not
write the preloader, partition tables, cache, userdata, or user-media FAT
partition, and it performs no format or whole-USER erase.

## Completed Offline Gates

- Deterministic rebuild reproduced the package and manifest hashes.
- Static validator passed 52/52 checks.
- ZIP CRC, internal checksums, route ordering, shell syntax, image isolation,
  five-target policy, and publication block all passed.
- Offline execution plan passed.
- Wrong-token execution was rejected before device access.

## Physical Gate

Start with the Y2 powered off, unplugged, and without a MicroSD card. Run only
the locked guarded execution wrapper. After its five readbacks pass, unplug and
press the pinhole once, then cold boot normally.

Before accepting the boot, capture and prove:

- `sys.boot_completed=1`
- `mBootCompleted=true`
- User 0 is no longer `BOOTING`
- the route log records readiness acceptance before initial dispatch

Then physically verify the V2 gates: correct Spyce-first sequence and timing,
no upper artifacts or animation glitch, responsive Rockbox root, screen
timeout, centre wake, power sleep, and USB storage on/off return. Any failure
keeps V13 test-only and blocks publication.
