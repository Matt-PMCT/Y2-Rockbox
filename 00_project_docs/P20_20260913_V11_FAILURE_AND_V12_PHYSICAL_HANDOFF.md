# Beta V2.5 V11 failure and V12 physical handoff

Date: 2026-09-13 (Australia/Sydney)

Status: V11 rejected. V12 is a local physical-test candidate only. Publication remains blocked.

## V11 physical result

V11 reached a responsive Rockbox root in approximately 25 seconds, but the
animation transition glitched, screen timeout failed, and USB mass storage did
not present. This is a release-gate failure even though the root UI appeared.

The current-boot logs bind the failure to boot ID
`e955f1d0-a079-4551-8433-952c69dfd6c5`:

- authenticated title release: uptime 19.45 seconds;
- deferred Stock isolation began: uptime 27.31 seconds;
- `BootCompletedReceiver`, `SDReceiver`, `PlayControllerReceiver`,
  `SplashActivity`, and `MainActivity` were disabled;
- `com.innioasis.y2` was force-stopped;
- isolation ended: uptime 32.04 seconds;
- supervisor ended with `boot_complete_grace=0`.

Live readback later proved `sys.boot_completed` empty,
`mBootCompleted=false`, and an empty USB mass-storage LUN backing file. The USB
gadget itself was configured as `mass_storage,adb`; therefore USB init was not
the independent fault. Android had been prevented from completing boot. That
also explains why PowerManager retained forced-awake display state and ignored
the configured timeout.

Re-enabling the five components after the running boot was already stalled did
not resume the missed boot sequence. It did restore their persistent state for
the next boot and removed V11's isolation marker.

## V12 correction

V12 keeps V11's independent native Binder-service readiness and the accepted
early Rockbox dispatch, but restores the proven bridge ordering:

1. Never disable or force-stop Stock on Rockbox or Boot Settings routes.
2. If the exact V11 isolation marker exists, re-enable only the five components
   V11 changed before route dispatch, then remove the marker.
3. Release presentation immediately after twice validating the protocol-v3,
   current-boot title record. The accepted native Rockbox build retains its
   own 2.5-second title hold; V11's added one-second guard delay is removed.
4. Keep the supervisor alive until real `sys.boot_completed=1` remains stable
   for five seconds.
5. Reassert the authenticated destination at most once, and only if it lost
   foreground after boot completion.
6. Make no USB-specific change until the accepted USB path is retested after
   genuine boot completion.

The V12 payload delta from frozen Stage1 V7 remains limited to
`sbin/y2v36route.sh` and `sbin/y2v40routeguard.sh` in `boot.img` and
`recovery.img`. Kernel, LK, logo, Stock 3.2 system, accepted Beta V2 Rockbox
APK/native core, partition tables, userdata, FAT, cache, preloader, and user
media are unchanged.

## Locked candidate

Package:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v12-real-boot-completion-TEST-ONLY.zip`

SHA-256:

`230553ddff394e242a40ca0778428ed786d9c794d7cb0220bc2ee88f4e246e42`

Writer manifest SHA-256:

`56a961aa20462a9bfd99a5c65eb146ea150e9798cbc64f09e0dddca9529a0aaf`

Two independent builds reproduced both hashes byte-for-byte. Focused offline
validation passes 55/55 checks. The archive contains eight top-level members
and exactly five enabled targets: UBOOT, BOOTIMG, RECOVERY, LOGO, ANDROID.

## Next physical gate

1. Flash the exact V12 archive using its hash-bound guarded writer.
2. Cold boot without a MicroSD card.
3. Require prompt SPYCE static logo and first-life haptic.
4. Require animation start at the accepted Beta V2 timing, with no dimming,
   glitch, black interval, restart, or upper-right artifacts.
5. Require a visible complete Rockbox title and a clean responsive root near
   the 27-28 second primed-data baseline.
6. Require screen timeout, centre wake, and short-Power sleep/wake.
7. Require USB storage on, host visibility, clean USB off return, and clean
   unplug while Rockbox stays foreground.
8. Read the V12 boot-ID logs from `/data/local/tmp/Y2_V81_DEBUG` over ADB and
   require `result=real-boot-completion-observed`.
9. Repeat a cold boot before qualifying Stock 3.2 and cross-platform updater
   paths.

Do not publish, create `rom_y2.zip`, create a GitHub release, or update the
public updater manifest until all physical and cross-platform gates pass.
