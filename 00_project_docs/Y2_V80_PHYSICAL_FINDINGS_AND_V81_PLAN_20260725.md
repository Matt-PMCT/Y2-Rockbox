# Y2 V80 Physical Findings and V81 Plan

Date: 2026-07-25 (Australia/Sydney)

Status: V80 physical testing complete; V81 built, reproduced and 24/24 validated

## Operator observations

- The no-button boot path passed.
- The supplied SPYCE GIF looks correct.
- The animation must keep looping through the stock haptic release cue and remain
  visible until the selected RBOX UI is ready.
- It must complete at least three loops. It must not dim or pause. If a static hold
  is unavoidable, it must use the first GIF frame, where the logo looks best.
- A large black interval appeared between the GIF and Boot Settings. Boot Settings
  should replace the animation directly, without a blank frame.
- `Save & Exit` changed to grey `Saving...`, then returned to the normal orange
  button without saving, exiting or rebooting.
- The required successful behavior is: atomically save and verify the complete
  mapping, show a short success state, then reboot the Y2 automatically.

## Preserved evidence

The complete V80 evidence set was copied read-only from the removable FAT32
`SD_CARD`:

```text
source=D:\Y2_V80_DEBUG plus V80 root latest/marker/snapshot files
destination=Progress logs/v80-physical-no-button-pass-settings-save-failure/sd-capture-20260725
source_files=323
source_bytes=91,216,327
copied_files=323
copied_bytes=91,216,327
sha256_mismatches=0
manifest=sha256-manifest.csv
```

Ten bounded boot-session directories were preserved. They cover Stock, Settings
and Rockbox routes across five boot IDs, together with the final root latest files.

## Save/reboot failure mechanism

The Settings session was:

```text
boot_id=0089c0fb-5af7-43d0-895f-d59eefcc2af6
physical_route=rockbox
effective_route=settings
route_map_source=built-in-defaults
```

The app behaved as reported:

```text
elapsedMs=124431 SystemControl:boot-route request submitted id=124428
elapsedMs=139457 SystemControl:boot-route root broker timeout id=124428
elapsedMs=139515 BootSettings:save failed or timed out; controls restored
```

No root acknowledgement, route-map verification or reboot event exists.

Both root consumers failed to obtain the authenticated effective route for this
boot and spent their complete 240-second wait with an empty route:

```text
guard=exit reason=stock-or-unsupported-route route= route_wait=240
broker=exit reason=effective-route-not-rockbox route= route_wait=240
```

The Settings request handler lives inside the route guard, after that failed route
wait. It therefore never entered its request loop and never observed request
`124428`. The app's 15-second timeout and control restoration were correct
fail-safe behavior; the root ownership/lifetime design was the defect.

V81 must make the settings-save broker route-independent and long-lived for the
whole Android session. It must authenticate and validate the request itself rather
than depending on the foreground/USB route guard reaching its loop.

## GIF-to-Settings handoff timing

The Settings activity is not slow to draw:

```text
00:08:45.775 Settings activity created
00:08:46.055 Settings activity resumed
00:08:46.184 Settings activity launch complete
creation-to-display=409 ms
reported ActivityManager launch time=359 ms
```

The delay is upstream:

```text
boot diagnostic start uptime=4.68 s
FirmwareHome created=00:08:37.793
FirmwareHome displayed=00:08:38.829
BootAnimation frame event still present=00:08:39.595
root readiness proven uptime=19.37 s
root HOME dispatch success uptime=22.61 s
Settings created only after that dispatch=00:08:45.775
```

V80's boot animation descriptor plays the 39-frame GIF once, then holds a separate
static final frame. The effective Settings route is not delivered to the HOME
router until the global `sys.boot_completed=1` gate. That combination explains the
visible animation pause/hold followed by the blank wait before Settings.

V81 must:

1. Remove the separate final-frame pause section and continuously repeat all 39 GIF
   frames.
2. Preserve the original 50 ms frame cadence, black 480 x 360 canvas and aspect
   ratio.
3. Allow at least three complete loops under the measured boot timing.
4. Keep the animated surface until the selected RBOX activity is ready; if the
   platform forces a hold, use frame 1.
5. Give Boot Settings its narrower readiness gate so it can be launched as soon as
   Package/Activity Manager and the RBOX package are ready. Do not make this
   lightweight UI wait for Rockbox storage readiness.
6. Preserve the stronger true-boot-complete plus writable-storage gate for Rockbox,
   which fixed V79's first-post-flash Starting loop.

## V81 implementation boundary

Start from the exact physically tested V80 artifact:

```text
12_build_outputs/y2-v80-release-gate/y2-v80-release-gate.zip
SHA-256 C16F8D89FFDB915E5DEAE1B00CC66F653B3E81029EE3303AEDAF2F67378D1C72
```

Constrain V81 to:

- continuous SPYCE boot animation and direct selected-UI handoff;
- early, Settings-specific UI readiness;
- a route-independent, session-long root settings broker;
- explicit request receipt, validation, atomic persistence, reread verification,
  acknowledgement, visible success delay and orderly reboot;
- diagnostics and offline validation for each boundary above.

Preserve the tested no-button latch, LK, haptic timing, stock path, Rockbox
storage/boot-completion gate, OneBitMono changes, playback libraries, USB behavior,
partition layout and flasher safety.
