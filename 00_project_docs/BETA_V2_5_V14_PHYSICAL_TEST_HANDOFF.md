# Beta V2.5 V14 Physical Test Handoff

Status: local physical test only. Publication is blocked.

## Purpose

V13 fixed the clean-Stock routing failure. Live evidence from its physical boot
proved `sys.boot_completed=1`, `mBootCompleted=true`, User 0 `RUNNING`, a
responsive Rockbox root, working screen timeout and power sleep, and a valid
USB mass-storage LUN with a clean return to Rockbox. Normal power-off also
worked.

V13 still failed the presentation gate because transient upper-edge artifacts
appeared at the animation-to-Rockbox handoff. Its final Rockbox title was
authenticated at uptime 19.22 seconds and the animation was released at 19.28
seconds, leaving only about 60 ms for the compositor. Clean accepted evidence
allowed at least about 654 ms.

V14 changes only `sbin/y2v40routeguard.sh` in `boot.img` and `recovery.img`:

1. Authenticate the protocol-v3 final-title record for the current boot and
   Rockbox route, as in V13.
2. Wait exactly 750 ms using `/system/bin/toolbox usleep 750000`.
3. Revalidate the unchanged physical route, effective Rockbox route, dispatch
   boot ID, and complete current-boot title record.
4. Release the animation only if every revalidation succeeds.

The fixed delay is 96 ms beyond the clean 654 ms observation while retaining
1.75 seconds of the native 2.5-second title hold. V13 routing, Stock 3.2,
Rockbox APK/native code, USB behavior, power behavior, logo, and animation are
unchanged.

## Locked Candidate

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v14-title-settle-TEST-ONLY.zip`
- Package SHA-256: `7008f885d6ee28b2b23f9a413532dd94d78e893bcc02c6e67f13ecd0703030a4`
- Writer manifest SHA-256: `740a936e6cf77818c88b02827176a237f494f421b745f6505442cbf2cbcf7cb3`
- Presentation guard SHA-256: `658e9af126a73d864ffeb6c3cafb7b198beeb4d32eab5ac9feb0101f17227f16`
- Guarded writer SHA-256: `a17f166e90b22e959ebcf0eba61f721960c750c9b803cc5d1d5439c785917478`
- Execution wrapper SHA-256: `86f598f3837534c1860551bcb3374e4f9d31f025e39a52590647e78bbaa0788a`
- Approval token: `Y2-V25-V14-TITLE-SETTLE-7008F885`

The guarded writer may write exactly UBOOT, BOOTIMG, RECOVERY, LOGO, and
ANDROID, followed by a full readback of each payload. It must not write the
preloader, partition tables, cache, userdata, or user-media FAT partition, and
must not format or erase the whole USER region.

## Offline Gates

Before device access, require all of the following:

- deterministic rebuild reproduces the locked package and manifest hashes;
- ZIP CRC, internal checksums, shell syntax, exact five-target scatter policy,
  V13 delta isolation, and the publication block pass;
- the V14 validator passes every check;
- the offline writer plan passes; and
- a wrong approval token is rejected before device access.

## Physical Gate

Starting state after V13 debrief: Y2 powered off, unplugged, pinhole pressed,
and no MicroSD card installed.

After the five writes and five full readbacks pass, unplug the Y2 and press the
pinhole once. Cold boot normally and verify all gates:

1. Spyce static logo appears first with the initial haptic.
2. Animation starts at the accepted V2 timing.
3. No upper-edge artifacts, animation glitch, unexpected dim, or repeated
   haptic occurs.
4. Rockbox title and responsive root appear at accepted V2 timing, targeting
   roughly 28 seconds.
5. Screen timeout, centre wake, and power-button sleep work.
6. USB storage turns on, exposes storage, turns off, and returns cleanly to
   Rockbox.
7. The Y2 remains in Rockbox after unplugging and powers off normally.

Any failure keeps V14 test-only and blocks publication.
