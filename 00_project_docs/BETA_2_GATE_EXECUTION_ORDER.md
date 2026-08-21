# Beta v1.2.0 Gate Priority Table

Date: 2026-08-21

Status: **RELEASE BLOCKED**

Original gate numbers remain stable in branch names. `P01`–`P16` define current
integration priority.

| Priority | Gate label | Branch | Status |
|---|---|---|---|
| P01 | Bluetooth: combined Rockbox + Stock | `beta2/07-bluetooth-stock-ui` | **Passed - Merged** |
| P02 | PictureFlow artwork and cache | `beta2/08-pictureflow-cache-artwork` | **Ready for integration** |
| P03 | Centre-button screen wake | `beta2/10-centre-button-wake` | **Passed - Merged** |
| P04 | Now Playing navigation | `beta2/11-now-playing-navigation` | **Passed - Merged** |
| P05 | Volume long-press track skipping | `beta2/12-volume-long-press-skip` | **In progress** |
| P06 | Boot Settings and route persistence | `beta2/13-boot-settings-route-persistence` | **Passed - Merged** |
| P07 | FM radio | `beta2/14-fm-radio` | **In progress** |
| P08 | Boot feedback and presentation | `beta2/01-boot-feedback-presentation` | **Not yet started** |
| P09 | User data and configuration preservation | `beta2/09-user-data-config-preservation` | **In progress** |
| P10 | Time/date final regression | `beta2/05-time-date-persistence` | **Passed - Merged** |
| P11 | Wheel vibration final regression | `beta2/06-wheel-vibration-intensity` | **Passed - Merged** |
| P12 | USB first-connect final regression | `beta2/02-usb-first-connect` | **Passed - Merged** |
| P13 | USB storage lifecycle final regression | `beta2/03-usb-storage-lifecycle` | **Passed - Merged** |
| P14 | Final Stock-overlay and cross-route regression | `beta2/04-rockbox-stock-overlay-suppression` | **Not yet started** |
| P15 | Stock rollback and recovery | `beta2/15-stock-rollback-recovery` | **Not yet started** |
| P16 | Final release evidence | `beta2/16-final-release-evidence` | **Not yet started** |

`Passed - Merged` records an accepted focused result whose branch work is
contained in `main`. A final integrated regression may still remain before
release.
`Ready for integration` means branch work exists but integration, rebuild, or
required physical acceptance remains open.
`Ready for test` means an exact focused candidate is built and validated but
still requires its approved physical gate. P14 retains its earlier pass as
historical evidence and is intentionally not started as the final release check.

Later branches may be integrated before earlier priorities when they add no
conflicting runtime delta and the project owner accepts existing physical and
offline evidence. Runtime-changing candidates still require ordered integration
and exact combined-candidate validation.

## Test-build baseline rule

Every new physical-test build must contain the integration owner's latest local
`main` commit. The integration owner merges accepted work into `main`, then
merges that baseline into each active feature branch. Branch agents must verify
`git merge-base --is-ancestor main HEAD` exits `0` immediately before building
and record both full commit hashes with the candidate. A candidate built before
`main` advances is superseded until it is rebuilt and revalidated.
