# Y2 V82 Settings Commit Build and Test

Date: 2026-07-26 (Australia/Sydney)

Status: physical release gate failed; V82 is rejected and must not be released

Superseded restart handoff:
`00_project_docs/Y2_V82_PHYSICAL_FAILURE_AND_V83_PLAN.md`

## Artifact

```text
build-intermediates/y2-v82-settings-commit.zip
size=366,779,768 bytes
SHA-256=BDA35D7C730F6228717626848ACA79E01CA5DDAB8F03F22F29544B77756C0073
```

## V81 physical result

V81 is the closest build yet to release specification. Its normal Rockbox,
stock, Boot Settings, animation, controls, power, USB, and theme behaviour are
retained. The remaining failure was a Boot Settings save request:

```text
request_id=37548
no_button=stock
volume_up=rockbox
volume_down=settings
```

The app submitted the request and waited for 15 seconds. The session-long root
broker was alive and checked the request every second, but logged an empty
request ID and rejected an invalid permutation each time. The app therefore
never received a matching response and restored its controls after the timeout.

The preserved guard log proves the failure was not route gating or a dead
broker:

```text
settings_broker=received request_id= route=settings
settings_broker=rejected request_id= reason=invalid-permutation
```

The app creates its request in
`/data/data/org.rockbox/files/y2_boot_routes.request` with private mode and app
ownership. The V81 `init_shell` broker attempted to read and replace that file
directly across the package-UID boundary. It could see the inode but could not
consume or acknowledge its contents.

## V82 correction

V82 uses Android's installed `/system/bin/run-as` command to perform only the
private-mailbox operations as the debuggable `org.rockbox` package UID:

- `run-as org.rockbox cat` stages the complete atomic request into the
  root-owned debug directory;
- the root broker validates the request and atomically writes/rereads
  `/data/system/y2_boot_routes.conf` as before;
- `run-as org.rockbox sh` atomically replaces the private request with the
  matching acknowledgement;
- request copies, response payloads, the app mailbox, and the persisted map
  retain private `0600` modes;
- no permissive SELinux mode or world-writable path is introduced;
- the direct V81 method remains only as a compatibility fallback.

## Change boundary

Exactly two partitions differ from the physical V81 package:

```text
boot.img
recovery.img
```

Within each ramdisk, exactly one payload differs:

```text
sbin/y2v40routeguard.sh
```

Every other partition is byte-identical to V81, including:

```text
preloader, MBR/EBRs, LK, secro, logo, system, cache, userdata
Rockbox APK and native libraries
boot animation and haptic implementation
route selection and USB scripts
themes, key layouts and playback resources
boot and recovery kernels and MediaTek labels
```

The unchanged app and support collector retain V81 diagnostic filenames.
V82 is identified inside the guard log as
`build=y2-v82-settings-commit`.

## Offline validation

Dedicated validation passed 13/13 checks and the generic Y2 package validator:

- ZIP CRC, exact members and SHA-256;
- exact boot/recovery-only partition delta;
- exact V81 bytes for every other partition;
- route-guard-only ramdisk payload delta;
- unchanged kernels and MediaTek labels;
- identical guard in boot and recovery;
- POSIX shell syntax;
- required `run-as` read and atomic response paths;
- installed `run-as` mode/SELinux label and the debuggable Rockbox app
  dependency;
- retained private modes;
- no `0666`, `0777`, permissive SELinux, or `setenforce 0`;
- retained validation, atomic map write/reread, acknowledgement and reboot order;
- package instructions for the desired remap, invalid-map edge case, fixed
  fastboot route, and regression checks.

Reports:

```text
Progress logs/v82-offline-validation/validation.json
Progress logs/v82-offline-validation/validation-summary.txt
Progress logs/v82-offline-validation/v82-generic-validation.md
Progress logs/v82-offline-validation/v82-generic-validation.json
Progress logs/v82-offline-validation/v82-reproducibility.txt
```

## Physical release gate

1. Flash the complete V82 package with **Download Only**. Never use Format All.
2. Boot with Volume Down and require the direct Boot Settings handoff.
3. Set:

   ```text
   No button = Y2 Stock
   Volume Up = Rockbox
   Volume Down = Boot Settings
   ```

4. Select Save. Require `Saving...`, then `Saved - restarting...`, followed by
   an automatic restart within 20 seconds.
5. Cold boot with no button and require stable Y2 Stock.
6. Cold boot with Volume Up and require stable Rockbox.
7. Cold boot with Volume Down and require Boot Settings.
8. Save the same map again. Require the same acknowledgement and restart,
   proving idempotence.
9. Attempt a duplicate assignment. Save must be blocked locally and the prior
   map must remain intact.
10. Cold boot while holding both volume buttons and require the fixed fastboot
    safety route.
11. Recheck Rockbox playback, OneBitMono width, five sleep/centre-wake cycles,
    three-second power, USB export/safe-eject/return, and theme persistence.
12. Power off, remove the diagnostic microSD, and preserve the complete
    V81-named debug folder plus root marker files.

The decisive guard sequence must use one non-empty request ID:

```text
settings_broker=received ... transport=run-as
settings_broker=verified ...
settings_broker=acknowledged ... status=ok
settings_broker=reboot ...
```

Any timeout, empty request ID, `request-access-failed`, response write failure,
old mapping, missing automatic restart, stock overlay, power regression, or USB
regression is a release stop.
