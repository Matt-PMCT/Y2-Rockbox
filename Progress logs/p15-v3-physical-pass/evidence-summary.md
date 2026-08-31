# P15 V3 Physical Pass — Final Stock Overlay and Cross-Route Regression

Date: 2026-08-31

Candidate:
`build-intermediates/beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip`

Candidate SHA-256:
`D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`

Result: **physical pass; P15 is accepted for Beta V2**

The guarded flash completed with `STEP:DONE` / `PROGRESS:100`. Exact Y2 eMMC
identity and MBR/EBR probes passed, and full readback passed for UBOOT,
BOOTIMG, RECOVERY, LOGO and ANDROID. The read-back ANDROID SHA-256 was
`D539B740039D5DA938098787A60FEF28B3609788A7EF60E1CAC4749BBDEA5DEB`.
Preloader, partition tables, SEC_RO, cache and userdata were preserved.

## Physical acceptance result

### No-button Rockbox

- The accepted P14 presentation reached a clean, responsive Rockbox root in
  less than 30 seconds.
- No upper-right artifact, black stranding, dimming or popup appeared.
- Root navigation, Power sleep, Centre wake, Power sleep and Power wake passed.

### Rockbox USB — V3 release focus

- USB Storage appeared once in about three seconds with no artifact.
- Storage enabled normally and remained active for more than ten seconds with
  no upper-right artifact.
- macOS mounted both expected volumes, `SD_CARD` and `NO NAME`; both were
  safely ejected before storage was disabled.
- Disabling storage returned directly to a clean Rockbox root. Ten seconds
  still cable-connected produced no artifact, popup, black screen or USB
  foreground regression.
- Physical unplug left Rockbox clean and functional. Reconnect opened USB
  Storage exactly once and the following unplug again returned cleanly.
- No `Unfortunately, Y1 has stopped` popup occurred.

### Stock isolation

- Volume-Up cold boot reached clean Stock with no Rockbox interference.
- Stock USB enable, macOS eject, disable, media-scan popup and unplug retained
  normal Stock behavior and remained artifact-free.

### Boot Settings and saved routes

- Three consecutive powered-off Volume-Down boots reached Boot Settings. None
  looped or required the pinhole reset.
- Selection movement was clean.
- Saving Stock restarted cleanly into Stock.
- Re-entering Boot Settings, saving Rockbox and restarting reached a clean,
  responsive Rockbox root.
- The final Power/Centre/Power sleep-wake matrix passed.

## Returned SD evidence

The returned FAT32 card mounted normally as `/Volumes/SD_CARD`. The root
presentation and route files were readable, and the latest successful route
recorded accepted Rockbox dispatch and presentation release. Returned file
identities were:

- `y2_p14_v8_presentation_latest.txt` SHA-256
  `908A0936D1BD74DEA7CA1825C91A898CBC9F3DCF9F98CBBBD07E6D09E8CA05EB`;
- `y2_p14_v8_route_latest.txt` SHA-256
  `EFFFB11CBC336298E1FDEA2DF213F5BAAE543598ED4CA1F57CE09F7DE07DCB`;
- `y2_rockbox_v98_boot_presentation_marker.txt` SHA-256
  `E1A709A7BC23A981EB98B98C651A3899346B8BDD303255BB4E53F9907187D70F`;
- `y2_rockbox_v98_boot_presentation_snapshot.txt` SHA-256
  `47CA19CAAA1296F490E939C984FCFBEB4218C1F154AF4DFF875076A57D2B5C8C`.

The Y2 clock and legacy logger labels make directory timestamps and build
names unreliable for candidate identity. Candidate identity is therefore
bound by the guarded flash/readback evidence and the operator-observed matrix,
not by those stale names. The card contained no fatal Rockbox, USB or Stock
route event contradicting the physical pass.

## Deferred power-down presentation observation

After the complete passing matrix, the final Rockbox power-down animation did
not render cleanly and appeared to glitch before the device switched off. The
project owner explicitly accepted this as passable for Beta V2 and requested a
repeat of this full cross-route matrix with power-down-animation verification
in Beta V3.

The returned SD logger cannot capture the final visual frame after display and
power teardown. One retained older Android shutdown trace records creation of
the power-off dialog and a failed optional MediaTek
`com.mediatek.IPreShutdown` service lookup, but it does not authenticate the
final P15 shutdown and is only an investigation lead. No shutdown runtime is
changed in P15. This visual polish item does not reopen the passed Beta V2 P15
USB/overlay gate.
