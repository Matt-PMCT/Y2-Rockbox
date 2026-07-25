# Y2 V79 First-Boot `Rockbox Starting...` Finding

Date: 2026-07-25

## Physical result

- The first no-button boot immediately after flashing V79 remained on the
  `Rockbox Starting...` route shield until the tester used the three-second
  power-off.
- The second no-button boot showed the same shield for about four seconds and
  then entered Rockbox normally.
- V78 showed the same first-post-flash-only pattern.

## Evidence preserved

The complete V79 SD evidence was copied to:

`E:\Y2-RockBox-evidence\v79-partial-first-boot-loop-second-pass-20260725`

The `Y2_V79_DEBUG` copy contains 102 files and 25,120,643 bytes. A
source-versus-copy SHA-256 comparison found zero missing files, zero extra
files and zero mismatches.

Failed first boot ID:

`1a50ddd8-f971-4794-b0c9-092693c01a07`

Successful second boot ID:

`bcf7367c-a57a-4db2-9626-3880ef97a2a9`

## Confirmed immediate cause

This was not a Rockbox native crash. Rockbox was never launched on the failed
boot.

On the failed first boot:

- the Rockbox package/route receiver did not become available until uptime
  28.60 seconds;
- primary and secondary storage were still unavailable;
- `sys.boot_completed` remained empty;
- root then invoked the HOME router too early;
- `am start -W` took 28.344 seconds to return;
- Android was still running its first-post-flash `PRE_BOOT_COMPLETED` upgrade
  work and storage/media initialization;
- the HOME router displayed the owned route shield;
- `Y2RouteShieldService` correctly refused to start `RockboxActivity` while
  `sys.boot_completed` was empty;
- all captured foreground samples through uptime 104 seconds remained
  `Y2FirmwareHomeActivity`.

The visible text therefore looked like a Rockbox startup loop, but it was the
Android route shield waiting forever for a boot-completion condition that the
first-post-flash boot had not reached.

On the successful second boot:

- package manager, route receiver, both storage volumes and
  `sys.boot_completed=1` were all ready by uptime 19.40 seconds;
- root dispatch returned in about three seconds;
- `RockboxActivity` was already resumed at the first outcome sample;
- resource extraction completed and the single V79 framebuffer produced its
  first frame normally.

The roughly four-second shield on the successful boot is therefore normal
Rockbox process/resource startup. It is distinct from the failed first-boot
wait.

## Design fault to fix in V80

The root route script currently treats package/activity service availability
plus receiver registration as sufficient readiness. Its own diagnostic text
explicitly says storage is not a dispatch blocker. That is too early on the
first boot after flashing.

V80 must separate the two jobs:

1. Apply the exclusive HOME/Stock component gate early so Stock can never
   become foreground.
2. Keep that gate passive while Android performs first-post-flash migration.
3. Do not dispatch the authenticated HOME/router until real
   `sys.boot_completed=1` and primary storage is mounted, readable and
   writable.
4. Add a bounded post-completion reassert/watchdog so failure cannot leave an
   indefinite `Starting...` screen.
5. Preserve the V79 single-framebuffer behavior.

There is also a separate diagnostic/watchdog defect to fix: the V79 root guard
for the failed boot timed out after 90 seconds with an empty effective route
even though the route script later produced a valid Rockbox dispatch signal.
V80 must pass the authenticated route directly or retain the per-boot route
file until every helper has acknowledged it.

## Test disposition

Continue the remaining V79 tests without reflashing. Treat the first
post-flash loop as captured and reproducible. If a later ordinary no-button
reboot, after the successful second boot, also remains on `Starting...`, that
is a separate regression and should end the V79 test immediately for another
SD capture.
