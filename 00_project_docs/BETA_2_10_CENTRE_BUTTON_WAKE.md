# Beta v1.2.0 P02 / Original Gate 10: Centre-Button Screen Wake

Date: 2026-08-21

Status: **Passed and merged into local main; final integrated regression remains
open**

## Assignment

- Current priority: `P02`
- Original gate: `10`
- Branch: `beta2/10-centre-button-wake`
- Worktree:
  `/Users/bryce/Developer/GitHub/RockBox Y2/agent-worktrees/P03-centre-button-wake`
- Parent-repository base commit: `0f9e71264acdceb9115327ec54da5974f1afd2c4`
- Pinned Rockbox source commit:
  `b5ceaa250ce987808b0026d96bcfbd8919d04f37`

The evidence-only branch was merged into local `main` at merge commit `d9595da`.
It adds no runtime delta. The inherited behavior must still be preserved and
rechecked on the final integrated candidate.

Historical entries below retain the former `P03` label and worktree directory;
the execution-order table is authoritative for the current `P02` label.

## Acceptance contract

A short Centre press while the display is asleep must:

1. produce a responsive visible wake;
2. return to the exact Rockbox screen that was visible before sleep;
3. not activate, enter, pause, or otherwise select the highlighted item; and
4. leave playing audio uninterrupted.

The inherited implementation and historical physical evidence are accepted as
sufficient for integration. The release-blocking checkbox remains open until
these behaviors pass on the exact integrated candidate.

## Integration approval

On 2026-08-21, the project owner approved P03 as ready for integration. This
approval rests on the absence of a new runtime delta, the dedicated `12/12`
offline source-contract result, and the complete V98 physical behavior.

This is not a `Final pass`. The integration owner must preserve the wake
implementation in the final integrated candidate, rebuild that exact candidate, and
run the short physical regression below before closing the checkbox.

## Source audit

No new runtime source delta is required on the V99 baseline. The complete P03
implementation is already inherited:

- the system image's `mtk-tpd.kl` and `mtk-tpd-kpd.kl` map raw Centre/ENTER as
  `WAKE_DROPPED`, allowing Android power policy to wake without forwarding the
  asleep key-down as a Rockbox selection;
- `RockboxFramebuffer` consumes the unmatched Centre key-up that Android can
  deliver after the wake; and
- the isolated firmware-route receiver handles `SCREEN_ON`, verifies that the
  current route is Rockbox and Android boot is complete, then brings the
  existing `singleTask` Rockbox activity forward with `CLEAR_TOP` and
  `SINGLE_TOP`. This preserves the active screen rather than constructing a new
  navigation context.

The wake path contains no playback, media-button, PCM, audio-manager, or service
stop action. Its only runtime effect is Rockbox task ownership.

## Accepted integration evidence

On the physical V98 image, audio continued through power-button sleep and one
short Centre press returned directly to Now Playing in just under one second
without visible navigation or select-through. The project owner accepts this
result, together with the no-runtime-delta audit, as the evidence for the P03
ready-for-integration status. It is not promoted to a final pass on a later
integrated candidate.

## Offline validation

Run from the P03 worktree:

```sh
python3 00_tools/validate_y2_beta2_10_centre_button_wake.py
```

Expected result: `12/12 checks passed`.

The validator checks the exact parent/submodule identity, implementation
ancestry, manifest receiver and `singleTask` contract, Rockbox-only post-boot
route guard, both `WAKE_DROPPED` keylayouts and their packaged-image readback
checks, orphan-release ordering, ordinary awake Centre behavior, absence of
audio-control operations, and physical-evidence marker strings.

## Required final integrated physical regression

On the final integrated candidate:

1. Rebuild P03 from that exact accepted baseline and rerun this validator plus
   all affected package and guarded-writer validators.
2. Record the exact package SHA-256 before device access.
3. Start playback and open Now Playing. Sleep with a short Power press and
   confirm audio continues.
4. After at least ten seconds asleep, press Centre once. Require visible
   Rockbox wake within one second, the same Now Playing screen and uninterrupted
   audio, with no pause or navigation.
5. Repeat the single-press sleep/wake cycle five times from Now Playing and five
   times with an actionable menu item highlighted. No wake may select through.
6. Leave Rockbox asleep for at least 30 minutes, then repeat the Centre wake and
   foreground/screen-preservation check.
7. Wake once with Power instead of Centre, then confirm a subsequent awake
   Centre press still activates exactly one highlighted item.
8. Preserve the SD marker and require both the screen-on route-owner marker and
   orphan-release marker, with no Rockbox crash, ANR, process restart, playback
   stop, or route change.

No device access, flash, write, package build, or physical execution was
performed in this P03 audit.
