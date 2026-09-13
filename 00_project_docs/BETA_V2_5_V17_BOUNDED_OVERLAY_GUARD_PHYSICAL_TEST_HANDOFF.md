# Beta V2.5 V17 Bounded-Overlay Guard Physical Test Handoff

Status: V16 was blocked offline; V17 is deterministic, offline-qualified, test-only, and not authorized for publication.

## Physical problem being corrected

V15 reached a clean, responsive Rockbox root in 28 seconds. Screen timeout and power sleep passed and no boot/root artifacts appeared. The native Rockbox title was consumed by the inherited two-second Stock-absence gate, and USB media broadcasts relaunched Stock 3.2's `StateBarService`, exposing upper artifacts.

V16 was not flashed. Independent review found that it left an inherited package-level `am force-stop com.innioasis.y2` in the Stock system broker and its disconnect rearm was insufficiently conservative.

## V17 correction

V17 changes only the two route/USB ramdisk scripts in `boot.img` and `recovery.img`, plus `/system/etc/y2_boot_route_broker.sh` in `system.img`.

- Title release requires two Stock-absence checks 500 ms apart, leaving roughly one second of the authenticated native title dwell visible.
- USB monitoring polls every 100 ms and targets only exact Stock process PIDs after rechecking `/proc/<pid>/cmdline`.
- Every suppression action requires the current boot ID, completed Android boot, physical/effective Rockbox route, current-boot dispatch acknowledgement, and current-boot suppression authority.
- The USB screen launches only after two consecutive Stock-absence checks.
- Suppression is capped at 12 kills per cable session and rearms only after five seconds of continuously observed physical disconnect.
- The Stock system broker's inherited package force-stop is replaced with the same current-boot, exact-PID cleanup boundary.

V17 does not disable or enable components, set package-stopped state, clear application data, mutate preferences, or touch CACHE, USRDATA, FAT/shared storage, the MicroSD card, preloader, partition tables, or protected ranges.

## Exact identity

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v17-bounded-overlay-guard-TEST-ONLY.zip`
- Package SHA-256: `b09addf481b2f4adc1f576b31e6fae627d33b9f05b7efa4ee3498b8c1c642531`
- Writer manifest SHA-256: `43c5993ff805846b10f429b769c32b106aaf25f66ff783d3215ac01892a5dfaa`
- Presentation guard SHA-256: `7feec7750bde465558e9cbb1234ebd1253d62d8f34354cdc8d97c6fdd10595d5`
- USB guard SHA-256: `e261dfbf31d90e8ae14f1f2e95786c3828fcd241649d8ce245892d39c4e3d261`
- System broker SHA-256: `f1ab9ba43c6fbe2934e1b6ab2e7997a8fd0c201cbabe414bd94660afde3b0e48`
- Decoded ANDROID readback SHA-256: `2a8e20c16c6ca2be37c82a0b6fac96497bac8dda272a1b2a52358a87d18ddbf7`
- Guarded writer binding SHA-256: `86e3f67165428edc5c82d285f8412af82adcba9afe004deea07596a95fff9b94`
- Guarded execution wrapper SHA-256: `fe810fe1ed328c5d0cea34f8e533ace1df6d972051273e7954347f1dd56072d8`
- Approval token: `Y2-V25-V17-BOUNDED-OVERLAY-B09ADDF4`

Two consecutive builds produced the same package and writer-manifest hashes. Focused validation passes 46/46. The guarded offline plan permits exactly UBOOT, BOOTIMG, RECOVERY, LOGO, and ANDROID, followed by five full readbacks. It performs no format or whole-USER erase, has zero protected-range overlaps, and does not write preloader. Wrong-token execution is rejected before device access.

## Next physical test

1. Turn USB storage off.
2. Power the Y2 off normally, unplug it, and press the pinhole once.
3. Run the exact hash-bound V17 guarded writer.
4. Connect the powered-off Y2 only when the writer reports that it is waiting.
5. Require five successful writes and complete readback/hash verification of all five targets.
6. Unplug and press the pinhole once.
7. Cold boot with no buttons. Record first-logo/haptic timing, animation timing, visible Rockbox title, root time, responsiveness, and artifacts.
8. Verify screen timeout, Centre wake, and Power sleep.
9. Turn USB on and connect. Require a clean USB screen with no upper artifact.
10. Turn USB off and require a clean Rockbox return. Unplug, verify Rockbox stays foreground, then power off normally.

Any boot artifact, USB artifact, animation glitch, lifecycle failure, writer/readback mismatch, or regression rejects V17. A brief visible title is desirable, but clean presentation and fast root remain the primary gates.

## Publication boundary

Do not rename this package `rom_y2.zip`, upload it, create a release, update a public manifest, or expose it through Updater CE. Publication remains blocked pending exact runtime and both-platform installer qualification.
