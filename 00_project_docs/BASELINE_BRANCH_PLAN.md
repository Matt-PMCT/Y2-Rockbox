# Baseline Branch Plan

Newest updates go at the top of this file.

## 2026-07-12 - Branch Order Before Feature Work

Status: planned

Keep `main` as the stable documentation and known-good baseline. Use branches only when there is source behavior to test.

## Branch Sequence

```text
main
  documentation, safety rules, confirmed findings, probe APK source

codex/y2-rockbox-baseline
  first patched Y2 Rockbox APK only
  no future lock/wake/volume feature behavior

codex/y2-lock-power-hold
  power button behaves like an app-level hold/lock control
  wheel input wakes but requires deliberate wheel-rotation unlock

codex/y2-center-wake
  center click wake behavior, if Android delivers the event while screen is off

codex/y2-volume-longpress-skip
  long-press volume up/down for next/previous while preserving short-press volume
```

## Main Branch Rules

- Keep `main` suitable for handoff and recovery.
- Keep safety docs current.
- Keep latest progress at the top of `PROGRESS.md`.
- Keep future features in `FUTURE_FEATURES.md`.
- Do not merge feature behavior until baseline Rockbox works on the Y2.

## Baseline Branch Entry Criteria

Create `codex/y2-rockbox-baseline` only after:

- Probe APK install succeeds through normal Android package installation.
- Probe confirms keycodes or documents any changed mappings.
- Probe confirms storage visibility.
- User explicitly approves building a Y2 Rockbox test APK.

## Baseline Branch Exit Criteria

- First Y2 Rockbox APK builds.
- Manifest has no root/SU permission.
- Manifest has no HOME category.
- App uses normal `MAIN` + `LAUNCHER` behavior.
- Key handling matches confirmed Y2 probe results.
- Storage browser can see confirmed Y2 storage roots.
- No launcher replacement, `/system` write, `/proc` write, firmware flashing, or partition action is involved.
