# Y2 V80 Theme and Boot Branding Notes

Date: 2026-07-25

Status: requirements captured only; V79 physical testing remains in progress

## Boot Settings physical V79 result

Volume Down correctly selected the Boot Settings route. Boot Settings appeared
after a noticeably long black interval.

The three dropdowns now expose all three required choices and the tester could
change their selections. Pressing `Save & Exit` then disabled/greyed the button,
but produced no visible confirmation, did not exit and did not reboot. The
tester therefore had no proof that the new mapping had been persisted.

V80 requirements:

1. Reduce the black interval before Boot Settings. Capture separate timestamps
   for authenticated route dispatch, `sys.boot_completed`, Activity start and
   first rendered settings window so the delay is fixed at its actual owner.
2. Keep the three dropdowns and their three choices: Rockbox, Y2 Stock and Boot
   Settings.
3. Continue rejecting duplicate assignments and require exactly one Boot
   Settings assignment.
4. On `Save & Exit`, disable further edits only while an acknowledged save is
   in progress.
5. Send the complete mapping to the root broker and atomically persist it.
6. Do not reboot until the broker returns an explicit success status and the
   saved file has been reread and verified.
7. Show a short visible `Saved — restarting...` acknowledgement.
8. Automatically perform a full system restart. The user must not need to
   press Power or Back.
9. On the next boot, route using the new mapping and export the loaded mapping
   in the debug evidence.
10. If saving or verification fails, re-enable the button and show a specific
    error. Never leave a permanently grey button with no outcome.

The automatic restart is intended to provide the requested power-off/back-on
experience. Use the platform's orderly root reboot path rather than simulating
an unsafe hard power cut.

## OneBitMono scaling

Physical V79 observation:

- The bundled OneBitMono theme loads and persists.
- Its Rockbox UI appears scaled inward rather than using the complete Y2
  display.

V80 work:

1. Inspect the installed OneBitMono WPS/SBS/FMS viewport declarations, bitmap
   dimensions and font assumptions.
2. Treat the Y2 panel as 480 x 360 landscape.
3. Remove any inherited square/360-wide viewport or fixed inset that prevents
   use of the full 480 x 360 screen.
4. Preserve the theme's pixel/monochrome appearance; do not blindly stretch
   bitmap assets.
5. Validate the root menu, file browser, While Playing Screen, status bar,
   list selection, USB screen and sleep/wake return on the physical Y2.

## Supplied boot animation

Source:

`3dgifmaker28639.gif`, supplied locally and intentionally not committed

Verified properties:

- real GIF89a file, not merely a renamed image;
- 147,196 bytes;
- 540 x 540 pixels;
- 39 frames;
- every frame is 5 centiseconds / 50 milliseconds;
- one animation cycle is 1.95 seconds;
- loop count is 0, meaning continuous looping;
- SHA-256:
  `640FD82729D11FC0695AEABC5037B45B0D4811AD902D8C045751F78990A32E5C`.

The Y2 boot chain cannot consume this GIF directly. V80 must derive native
assets from it:

- the pre-Android/LK static boot-logo asset;
- the Android boot-animation frame sequence and descriptor;
- any later dim/static INNIOASIS logo surface still present in the stock
  sequence.

The current animation source is square while the Y2 panel is 480 x 360.
Conversion must preserve the logo's aspect ratio on a 480 x 360 black canvas.
Do not stretch 540 x 540 directly to 480 x 360. Crop only if a physical preview
shows that the intended logo remains fully visible.

## Required physical sequence

The intended visible sequence is:

1. Power is pressed while the optional route button remains held.
2. The custom SPYCE visual replaces every visible INNIOASIS logo/animation
   stage.
3. The boot route is sampled and latched using the existing boot infrastructure.
4. The existing stock haptic occurs at its current point.
5. That haptic is the user's explicit indication that all held boot buttons may
   be released.
6. The selected gated UI continues to Rockbox, Y2 Stock or Boot Settings.

Acceptance conditions:

- retain the stock haptic implementation and timing;
- do not advance, remove or synthesize the haptic;
- prove the route is already latched before the haptic;
- releasing Volume Up or Volume Down immediately after the haptic must never
  change the selected route;
- no INNIOASIS visual may remain in any of the three route paths;
- branding work must not be merged until the V80 first-post-flash boot gate is
  stable.
