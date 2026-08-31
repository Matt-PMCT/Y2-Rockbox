# P15 V3 Physical Test Handoff

Status: **physical pass; accepted for Beta V2 and merged into `main`**

Branch: `beta2/04-rockbox-stock-overlay-suppression`

Build source commit: `38945ce096aa701137eb80d8d3a36c507a2a28ec`

Current local `main`: `2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33`

Rockbox submodule: `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`

Candidate:
`build-intermediates/beta2-p15-stock-overlay-regression-v3-active-usb-suppression-test.zip`

Candidate SHA-256:
`D6C9319550B681DB007CA0BD86F0AE4FA998B8B54E57DB0D66796DEB87983BA5`

## Correction under test

P15 V2 cleaned the Rockbox USB return and unplug paths, but the vendor status
strip remained visible while USB Storage was actively enabled. The accepted
Overlay V7 root guard stopped `com.innioasis.y2` only on the first USB state
edge. Later media broadcasts could restart `Y1Application` and its always-on
`StateBarService` while the Rockbox cable-session latch remained active.

V3 changes only `sbin/y2v39usbguard.sh` inside `boot.img` and `recovery.img`
relative to V2. On the Rockbox route it now checks for and force-stops the
vendor process before SystemUI USB Storage is exposed, and repeats that check
throughout the complete latched cable session and its five-poll unplug/rearm
window. Once the process is absent, the guard performs only the lightweight
process check; it does not repeatedly force-stop an absent package.

The Stock route cannot enter this suppression path. V2's accepted P14
presentation guard and persistent cleanup broker, the SystemUI USB activity,
system image, Stock application, Rockbox APK, session latch, return shield,
cache, userdata, settings, database and media are unchanged.

## Offline release evidence

- candidate rebuilt twice byte-for-byte;
- focused V3 validation: `19/19` passed;
- guarded-writer validation: `5/5` passed;
- package manifest SHA-256:
  `D5520F8B27A7A7EAED91D3603F6DA7039EAF603C6D0F113208ACEB9F4ECB7519`;
- writer binding SHA-256:
  `9BA34585AD348CFF532397C5331C3531ADBD58139D2E497CBEBA33804C028E4D`;
- execution wrapper SHA-256:
  `B4EBD91EFAB6A7794A62A44C96E75AD5F2096937206D95BB5FA7F7E512FE55FC`;
- no device access or physical execution occurred.

The inherited guarded writer verifies exact Y2 eMMC identity, probes MBR/EBR,
rehashes every extracted payload and fully reads back UBOOT, boot, recovery,
logo and Android. It preserves preloader, partition tables, SEC_RO, cache and
userdata.

## Physical acceptance matrix

Run one operator-confirmed step at a time.

### A. No-button Rockbox

1. Cold boot with no volume button held.
2. Require the accepted P14 animation/title and clean responsive root under 30
   seconds, with no artifact, black gap, popup, dimming or contamination.
3. Confirm root navigation, Power sleep, Centre wake and Power wake.

### B. Rockbox USB — release-blocking V3 focus

1. Connect cable and require USB Storage exactly once in about three seconds,
   with no upper-right artifact.
2. Enable storage and keep the USB screen visible for at least ten seconds.
   Require no upper-right artifact at any time.
3. Verify both Mac volumes, safely eject them and disable storage while the
   cable remains connected.
4. Require immediate clean Rockbox return, then remain connected for ten
   seconds with no artifact, popup, black screen or USB foreground regression.
5. Unplug with no visible disturbance. Reconnect after five seconds and require
   USB Storage exactly once; unplug cleanly.

### C. Stock isolation control

1. Cold boot holding Volume Up and require clean Stock foreground.
2. Complete Stock USB enable/eject/disable/unplug. Require its active USB screen
   and Stock return to remain clean and unchanged.

### D. Boot Settings and saved routes

1. Complete three consecutive powered-off Volume-Down boots into Boot Settings;
   none may loop or require the pinhole reset.
2. Confirm selection movement, save Stock and require clean Stock dispatch.
3. Re-enter Boot Settings, save Rockbox and require clean responsive Rockbox.
4. Confirm sleep/wake and leave Rockbox selected.

## Physical disposition

Every section passed on the exact candidate above:

- clean responsive no-button Rockbox under 30 seconds and complete sleep/wake;
- artifact-free active Rockbox USB for more than ten seconds;
- clean disable, cable-attached wait, unplug, reconnect and second unplug;
- unchanged clean Stock boot and USB lifecycle;
- three consecutive Boot Settings cold boots with no loop or pinhole reset;
- clean saved Stock and saved Rockbox dispatch.

The guarded flash completed with `STEP:DONE` / `PROGRESS:100` and full
readback of all five written targets. Returned SD evidence was readable and
contained no fatal Rockbox, USB or Stock-route event contradicting the physical
matrix. Full evidence is preserved in
`Progress logs/p15-v3-physical-pass/evidence-summary.md`.

The final power-down animation was visually imperfect but the device powered
off. The project owner accepted that presentation issue for Beta V2 and moved
its repeat verification and cleanup to Beta V3. It does not reopen P15.
