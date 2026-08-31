# P15 V1 Physical Test Handoff

Status: **physically failed; superseded by P15 V2 development**

Branch: `beta2/04-rockbox-stock-overlay-suppression`

Build source commit: `58c2f436e5397d1d772cf21d580e7bfab74e4e27`

Current local `main`: `2ce18f46ff99315360d57ab5fcc2fafd6d0a0d33`

Rockbox submodule: `4a9ee5f83bbf6467eed818ce48ccbedb98a5f3ab`

Candidate SHA-256:
`94076154E3CE383323DD3EA115FE4296E4B1B25EF0EA6AE86CB51325B2D0E467`

Physical result: no-button boot and sleep/wake passed, but USB return retained
upper-right artifacts and unplug produced `Unfortunately, Y1 has stopped`.
The V1 candidate is rejected and must not be reused. Root-cause evidence is in
`Progress logs/p15-v1-physical-failure/evidence-summary.md`.

Offline evidence:

- two complete assemblies are byte-identical;
- focused P15 validation passes `16/16`;
- every firmware partition is byte-identical to physically accepted P14 V8;
- accepted overlay V7's USB session latch, stable-disconnect rearm, fullscreen
  ownership, and hidden-Stock cleanup contracts remain embedded;
- cache, userdata, Stock payloads, and the deferred FM state are unchanged; and
- no device was accessed during build or validation.

## Flash decision

Do not reflash before this test. The exact P14 V8 runtime already installed on
the Y2 is byte-for-byte the P15 runtime. The P15 ZIP adds metadata only, so a
flash would rewrite identical partition bytes without improving the test.

## Physical acceptance matrix

Run the matrix one operator-confirmed step at a time.

### A. No-button Rockbox

1. Cold boot with no volume button held.
2. Require the accepted P14 presentation and a clean responsive Rockbox root
   within 30 seconds.
3. Reject any upper-right artifact, Stock overlay, black stranding, crash
   popup, dimming, or title contamination.
4. Confirm root navigation plus short-Power sleep and wake.

### B. Rockbox USB full session

1. Connect the Mac cable and require USB Storage once in about three seconds.
2. Enable storage, confirm both expected volumes mount, safely eject them on
   macOS, then turn storage off on the Y2 while leaving the cable connected.
3. Require a responsive Rockbox root, no artifact or popup, and no USB screen
   resurfacing for at least ten seconds.
4. Unplug and require no visible disturbance. After at least five seconds,
   reconnect and require USB Storage exactly once.
5. Unplug cleanly and power off.

### C. Volume-Up Stock

1. Cold boot while holding Volume Up.
2. Require clean Stock foreground ownership, readable Stock UI, and normal
   media-scan behavior without Rockbox leaking over it.
3. Repeat one Stock USB enable, Mac eject, device disable, and unplug return.
4. Require clean Stock root and normal Stock input, then power off.

### D. Volume-Down Boot Settings and saved routes

1. Cold boot while holding Volume Down and require a clean Boot Settings page.
2. Confirm the selection indicator moves normally.
3. Save Stock, require the restart to reach clean Stock, then power off.
4. Re-enter Boot Settings, save Rockbox, and require clean responsive Rockbox.
5. Confirm sleep/wake and leave Rockbox selected as the final saved route.

## Pass boundary

P15 passes only when all four sections pass in one integrated test campaign.
Do not merge P15 or begin P16 after a partial result. After the physical pass,
return the SD card for route/USB evidence before changing the gate status.
