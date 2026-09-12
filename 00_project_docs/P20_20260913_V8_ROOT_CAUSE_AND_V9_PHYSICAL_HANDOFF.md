# P20 Beta V2.5 V8 Root Cause and V9 Physical-Test Handoff

Status: V8 physically failed but produced decisive internal evidence. V9 is a
deterministic, offline-qualified, state-preserving physical-test candidate. It
has not been flashed, is not a release candidate, and is not authorized for
publication.

## V8 physical result

With no MicroSD card installed, V8 showed the Spyce static logo and began the
animation at the expected times. The animation remained visible until about 60
seconds. At about 70 seconds the title surface glitched and upper-right
artifacts appeared. Rockbox root eventually appeared at about 80 seconds.
Screen sleep worked.

The complete internal-storage capture was copied byte-for-byte to:

`build-intermediates/beta-v2.5-v8-physical-20260913/RBOX_TEST_LOGS/87a21b52-a6f2-43f9-931f-36c91b27101b/`

Its host-side digest inventory is:

`build-intermediates/beta-v2.5-v8-physical-20260913/SHA256SUMS.txt`

## Proven cause

This was not an unexplained slow Rockbox launch. Stock 3.2.0's pristine-data
first boot spent roughly uptime 7 through 52 seconds scanning and optimizing
system packages. Android then launched `org.rockbox/.Y2FirmwareHomeActivity`
as HOME on its own. V8 waited for `sys.boot_completed=1`, then ran three
`pm enable` commands against components inside the already-running
`org.rockbox` package.

Android 4.4 treats those component-state calls as package changes. Logcat
records three `PACKAGE_CHANGED` sequences. The first, at Android wall-clock
`00:00:03.548`, immediately says `Force stopping org.rockbox` and kills the
foreground process. V8 then relaunched Rockbox, while its presentation guard
released the boot animation at uptime 66.22 solely because the old hard timer
expired. There was no authenticated title record at that release. That
combination explains the delayed root and exposed corrupt intermediate frame.

The earlier theory that the early dispatcher merely died before a late
framework restart was incomplete. V8's own package mutation caused the
foreground application kill.

## V9 correction

V9 is built from frozen V7 package SHA-256:

`70b58cebee84c0c93badfad2a1be1e7ae7d7cfc3fe4d873a936d45503e4d2e34`

It changes only `boot.img` and `recovery.img`. In each ramdisk the only changed
entries are:

- `sbin/y2v36route.sh`
- `sbin/y2v40routeguard.sh`

The correction is intentionally narrow:

- start the selected route as soon as Package Manager answers a real package
  query; do not wait for `sys.boot_completed`;
- never call `pm enable` or `pm disable` on `org.rockbox` during a Rockbox or
  Boot Settings startup;
- keep a bounded 90-second supervisor alive and make at most one nonblocking
  post-framework route reassert if no title has authenticated;
- never release the animation merely because a timer expired or an Activity
  start was accepted;
- release Rockbox presentation only for the current boot's authenticated title
  record, with a late fallback requiring a genuinely resumed Rockbox activity;
- remove V8's continuous logcat/dumpsys diagnostic workload;
- write only two small route/presentation summaries to internal shared storage,
  without enumerating or modifying user media.

V9 retains the accepted system broker after the title for Boot Settings and USB
behavior. The Stock-route isolation behavior is unchanged and only runs after
Stock is proven foreground.

## Exact V9 identity

Artifact:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v9-route-supervisor-TEST-ONLY.zip`

- Size: `361551302` bytes
- SHA-256: `ab76b7a4c4715f768b4ba0669d05d0393a6e9ded419c5a2f250cc15cf1214222`
- Members: top-level scatter, `lk.bin`, `boot.img`, `recovery.img`,
  `logo.bin`, `system.img`, manifest, and checksums
- Decoded ANDROID SHA-256, unchanged from V7:
  `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`
- Writer-manifest SHA-256:
  `82edeafc80652f9aa6c4035ccec02cd38c64f1d16968f3fc67862dc9e038efaa`
- Guarded writer binding SHA-256:
  `0cb78414fbab5ffe1e9494fb0fff17f6dfd5f3232eeee77b20b874ca444ec8d9`
- Guarded execution wrapper SHA-256:
  `ffd87c253b12d17cd8b2d6cd15f13ea9ccae3b8be40d84268ff61514875830bc`

Two consecutive builds produced the same package SHA-256. The focused
validator passes 41/41. Shell syntax and Python compilation pass. The guarded
offline plan rehashes every selected payload and permits exactly UBOOT,
BOOTIMG, RECOVERY, LOGO, and ANDROID writes with full readback of all five.
PRELOADER, partition tables, SEC_RO, CACHE, USRDATA, FAT/shared storage, and
protected device state are excluded. There is no format and no whole-USER
erase.

## Next physical sequence

The next test is the normal in-place update case and must use the exact V9
artifact and guarded execution wrapper above:

1. Power the Y2 off, turn USB off, disconnect it, and leave the MicroSD card
   out.
2. Start the locked V9 writer. Connect the powered-off Y2 only when prompted.
3. Require five successful writes and five full readbacks. Stop on any identity,
   range, partition-table, write, or readback failure.
4. Disconnect and pinhole-reset once, then cold boot with no buttons.
5. Record static-logo identity/timing, animation start, haptics, any glitches or
   upper artifacts, title time, Rockbox root time, and the display state at 90
   seconds.
6. Test root responsiveness, screen timeout, centre wake, and power sleep.
7. If USB is available after the boot, recover
   `/storage/sdcard0/y2_v25_v9_route_latest.txt` and
   `/storage/sdcard0/y2_v25_v9_presentation_latest.txt` before another firmware
   change.

A later clean-data recovery test is still required before publication. The
normal update test comes first because it represents an existing Stock 3.2.0
user and avoids conflating the updater with Android's one-time full dex pass.

## Publication boundary

Do not rename this artifact to `rom_y2.zip`, add it to a GitHub release, submit
it to the Community Firmware Directory, or expose it in Updater CE. Publication
remains blocked until the Mac and Windows updater workflows and the complete
Beta V2 boot/functional gates pass with one frozen publishable artifact.
