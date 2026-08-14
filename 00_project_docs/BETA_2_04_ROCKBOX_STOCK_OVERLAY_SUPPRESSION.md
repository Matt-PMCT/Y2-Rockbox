# Beta 2 Item 4 — Rockbox Stock-Overlay Suppression

Status: **V1 OFFLINE READY — PHYSICAL TEST REQUIRED**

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
