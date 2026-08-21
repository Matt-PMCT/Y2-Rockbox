# Beta v1.2.0 Gate Execution Order

Date: 2026-08-21

Status: **AUTHORITATIVE PRIORITY ORDER — RELEASE BLOCKED**

This document defines the order in which Beta v1.2.0 work is integrated and
physically accepted. The original gate numbers remain stable identifiers for
their history and branch names. The `P01`–`P16` labels below are execution
priorities, not branch renames.

The previous checklist treated a focused physical pass as if the gate could
remain closed after later system integration. That is no longer sufficient.
A focused pass is retained as evidence, but any gate affected by later boot,
route, process, system-image, or application changes must pass again on the
combined release candidate before Beta v1.2.0 is approved.

Implementation and review may run in parallel in isolated Git worktrees.
Integration, candidate building, physical flashing, and final acceptance remain
sequential. Every candidate must be rebuilt from the latest accepted integration
baseline before its physical result can close a release gate.

## Ordered gate branches and status

| Priority | Gate label | Branch | Status |
|---|---|---|---|
| P01 | Bluetooth: combined Rockbox + Stock | `beta2/07-bluetooth-stock-ui` | **Merged** |
| P02 | Centre-button screen wake | `beta2/10-centre-button-wake` | **Merged** |
| P03 | Now Playing navigation | `beta2/11-now-playing-navigation` | **Merged** |
| P04 | Boot Settings and route persistence | `beta2/13-boot-settings-route-persistence` | **Merged** |
| P05 | Time/date final regression | `beta2/05-time-date-persistence` | **Merged** |
| P06 | Wheel vibration final regression | `beta2/06-wheel-vibration-intensity` | **Merged** |
| P07 | USB first-connect final regression | `beta2/02-usb-first-connect` | **Merged** |
| P08 | USB storage lifecycle final regression | `beta2/03-usb-storage-lifecycle` | **Merged** |
| P09 | User data flow and configuration preservation | `beta2/09-user-data-config-preservation` | **Merged** |
| P10 | PictureFlow artwork and cache | `beta2/08-pictureflow-cache-artwork` | **Ready for integration** |
| P11 | Volume long-press track skipping | `beta2/12-volume-long-press-skip` | **In progress** |
| P12 | FM radio | `beta2/14-fm-radio` | **In progress** |
| P13 | Boot sequence, feedback, and presentation | `beta2/01-boot-feedback-presentation` | **Not yet started** |
| P14 | Final Stock-overlay and cross-route regression | `beta2/04-rockbox-stock-overlay-suppression` | **Not yet started** |
| P15 | Stock rollback and recovery | `beta2/15-stock-rollback-recovery` | **Not yet started** |
| P16 | Final full-build and release evidence | `beta2/16-final-release-evidence` | **Not yet started** |

`Merged` records an accepted focused result whose branch work is contained in
`main`. A final integrated regression may still remain before release.
`Ready for integration` means offline branch work exists but integration,
rebuild, and any required physical acceptance remain open.
`Ready for test` means an exact focused candidate is built and validated but
still requires its approved physical gate. P14 retains its earlier pass as
historical evidence and is intentionally not started as the final release check.

## Dependency and integration policy

The active integration order is strictly P01 through P16. An agent may inspect,
design, implement, or offline-test a later priority in parallel, but it must not
claim a final pass or publish a release candidate from an older baseline.

Before a priority enters physical acceptance:

1. Every earlier priority must be integrated or explicitly recorded as having no
   code delta.
2. The branch must incorporate the latest accepted integration baseline without
   discarding either side's work.
3. Its exact candidate must be rebuilt deterministically and pass its offline
   validators and guarded-writer checks.
4. The physical test must use that exact hash.
5. Evidence and the authoritative checklist must be updated before the next
   priority is accepted.

## Order rationale

- P09 establishes the preservation inventory and comparison flow before more
  test packages are installed. P16 must repeat the complete preservation proof
  on the final package.
- P10–P12 complete the remaining bounded application features, including the
  still-release-blocking FM gate omitted from the proposed list.
- P13 intentionally follows the feature work because boot changes cross route,
  process, system-image, and presentation boundaries.
- P14 is the final combined Rockbox/Stock overlay regression after boot work.
- P15 proves rollback/recovery on the integrated candidate, then P16 performs
  the deterministic full build and collects final release evidence.

## Current handoff

The latest accepted local integration baseline is the current `main`. It
contains all work now labelled P01–P08. Existing P09–P13 packages built before
that baseline are superseded and must be rebuilt before physical use.

The P10 PictureFlow worktree still has uncommitted work. That work must be
committed by its owning agent before the integration owner merges the current
`main`; until then, P10 must not produce or reuse a physical-test candidate.
