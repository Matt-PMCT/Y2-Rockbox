# Beta 2 Item 06 — Wheel Vibration Intensity

Date: 2026-08-19

Branch: `beta2/06-wheel-vibration-intensity`

Status: **V1 rejected; V2 accepted on physical hardware**

## Acceptance gate

- `0 ms` produces no wheel vibration or selection feedback.
- Non-zero choices preview immediately and feel clearly different from off and
  from one another.
- The accepted choice remains after leaving Settings, a Rockbox restart, and a
  complete power-off/cold boot.
- Stock UI feedback behavior is not changed by the Rockbox setting.
- No regression occurs in wheel navigation, sleep/wake, playback, or the
  already accepted Time/Date V2 behavior.

## V99 evidence and root cause

V99 accepted `0 ms` and logged an explicit Rockbox request with base and total
duration both equal to zero. The vibrator was cancelled, and no later Rockbox
vibrator request appeared while the operator scrolled. Physical feedback still
occurred.

That separates the failed feedback from Rockbox's explicit vibrator path. The
focused Android `SurfaceView` still allowed its own haptic and selection-sound
feedback while it held input focus, creating a parallel feedback path which the
Rockbox duration setting did not own.

## V1 implementation

- Disable implicit Android haptic feedback on `RockboxFramebuffer`.
- Disable implicit Android selection sounds on the same framebuffer.
- Keep suppression local to the Rockbox view; do not change global Android or
  Stock settings.
- Preserve the explicit bounded Rockbox mapping:
  `0, 25, 40, 55, 70, 90, 115, 140, 170, 195, 220 ms`.
- Preserve explicit `Vibrator.cancel()` at `0 ms`.
- Record wheel key-down events plus the live implicit-feedback flags in the SD
  marker so the physical result is diagnosable.

## V1 physical result and corrected root cause

V1 failed the required `0 ms` test. The selected value persisted and the UI
remained responsive, but each wheel step still vibrated. There was no beep.

The returned SD evidence removes the remaining ambiguity:

- Every wheel key reached Rockbox with `implicitHaptic=false` and
  `implicitSound=false`.
- Every explicit Rockbox request used setting index `0`, total duration
  `0 ms`, and called the vibrator cancellation path.
- The MediaTek kernel log shows the separate `InputReader` thread starting the
  vibrator with value `60` before Rockbox's `system_server` cancellation.
- Live framework logs show vendor InputReader consulting
  `haptic_feedback_enabled=1` for each DPAD wheel event.

The vibration is therefore not framebuffer feedback. It is a MediaTek
physical-key policy upstream of the app, with a fixed 60 ms duration.

## V2 implementation

- While `RockboxActivity` is foreground, save the live vendor haptic setting
  and set `Settings.System.HAPTIC_FEEDBACK_ENABLED` to `0` before input.
- Restore the exact previous value synchronously in `onPause`, and again from
  `onDestroy` as a lifecycle safeguard. This covers USB/Stock/activity
  handoffs without permanently changing the system preference.
- Request `WRITE_SETTINGS`; the exact Y2 framework declares it protection
  level `normal`, so the installed system APK receives it.
- Keep V1's framebuffer-local haptic/sound suppression.
- Keep Rockbox's explicit bounded `0–220 ms` vibrator path and true-off
  cancellation unchanged.
- Add SD markers recording requested, observed, and restored vendor-policy
  values.

The accepted Time/Date V2 native libraries, resources, boot images, userdata,
and every non-system partition remain byte-identical. Within the APK, only
`classes.dex` changes.

## V1 candidate

```text
build-intermediates/beta2-06-wheel-vibration-v1-test.zip
size: 362382925 bytes
SHA-256: 5BCB95AF6701077DE49EB5C25DB9C0BA881B2974CBECD9830FE09D98E24EA353

Rockbox APK SHA-256:
D96F80CEBBA34A4FA72271999C937348612CE2684F9A00568D3727974B16A4A1
```

This is an internal focused test image, not a Beta release.

Physical result: **rejected** because `0 ms` still vibrated.

## V2 candidate

```text
build-intermediates/beta2-06-wheel-vibration-v2-test.zip
size: 362383561 bytes
SHA-256: 1FB76BB4147EEE86F143B6FE689C9FBFEFDFEC2CE09AB26AB265B998EF407CC0

Rockbox APK SHA-256:
C497E311C3718506624D71A6B8D77A30ADDC35E5BB486EB20D23B90E4CC7766F
```

This is an internal focused test image, not a Beta release.

## Offline evidence

- V2 focused candidate validation: `18/18` passed.
- Candidate partition delta: `system.img` only.
- APK delta from accepted Time/Date V2: `AndroidManifest.xml` and `classes.dex`
  only, excluding signature metadata.
- All native libraries and Rockbox resources are byte-identical to the accepted
  Time/Date V2 candidate.
- Packaged sparse system converts to the exact validated raw system.
- Filesystem passes e2fsck stages 1–5.
- APK and full package repeat builds are byte-identical.
- Guarded-writer and launcher safety validation passes `9/9`; both offline
  preflights bind the exact package without device access.

## V2 physical result

- The guarded flash completed with `STEP:DONE`, `PROGRESS:100`, exact Y2
  identity/geometry checks, verified partition tables, protected auxiliary
  resets suppressed, and PRELOADER skipped because it already matched.
- The persisted `0 ms` choice produced no vibration or selection beep in
  Settings or at the Rockbox root. Navigation remained responsive.
- `90 ms` restored wheel feedback. `25 ms` and `40 ms` were physically softer
  and shorter than `90 ms`; `220 ms` was clearly stronger and longer. Each
  wheel step produced one buzz rather than duplicate vendor and Rockbox buzzes.
- Returning to `0 ms` made the root UI silent again. Screen sleep and Centre
  wake remained normal and returned to the same responsive UI.
- After a complete power cycle and a Boot Settings restart, `0 ms` remained
  selected and Rockbox wheel movement remained silent.
- Stock had no navigation haptic during the isolation check. The SD markers
  prove this was Stock's existing system policy, not leaked Rockbox state:
  every Rockbox foreground entry observed `previous=0`, every suppression
  wrote and observed `0`, and all 13 matching pause/handoff restorations wrote
  and observed the exact prior value `0`. No suppression or restoration failed.
- SD request evidence contains the complete bounded mapping from `0` through
  `220 ms`, including `0`, `25`, `40`, `90`, and `220 ms`, matching the
  physical comparisons and proving the immediate preview path executed.

Beta v1.2.0 checklist item 6 is complete. The unexpected intermediate Stock
screen occurred around an uncertain shutdown/button sequence and is not treated
as wheel-intensity evidence; route persistence remains independently owned by
checklist item 13.

## Focused physical test order

1. Boot normally to the Rockbox root UI and confirm wheel navigation remains
   responsive.
2. Open `Settings → Wheel vibration intensity`, select `0 ms`, and scroll at
   least ten items. Require no vibration or selection beep.
3. Select `90 ms`; require one immediate preview and clearly present feedback
   while scrolling.
4. Compare `25 ms` and `220 ms`; require an obvious duration difference and no
   duplicate buzz per wheel step.
5. Return to `0 ms`, leave Settings, and confirm it remains silent.
6. Restart/cold boot and confirm the displayed selection remains `0 ms` and
   scrolling remains silent.
7. Boot Stock with Volume Up and confirm Stock navigation behavior is unchanged.
8. Return the SD card for marker verification before accepting the branch.

Stop the focused test if wheel navigation fails, a wheel step causes duplicate
feedback, `0 ms` is not silent, non-zero levels do not differ, the value does
not persist, or an accepted baseline feature regresses.

Physical result: **passed on V2**.
