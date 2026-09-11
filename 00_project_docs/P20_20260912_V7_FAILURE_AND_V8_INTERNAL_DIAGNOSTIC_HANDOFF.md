# P20 Beta V2.5 V7 Failure and V8 Internal Diagnostic Handoff

Status: V7 physically failed from pristine Stock 3.2.0; V8 is an exact,
offline-qualified diagnostic image awaiting a controlled physical test. It is
not a release candidate and is not authorized for publication.

## What V7 proved

The exact V7 baseline was installed after a clean official Stock 3.2.0 restore,
with no MicroSD card fitted. Its static Spyce logo and animation began at the
expected times, but the animation continued for about 55 seconds, glitched, and
then exposed a black screen. Rockbox title/root never appeared.

While that failed boot was connected to the Mac, a bounded live check found no
ADB device and no Android, MediaTek, or Y2 USB identity in macOS USB enumeration.
The host evidence is retained locally at:

`build-intermediates/beta-v2.5-v7-live-failure-capture-20260912/`

V7 moved the route-dispatch services from `late_start` to `core`, but that is
insufficient. The route script can successfully launch Rockbox before Stock
3.2.0 completes its pristine-data framework reconciliation, then exit. A later
framework restart destroys that activity after its dispatcher is gone. The
presentation guard reaches its bounded release and exposes the empty surface.
This is the current evidence-backed hypothesis; V8 logging is required before
it is treated as physically confirmed.

## V8 diagnostic behavior

V8 is built from the frozen V7 package SHA-256:

`70b58cebee84c0c93badfad2a1be1e7ae7d7cfc3fe4d873a936d45503e4d2e34`

It changes only `boot.img` and `recovery.img`. In each ramdisk the exact changed
payloads are:

- `sbin/y2v36route.sh`
- `sbin/y2v54earlydiag.sh`

The route dispatcher now waits for final `sys.boot_completed=1`, bounded at 75
seconds, before applying package policy and launching the selected activity. It
does not automatically retry a failed launch. The early diagnostic logger runs
for 120 seconds and records properties every second plus bounded activity and
process snapshots every five seconds, logcat, final dmesg, route evidence, and
the existing V81 debug text files.

Primary root-owned logs are written beneath:

`/data/local/tmp/Y2_V25_DIAG/<boot-id>/`

They are mirrored to the dedicated user-readable internal-storage directory:

`/storage/sdcard0/RBOX_TEST_LOGS/<boot-id>/`

The logger does not enumerate, alter, move, or delete user music. It uses
temporary files followed by rename for mirror updates. No MicroSD card is
required.

## Exact diagnostic identity

Artifact:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v8-diagnostic-TEST-ONLY.zip`

- Size: `361554860` bytes
- SHA-256: `4e48abbd41a0a20b286e838b9f79de633fc7b8f4c30bf8a90bcec7fa7e9ef6bb`
- Decoded ANDROID SHA-256, unchanged from V7:
  `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`
- Guarded writer manifest SHA-256:
  `e8eae24d3b6a16cb53035c5e9e678ceccb85e7c9929b678c2e182ddf58259eb1`
- Execution wrapper SHA-256:
  `e88731adf1f29f1d490e8ff0986ac9c7f5d3e9c81ddbc24fe79718e68116dbf7`

Two independent builds produced the same package bytes. The focused validator
passes `30/30`; shell syntax and Python compilation pass. The guarded offline
plan rehashes all payloads and permits exactly UBOOT, BOOTIMG, RECOVERY, LOGO,
and ANDROID writes/readbacks. PRELOADER, partition tables, SEC_RO, CACHE,
USRDATA, FAT/shared storage, and protected device state are excluded. There is
no format or whole-USER erase.

## Controlled physical sequence

The existing failed V7 installation cannot qualify V8 because its userdata has
already passed through part of a first boot. The next test must be:

1. Use the separately locked twelve-target official Stock 3.2.0 restore. This
   recreates the pristine internal firmware/data baseline while preserving FAT
   shared storage.
2. Do not boot Stock after the restore.
3. While the device is still powered off, install the exact V8 diagnostic with
   the hash-bound five-target writer.
4. Cold boot once with no buttons and no MicroSD card. Record first logo,
   animation start, every haptic, any artifacts, Rockbox title/root time, and
   the final display state at 90 seconds.
5. Recover `RBOX_TEST_LOGS` from internal storage before any further firmware
   change. If the first boot fails and USB is unavailable, pinhole-reset and
   allow one recovery boot solely to expose internal storage.

Stop immediately on any writer identity/range/readback failure. A visually
successful boot is not enough: the internal diagnostic evidence must be
captured and reviewed before producing a release candidate.

## Publication boundary

V8 is diagnostic-only. Beta V2.5 remains blocked from GitHub releases, the
Community Firmware Directory, Updater CE, and any `rom_y2.zip` route until a
separate publishable candidate passes clean-state Mac and Windows workflows and
the mandatory updater safety gate.
