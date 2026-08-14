# Beta 2 Item 4 — Rockbox Stock-Overlay Suppression

Status: **V1 PHYSICAL FAIL — V2 OFFLINE READY**

Branch: `beta2/04-rockbox-stock-overlay-suppression`

## Observed baseline

- Stock media scanning stayed on the Stock route during the accepted item 3
  lifecycle.
- Rockbox did not show a persistent Stock media-scan screen, but a brief
  top-right SystemUI/menu artifact remained after USB storage return and cleared
  after cable removal.
- Runtime evidence contained no fatal exception, process death, or ANR.

## V1 focused change

- RockboxActivity now starts with Android's black fullscreen no-title theme.
- A black window remains behind the Rockbox framebuffer while its Surface is
  recreated.
- Immersive fullscreen ownership is reasserted on create, resume, and every
  return of window focus, preventing the USB/SystemUI edge layer from remaining
  above Rockbox.
- Stock-route media scanning and storage services are unchanged.

Only `system.img` changes from the physically accepted v6 package. Boot,
recovery, LK, logo, USB broker, cache, userdata, and partition layout are
byte-for-byte preserved.

## Locked candidate

- Package: `build-intermediates/beta2-04-overlay-v1-test.zip`
- Size: `362365839` bytes
- SHA-256:
  `CD7FE55BCDD8DB8280D39E62664EE33ACFC44D02913335CFC19C8C15AB4AFBED`
- Focused validation: `6/6` passed.
- Guarded-writer validation: `9/9` passed.
- Confirmation phrase: `FLASH OVERLAY V1`.

## Physical acceptance

1. Flash the exact locked candidate through its guarded launcher.
2. Boot no-button Rockbox and complete one USB enable, Mac eject, disable, and
   unplug return.
3. Rockbox must reclaim the full screen without a Stock prompt, top-edge/menu
   artifact, frozen background, or persistent SystemUI layer.
4. Boot Volume-Up Stock and confirm its normal media-scan/storage prompt still
   appears and can complete.

Do not close checklist item 4 until all four gates pass on hardware.

## V1 physical failure

- Rockbox boot, first USB screen, storage enable, and both Mac mounts passed.
- After both volumes were safely ejected, disabling storage remained forever
  on `Rockbox Restoring storage...`; input, cable removal, and sleep/wake did
  not restore the UI.
- SD evidence proves the route process committed `MEDIA_MOUNTED`, but the new
  Rockbox process retained a stale cross-process `MEDIA_UNMOUNTED` preference.
  Both live volumes were mounted and readable, yet the stale preference made
  all 20 Rockbox storage-gate checks fail.
- No crash, ANR, filesystem fault, or missing mount caused the failure.

Preserved evidence:
`Progress logs/beta2-04-overlay-v1-physical-failure/evidence-summary.md`.

## V2 correction

- Preserve V1's Rockbox-only black fullscreen/immersive ownership.
- Treat verified live mounted/read-write primary storage plus the expected
  readable SD volume as authoritative after USB return.
- Use the persisted return candidate when fresh, but never allow Android
  4.4's stale cross-process preference cache to deadlock a verified mount.
- Build identity: `1.0-beta2-04-overlay-v2`, version code `101`.

## V2 locked candidate

- Package: `build-intermediates/beta2-04-overlay-v2-test.zip`
- Size: `362365841` bytes
- SHA-256:
  `C244131A6FE86E0F51ADD48C59F673ECBC7F7CB79A4B6050A34EAF1B4B630C14`
- APK SHA-256:
  `A8AE5CEB569405AC7E44465A3B63D9AE1F8C1A9626D191EDB829BA0C446ADBA6`
- System SHA-256:
  `632A4D07FCA538BD2A9C33D96FA5A81414013B11A7E48E2118F01018C47CEE2E`
- Focused validation: `6/6` passed.
- Guarded-writer/launcher validation: `9/9` passed.
- Confirmation phrase: `FLASH OVERLAY V2`.

Only `system.img` changes from the physically accepted v6 package. Boot,
recovery, LK, logo, cache, userdata, preloader, partition layout, USB broker,
and Stock services remain unchanged. Physical acceptance must repeat the V1
Rockbox lifecycle through a responsive root return, then prove normal Stock
media-scan/storage behavior.
