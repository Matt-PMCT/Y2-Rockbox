# Beta 2 Gate 12: Volume-Button Long-Press Track Skipping

Date: 2026-08-21

Priority: **P05**  
Original gate: **12**  
Branch: `beta2/12-volume-long-press-skip`  
Worktree: `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P05-volume-long-press-skip`

Status: **Open — provisional focused implementation; integrated build and
physical proof remain incomplete**

## Baseline and commits

- Superproject base: `0f9e71264acdceb9115327ec54da5974f1afd2c4`
- Rockbox submodule base: `b5ceaa250ce987808b0026d96bcfbd8919d04f37`
- Focused Rockbox implementation: `a5a25dbee5ef4d0bbd6aecd5447cb8dafcf78ad4`
- Superproject implementation/validator commit:
  `3e2ab6b8cc9e22cb021624ace9757962a58f627e`

This branch is based on the V99 snapshot. P01 owns the current integration
baseline, so this P05 result is provisional behind P01–P04. The integration
owner must incorporate the accepted earlier priorities, rebuild P05 from that
baseline, and rerun affected checks before physical acceptance.

## Focused implementation

The V99 baseline already provided the off-by-default setting under Playback
Settings and an initial JNI event implementation. P05 extracts the gesture
logic into a deterministic state machine and keeps the Android button layer as
the event/action adapter.

The state machine now explicitly guarantees:

- disabled mode passes press, repeat, and release events through to normal
  Rockbox volume handling;
- an enabled short press emits one complete volume press/release action;
- the first repeat of an enabled Volume Up hold emits Next;
- the first repeat of an enabled Volume Down hold emits Previous;
- every later repeat and the release are consumed, preventing repeat skips or
  a release-side volume change;
- duplicate key-down events cannot re-arm a completed hold;
- pending state is cleared if the setting is disabled; and
- the two physical volume keys keep independent state and cleanly re-arm after
  release.

Files changed:

- Rockbox `firmware/target/hosted/android/volume-longpress.c` and `.h`: focused
  state machine.
- Rockbox `firmware/target/hosted/android/button-android.c`: maps Android volume
  events through the state machine to Rockbox volume/previous/next events.
- Rockbox `firmware/SOURCES`: includes the state machine in Android builds.
- `00_tools/test_y2_volume_longpress.c`: compiled transition tests.
- `00_tools/validate_beta2_p05_volume_longpress.py`: focused source, placement,
  mapping, compile, and unit-test gate.

## Offline validation

Command:

```sh
python3 00_tools/validate_beta2_p05_volume_longpress.py
```

Exact result:

```text
[PASS] setting_default_off: setting is persisted and defaults to disabled
[PASS] playback_settings_placement: setting remains under Playback Settings only
[PASS] state_machine_built: focused state machine is part of Android firmware sources
[PASS] short_press_volume_mapping: enabled short presses emit one complete volume event
[PASS] held_skip_mapping: held up/down map to next/previous and latch after one action
[PASS] state_machine_unit_tests: volume-longpress state tests passed: 75 checks
P05 offline gate: 6/6 passed
```

Additional checks:

- `git diff --check`: passed in the Rockbox submodule and superproject.
- `python3 -m py_compile 00_tools/validate_beta2_p05_volume_longpress.py`:
  passed.
- Canonical container preflight could not start because local Docker image
  `y2-legacy-android:20260804` is absent. No bootstrap/download was attempted
  and no shared external toolchain was changed.

## Artifacts and physical evidence

- APK/system/full-package artifacts: none produced.
- Artifact SHA-256 hashes: not applicable.
- Y2 device access: none.
- Physical testing: none.
- Flashing/writing/updating: none.

The `6/6` focused offline result is not a focused pass or final pass. The gate
remains **Open** until an exact integrated candidate is built and the required
hardware behavior is proven.

## Required integrated physical test

After P01–P04 are accepted and incorporated, rebuild the exact P05 candidate,
record its immutable hashes, and verify during continuous playback:

1. Confirm `Volume Long-Press Track Skip` remains under Playback Settings.
2. Disable it. Short Volume Up/Down must change volume only. Hold each key
   through multiple Android repeats; volume may continue changing, but the
   track must never change and input must stop normally on release.
3. Enable it. Short Volume Up/Down must each make one volume change without a
   track change.
4. Hold Volume Up through multiple repeats. Exactly one Next action must occur;
   continued holding and release must cause neither another skip nor a volume
   change.
5. Hold Volume Down through multiple repeats. Exactly one Previous action must
   occur; continued holding and release must cause neither another skip nor a
   volume change.
6. Alternate short and long presses in both directions, then use other
   playback/navigation keys. Require no stuck, lost, duplicated, or delayed
   input.
7. Restart Rockbox and confirm the saved option and both modes still behave as
   selected.

Only that exact integrated-candidate result can advance P05 to **Final pass**.
