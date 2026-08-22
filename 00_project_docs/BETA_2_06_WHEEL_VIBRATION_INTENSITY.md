# Beta V2 Item 06 — Wheel Vibration Intensity

Date: 2026-08-19

Branch: `beta2/06-wheel-vibration-intensity`

Status: **V1 rejected; V2 core behavior accepted; V3 focused physical pass;
P11 final integrated regression open**

## Integrity Baseline V3 regression

Integrity V3 extends the accepted Stock/Rockbox haptic journal to suppress and
restore Android sound effects as well. After a complete Rockbox USB cycle, the
project owner heard no Stock key tones. Logs recorded observed haptic and sound
suppression at `0`, `activeAfter=true`, and framebuffer input with
`implicitHaptic=false implicitSound=false`. This combined result is locked into
the V3 package SHA-256
`0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c`.

## Acceptance gate

- `0 ms` produces no wheel vibration or selection feedback.
- Non-zero choices preview immediately and feel clearly different from off and
  from one another.
- The accepted choice remains after leaving Settings, a Rockbox restart, and a
  complete power-off/cold boot.
- Stock's Key vibration ON/OFF choice persists independently from Rockbox's
  intensity choice in both directions.
- Rockbox `0 ms` must not disable Stock haptics when Stock is ON, and enabling
  Stock haptics must not change Rockbox's saved intensity.
- Stock OFF must remain off after entering/leaving Rockbox, including a forced
  power-off while Rockbox is suppressing the vendor input path.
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

## Why V2 was reopened

V2 passed Rockbox's intensity behavior, but the Stock observation only covered
a pre-existing Stock value of `0`. Its previous Stock value lived only in
`RockboxActivity` memory. A forced power-off can skip `onPause`/`onDestroy` and
leave the shared vendor setting at `0` on the next Stock boot. That does not
meet the stronger requirement that users can independently enable or disable
Stock haptics without changing Rockbox.

## V3 implementation

- Keep Stock's ON/OFF setting and Rockbox's `0–220 ms` intensity as separate
  route-owned preferences.
- Persist the saved Stock value and an active-suppression journal in Android's
  SettingsProvider rather than Activity memory.
- Enter Rockbox in a crash-safe order: save Stock, arm the journal, then
  suppress the MediaTek vendor feedback path.
- Leave Rockbox in the reverse safe order: restore and verify Stock, then
  disarm the journal.
- Recover any armed journal before an authenticated Stock or Boot Settings
  route becomes active, covering forced shutdown and process loss.
- Preserve all accepted Rockbox native code, resources, intensity mapping,
  sleep/wake behavior, and non-system partitions exactly.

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

## V3 candidate

```text
build-intermediates/beta2-06-wheel-vibration-v3-test.zip
size: 362386809 bytes
SHA-256: 760DD3CE198B78516468F96ED0BB9E76715D1CE747B205ED50C0D403D59417F1

Rockbox APK SHA-256:
EEABD6E3952FE6B8440D27B3CBE9D6D598DD8ECAB2E48A5C4BC340B321B1BEA2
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

The core Rockbox intensity result remains accepted, but checklist item 6 is
reopened until V3 proves independent Stock ON/OFF persistence in both
directions. The unexpected intermediate Stock screen remains independently
owned by checklist item 13.

## V3 offline evidence

- Clean repeat APK and firmware builds reproduce the exact pinned hashes.
- Focused validation passes `21/21`, including a 14-case interrupted-write and
  power-loss state model.
- Only `system.img` changes from accepted Wheel V2; all other partitions are
  byte-identical.
- Within the APK only `AndroidManifest.xml` and `classes.dex` change; accepted
  native libraries and Rockbox resources remain byte-identical.
- Guarded-writer and launcher validation passes `9/9`, and the dedicated
  offline preflight binds the exact package without accessing the device.

## V3 focused physical test order

1. Boot Stock, turn Key vibration ON, and confirm Stock wheel feedback is on.
2. Boot Rockbox, select `0 ms`, and confirm Rockbox is silent with no beep.
3. Force a full power-off from Rockbox, boot Stock, and confirm Stock is still
   ON.
4. Turn Stock Key vibration OFF and confirm Stock is silent.
5. Boot Rockbox and confirm its saved `0 ms` is unchanged and silent.
6. Select `90 ms`, confirm one clear buzz per wheel step, then boot Stock and
   confirm Stock remains OFF.
7. Turn Stock ON, return to Rockbox, and confirm Rockbox remains at `90 ms`.
8. Exercise normal and forced power-off transitions once more, then return the
   SD card for journal/restore marker verification before acceptance.

Stop the focused test if wheel navigation fails, a wheel step causes duplicate
feedback, `0 ms` is not silent, non-zero levels do not differ, the value does
not persist, or an accepted baseline feature regresses.

## V3 physical result

- With Stock Key vibration ON, Stock navigation vibrated. Rockbox retained
  `0 ms` and remained fully silent, including after navigation and a forced
  Rockbox shutdown. The following Stock boot was still ON.
- With Stock Key vibration OFF, Stock navigation was silent. Rockbox then
  retained `0 ms`; changing Rockbox to `90 ms` restored one buzz per wheel
  step. The following Stock boot remained OFF.
- Re-enabling Stock did not alter Rockbox: Rockbox still displayed and produced
  `90 ms` after the next cold boot.
- Rockbox screen sleep/Centre wake remained responsive and retained `90 ms`
  with one buzz per wheel step.
- A persistent upper-right artifact appeared on the first Rockbox boot, but did
  not recur on either of the next two Rockbox cold boots. It is recorded as a
  presentation/overlay observation, not haptic-state interference.
- SD evidence records 18 Rockbox entries and 18 matching successful restores.
  Both Stock states were captured (`current=0` and `current=1`); every suppress
  observed `0`, every restore observed the requested Stock value, every journal
  disarm observed `0`, and no operation failed or completed false.
- SD requests confirm Rockbox `setting_index=0`, `total_ms=0` and later
  `setting_index=5`, `total_ms=90`, matching the physical test.

Physical result: **focused pass on V3**.

Under the reordered Beta v1.2.0 gate model, P11 must repeat the independent
Stock/Rockbox haptic regression on the exact integrated release candidate before
checklist item 6 closes finally.
