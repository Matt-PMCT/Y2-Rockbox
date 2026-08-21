# Beta V2 Track Seeking

Date: 2026-08-21

Priority: **P10**

Status: **Merged**

Community origin: requested in the public Beta V1 Reddit discussion and now
confirmed as an included Beta V2 feature.

## Included behavior

On Now Playing, hold Previous to seek backward or hold Next to seek forward.
Releasing the held button stops seeking and resumes normal playback. Short
Previous/Next presses retain their normal track-navigation behavior.

## Implementation and retained evidence

- The implementation entered the V90–V92 runtime lineage and is contained in
  current `main`; the initial parent-repository implementation commit is
  `07af0eb`.
- The retained V95 physical matrix records backward and forward seeking as a
  pass, including stopping correctly on release. See
  `Y2_SESSION_HANDOFF_20260805_V95_PHYSICAL_SITREP.md`.
- On 2026-08-21, the project owner booted the current integrated Y2 into
  Rockbox, selected and played a track from the database, then physically
  confirmed both forward and backward seeking work.

No separate feature branch remains to integrate. Track Seeking is an included
Beta V2 feature and retains normal final-candidate regression coverage.
