# Beta V2.5 V15 Overlay-Quiesce Physical Test Handoff

Status: V14 physically rejected; V15 is deterministic, offline-qualified, test-only, and not authorized for publication.

## V14 physical finding

Boot ID `8f1e0ca8-decb-423c-8c41-ebebf7a39017` reached responsive Rockbox root in approximately 25 seconds. Screen timeout and USB storage worked, but upper-right artifacts appeared with the Rockbox title and persisted into the root UI.

The evidence fixes the cause:

- the on-device panel showed the artifacts while a simultaneous 480x360 Android `screencap` was pixel-clean;
- logcat records Stock 3.2 `Y1Application` starting `com.innioasis.y1.service.StateBarService`;
- the USB broker later removed `com.innioasis.y2` and WindowManager recorded the vendor window death;
- Rockbox APK, native framebuffer library, bootanimation, SurfaceFlinger/display libraries, LK, and logo match their accepted Beta V2 counterparts.

Therefore the artifact is a separate Stock vendor overlay exposed when bootanimation is removed, not a corrupt Rockbox framebuffer. V14's `toolbox usleep 750000` also lasted only about 50 ms, but delay alone cannot remove a live vendor window.

Preserved evidence is under:

`build-intermediates/beta-v2.5-v14-physical-artifacts-20260913/`

The decisive clean framebuffer capture is `v14-rockbox-artifact.png`, SHA-256 `a5246dc6470153af3ef7987b70e2704e3e5efb5742c18d31610c90df4434eae7`.

## V15 correction

V15 changes only `sbin/y2v40routeguard.sh` inside `boot.img` and `recovery.img`:

1. Wait for the existing protocol-v3, current-boot authenticated Rockbox title.
2. Keep bootanimation covering the panel.
3. Send `kill -9` only to an exact `com.innioasis.y2` or colon-suffixed child PID on the Rockbox route; never set Android's persistent package-stopped state.
4. Require the Stock process to remain absent for two consecutive one-second checks, with at most eight attempts.
5. Publish a current-boot suppression property.
6. Revalidate physical route, effective Rockbox route, dispatch boot ID, suppression boot ID, process absence, and title record.
7. Release presentation only after all checks pass.

V15 has one global eight-attempt budget. It revalidates the current boot, route, dispatch, and authenticated title before every process kill and cannot restart the budget after exhaustion. It does not force-stop a package, disable or enable package components, clear app data, format storage, erase USER, alter the Stock route, or touch internal shared storage or the MicroSD card.

## Exact identity

- Package: `build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-v15-overlay-quiesce-TEST-ONLY.zip`
- Package SHA-256: `80c72963892a4cb747b648554ccd3cd4fc3bc7ff93bae7cb32a6b554c605cdfc`
- Writer manifest SHA-256: `ed4d0a76358c6476e764217b93520ab45a63389d22097e16f46db246a8f73d7e`
- Presentation guard SHA-256: `1eae743198ea1ba9417c051c2d7cda25aa0f7c036d76e340fad987bd429ce3c7`
- Guarded writer binding SHA-256: `ee6387cd789b5ccdefcecfec0e2cf4207b6ede4a339db679dfecfc87bb063017`
- Guarded execution wrapper SHA-256: `263476f530ec7e9f9c6fd76ed695128f094d3a4987df782ec1789ee72eca94b4`
- Approval token: `Y2-V25-V15-OVERLAY-QUIESCE-80C72963`
- Decoded ANDROID readback SHA-256, unchanged: `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`

Two consecutive builds produced the same package hash. Focused validation passes 61/61. The guarded preflight permits exactly UBOOT, BOOTIMG, RECOVERY, LOGO, and ANDROID, followed by full readback of all five. It excludes PRELOADER, MBR, EBR1, EBR2, SEC_RO, CACHE, USRDATA, FAT/shared storage, and protected device state. Wrong-token execution is rejected.

## Next physical test

1. Turn USB storage off.
2. Power the Y2 off normally, disconnect it, and press the pinhole once.
3. Start the exact locked V15 guarded writer.
4. Connect the powered-off Y2 only when the writer says it is waiting.
5. Require five successful writes and five successful full readbacks.
6. Disconnect and press the pinhole once.
7. Cold boot with no buttons and record:
   - Spyce static-logo identity and promptness;
   - initial haptic;
   - animation start and smoothness;
   - Rockbox title appearance;
   - any upper-right artifact at title or root;
   - Rockbox root time and responsiveness.
8. Test screen timeout, centre wake, power-button sleep, USB on, USB screen, USB off, clean Rockbox return, unplug survival, and normal shutdown.

Any visible artifact, missing title, animation glitch, boot over the accepted timing envelope, lifecycle failure, or writer/readback mismatch rejects V15 and continues to block publication.

## Publication boundary

Do not rename this package `rom_y2.zip`, upload it, create a release, update the public manifest, or expose it in Updater CE. It is only the next controlled physical-test build.
