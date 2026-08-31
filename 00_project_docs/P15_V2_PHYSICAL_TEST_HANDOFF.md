# P15 V2 Physical Test Handoff

Status: **physically rejected; superseded by required P15 V3**

Branch: `beta2/04-rockbox-stock-overlay-suppression`

Build source commit: `77ccfc06182e1e3770a9b3d5e5942009a31ea3ba`

Current local `main`: `2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33`

Rockbox submodule: `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`

Candidate:
`build-intermediates/beta2-p15-stock-overlay-regression-v2-p14-base-test.zip`

Candidate SHA-256:
`ABCC0FE6BD61BD7CCFA805E76718CACF852D867F8D85C69AFA493B405E36BAD5`

## Correction under test

P15 V1 failed because the P14 presentation guard exited after releasing the
Rockbox title/root and left no privileged process polling the existing USB
cleanup mailbox. P15 V2 keeps the accepted P14 boot path intact, then retains
the guard solely as the current-boot-bound system-broker poller. The accepted
Overlay V7 USB guard is unchanged.

Only `sbin/y2v40routeguard.sh` differs in the boot and recovery ramdisks. The
system image, Stock UI, cache, userdata, media, database, settings, LK/logo,
route script, USB guard, kernels, and partition layout remain exact P14 V8.

## Offline release evidence

- focused candidate validation: `20/20` passed;
- guarded-writer validation: `5/5` passed;
- repeated offline preflights: byte-identical output;
- package manifest SHA-256:
  `3490DECD90795EB252A3FA76C21DBFE2F43F3E3FB1F8B0349B43B7C8EFA31A79`;
- writer binding SHA-256:
  `1E704289CE2C7B5E212342267D4DB384F03C49271103FCDEF40D0733D682DCB9`;
- execution wrapper SHA-256:
  `46840EE00DA6E506E7BE843F1C2B887A1CEABED886381590B559EC4D1D42AC0C`;
- no physical execution or device access occurred.

The guarded flash writes only the accepted five-target set: LK, boot,
recovery, logo, and Android system. It verifies exact Y2 eMMC identity, probes
MBR/EBR before writing, rehashes extracted payloads, and fully reads back every
written target. It does not write preloader, partition tables, SEC_RO, cache,
or userdata.

## Physical acceptance matrix

Run one operator-confirmed step at a time.

### A. No-button Rockbox

1. Cold boot with no volume button held.
2. Require accepted P14 animation/title and clean responsive root under 30
   seconds, with no artifact, black gap, popup, dimming, or contamination.
3. Confirm root navigation and short-Power sleep/wake.

### B. Rockbox USB regression

1. Connect cable; require USB Storage once in about three seconds.
2. Enable storage, verify both Mac volumes, safely eject them, then turn
   storage off while cable remains connected.
3. Require clean responsive Rockbox root for at least ten seconds: no
   upper-right artifact, popup, USB foreground regression, or black stranding.
4. Unplug and require no visible disturbance. Reconnect after five seconds and
   require USB Storage exactly once; unplug cleanly and power off.

### C. Volume-Up Stock

1. Cold boot holding Volume Up and require clean readable Stock foreground.
2. Confirm normal media scan and complete one Stock USB enable/eject/disable/
   unplug lifecycle with clean Stock return.

### D. Volume-Down Boot Settings and saved routes

1. Cold boot holding Volume Down and require clean Boot Settings.
2. Move selection, save Stock, and require clean Stock after restart.
3. Re-enter Boot Settings, save Rockbox, and require clean responsive Rockbox.
4. Confirm sleep/wake and leave Rockbox selected.

P15 passes only when all four sections pass and returned SD evidence is clean.

## Physical disposition

V2 is rejected. It repaired V1's USB return/unplug artifacts and crash popup,
and the no-button, Stock, saved-route and sleep/wake checks otherwise passed.
However, the upper-right vendor strip remained visible for the entire active
Rockbox USB Storage window. Active Stock USB was clean, proving this can be
suppressed without changing the SystemUI USB screen. One intermediate
Volume-Down cold boot also looped before Android logging and required a pinhole
reset; its immediate retry passed.

Full evidence and the V3 correction boundary are recorded in
`Progress logs/p15-v2-physical-failure/evidence-summary.md`.
