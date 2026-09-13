# Beta V2.5 V16 USB-Overlay Guard Physical Test Handoff

Status: V15 boot/runtime substantially passed but USB presentation failed; V16 is deterministic, offline-qualified, test-only, and not authorized for publication.

## V15 physical result and root cause

Boot ID `f04f2092-c2d7-4b72-bc97-db9e473dd580` reached a clean, responsive Rockbox root in 28 seconds. Screen timeout and power sleep passed. No upper artifacts appeared at root. The title was not visibly held, and plugging in USB exposed upper artifacts.

The internal timeline explains both observations:

- Rockbox title authenticated at uptime 20.14 seconds.
- The exact hidden Stock PID was killed at 20.36.
- V15's one-second absence checks completed at 21.46 and 22.59.
- Presentation released at 22.69, after consuming Rockbox's 2.5-second native title dwell.
- USB media broadcasts repeatedly relaunched `com.innioasis.y2`; each relaunch started the Stock `StateBarService` before the inherited one-second package-level guard reacted.

The USB artifact is therefore a briefly exposed Stock vendor window, not Rockbox framebuffer corruption.

## V16 correction

V16 changes exactly two ramdisk scripts in `boot.img` and `recovery.img`; all other payloads, including Stock 3.2.0 `system.img`, remain byte-identical to V15.

1. `sbin/y2v40routeguard.sh` retains two Stock-absence checks but runs them 500 ms apart. This preserves the safety gate while leaving approximately one second of the authenticated Rockbox title dwell visible.
2. `sbin/y2v39usbguard.sh` polls every 100 ms during an authenticated Rockbox USB session and kills only exact `com.innioasis.y2` or colon-suffixed process PIDs.
3. Every PID kill revalidates the current `/proc` boot ID, completed Android boot, effective Rockbox route, current-boot dispatch acknowledgement, and current-boot Stock-suppression acknowledgement.
4. USB monitoring is bounded to 12 PID kills per cable session and rearms only after ten stable disconnected polls.
5. The USB activity launch is non-blocking with respect to lifecycle completion, so process monitoring does not pause during the media-broadcast burst.

V16 never uses `am force-stop` in its new USB guard, never disables/enables Stock components, never clears app data, and never writes CACHE, USRDATA, FAT/shared storage, the MicroSD card, preloader, partition tables, or protected ranges.

## Exact identity

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v16-usb-overlay-guard-TEST-ONLY.zip`
- Package SHA-256: `efda0da2e15f0e4e09c6882ac57d08499278dea9d3cd21e98b90a798f348cb13`
- Writer manifest SHA-256: `20bcabb023af44db42cf6d3911695c433990ed46a13a0005df18c1b2d3e0dc04`
- Presentation guard SHA-256: `8eaec6eab6b6cdbd4023038649a77240dc54801c87ac22f9b9e66bf4699feff1`
- USB guard SHA-256: `b54fe231a3278468448f74fae1ded4b330187de524937d9a6a5479da68b0164f`
- Guarded writer binding SHA-256: `15302c87109fe896fc4d490d0ff856040f1c9589a8e0c474dbacfae84d8f4ef8`
- Guarded execution wrapper SHA-256: `8564acae4a2ea13ba771f455428adf50ed9f9d2c264ab3a70a4cd1716c14fa1c`
- Approval token: `Y2-V25-V16-USB-OVERLAY-EFDA0DA2`
- Decoded ANDROID readback SHA-256, unchanged: `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`

Three consecutive builds produced the same package and writer-manifest hashes. Focused validation passes 45/45. The guarded offline plan permits exactly UBOOT, BOOTIMG, RECOVERY, LOGO, and ANDROID, with five full readbacks, no format, no whole-USER erase, and zero protected-range overlaps.

The mandatory updater safety gate remains acknowledged at document commit `eb3af6da5f07e191971e7cd2e2046e0a205cebd5`, SHA-256 `70ae0ba0f62e603d4324d9df2a271b2baf9b4263e2c2411436c361bcf742963b`. This package is Class A development-writer test input only; it is not an Updater CE or `rom_y2.zip` approval.

## Next physical test

1. Turn USB storage off.
2. Power the Y2 off normally, unplug it, and press the pinhole once.
3. Run the exact hash-bound V16 guarded writer.
4. Connect the powered-off Y2 only when the writer reports that it is waiting.
5. Require five successful writes and complete readback/hash verification of all five targets.
6. Unplug and press the pinhole once.
7. Cold boot with no buttons and record logo/haptic timing, animation timing, Rockbox title visibility, root time, responsiveness, and any artifact.
8. Verify screen timeout, Centre wake, and Power sleep.
9. Turn USB on and connect. Require a clean USB screen with no upper artifact.
10. Turn USB off, require a clean Rockbox return, unplug, verify Rockbox remains foreground, then power off normally.

Any boot artifact, USB artifact, animation glitch, lifecycle failure, writer/readback mismatch, or regression rejects V16. A brief-but-visible title is preferred; root speed remains more important than extending title duration.

## Publication boundary

Do not rename this package `rom_y2.zip`, upload it, create a release, update a public manifest, or expose it through Updater CE. Publication remains blocked pending exact runtime, package, macOS installer, and Windows installer qualification.
