# Future Features

Newest updates go at the top of this file.

## 2026-07-12 - Post-Bring-Up Feature Backlog

These features are intentionally deferred until the first safe Y2 Rockbox build is running and baseline playback, storage browsing, and controls are confirmed.

## Branching Rule

Use `main` as the stable baseline. Create separate feature branches only after the baseline is working:

```text
feature/y2-lock-wheel-unlock
feature/y2-center-wake
feature/y2-volume-longpress-skip
```

Do not mix these features into the first Y2 bring-up branch.

## Feature: Power Button as Hold / Lock

Intent:
- Make the Y2 power button behave like an old iPod Classic hold switch.
- Pressing power enters a Rockbox-level locked state.
- While locked, accidental button presses should be ignored.
- Wheel button activity may wake the screen or app view, but should not unlock by itself.
- Unlock requires a deliberate full wheel-rotation gesture.

Implementation preference:
- Implement inside Rockbox app-level input handling first.
- Do not write `/proc/tpd_keys_enable`.
- Do not rely on stock/kernel lock behavior for the first version.
- Do not use root/SU commands for the first version.

Open validation needed:
- Confirm whether the Y2 power button is delivered to third-party apps as `KEYCODE_POWER` while screen is on.
- Confirm what key events are delivered after screen-off and wake.
- Define "full wheel rotation" from real probe data, likely as a sequence/count of `19` and `20` wheel events rather than a physical rotary sensor.

Acceptance criteria:
- Power toggles locked mode while Rockbox is active.
- Locked mode ignores normal navigation/playback actions.
- Full wheel gesture unlocks reliably and resists accidental unlocks.
- User cannot get stuck in an input-locked state.

## Feature: Center Click Wake

Intent:
- Allow center click to wake the screen or Rockbox view.

Implementation preference:
- Test with the probe APK first.
- Keep center short press as OK/select while already awake and unlocked.
- Avoid root/SU `input keyevent POWER`.

Open validation needed:
- Confirm whether center click is delivered while the screen is off.
- Confirm whether Android consumes center click before the app sees it.

Acceptance criteria:
- Center click wakes where Android allows it.
- Center click does not trigger unintended OK/select action immediately after waking.

## Feature: Volume Long-Press Track Skip

Intent:
- Preserve volume short press behavior.
- Add optional long-press behavior:
  - volume up long press = next track
  - volume down long press = previous track

Implementation preference:
- Implement as an optional Rockbox setting after baseline input is stable.
- Use Android repeat/long-press event data only after probe APK confirms what the Y2 emits.

Open validation needed:
- Confirm whether volume long press produces repeat events.
- Confirm whether Android adjusts volume before Rockbox can consume long press.

Acceptance criteria:
- Short press still changes volume.
- Long press changes track without excessive volume jump.
- Behavior is easy to disable if it conflicts with expected volume control.
