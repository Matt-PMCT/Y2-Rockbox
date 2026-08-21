# Beta v1.2.0 Gate Priority Table

Date: 2026-08-21

Status: **RELEASE BLOCKED**

Fastboot and the simultaneous-volume chord are outside Beta v1.2 scope. They
are not features or test gates and do not block progression. The supported
installation/recovery lane remains the guarded updater and powered-off pinhole
procedure.

Original gate numbers remain stable in branch names. `P01`–`P16` define current
integration priority.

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
| P10 | PictureFlow artwork and cache | `beta2/08-pictureflow-cache-artwork` | **Ready for test** |
| P11 | Volume long-press track skipping | `beta2/12-volume-long-press-skip` | **In progress** |
| P12 | FM radio | `beta2/14-fm-radio` | **In progress** |
| P13 | Boot sequence, feedback, and presentation | `beta2/01-boot-feedback-presentation` | **Not yet started** |
| P14 | Final Stock-overlay and cross-route regression | `beta2/04-rockbox-stock-overlay-suppression` | **Not yet started** |
| P15 | Stock rollback and recovery | `beta2/15-stock-rollback-recovery` | **Not yet started** |
| P16 | Final full-build and release evidence | `beta2/16-final-release-evidence` | **Not yet started** |

`Merged` records an accepted focused result whose branch work is contained in
`main`. A final integrated regression may still remain before release.
`Ready for integration` means branch work exists but integration, rebuild, or
required physical acceptance remains open.
`Ready for test` means an exact focused candidate is built and validated but
still requires its approved physical gate. P14 retains its earlier pass as
historical evidence and is intentionally not started as the final release check.

Integrity V3 passed its focused physical gate and is the accepted development
baseline for P10 onward. Its exact package SHA-256 is
`0e800fdbc28231dbf3dea3b64580cd3799b03ce290396eb7b8098d21f3e9f35c`;
implementation commit is `66175e47de63d2ed047629e3ddc92976bb17a1eb`;
and Rockbox submodule commit is
`fc7e0796b52a850b0672b15185dfed9980375c85`. P10 integration and rebuild are
complete: V3 SHA-256 is
`6bdea5a57e7ad5a598abfffc562fe56eb6b5f30fc85ce406b64e5ed80940e9aa`.
It passed Integrity V3 `20/20`, focused P10 `17/17`, guarded writer `7/7`, and
execution wrapper `7/7` offline gates. The old P10 V2 package is superseded and
must not be flashed. Focused physical PictureFlow acceptance remains open.

Later branches may be integrated before earlier priorities when they add no
conflicting runtime delta and the project owner accepts existing physical and
offline evidence. Runtime-changing candidates still require ordered integration
and exact combined-candidate validation.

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

## Test-build baseline rule

Every new physical-test build must contain the integration owner's latest local
`main` commit. The integration owner merges accepted work into `main`, then
merges that baseline into each active feature branch. Branch agents must verify
`git merge-base --is-ancestor main HEAD` exits `0` immediately before building
and record both full commit hashes with the candidate. A candidate built before
`main` advances is superseded until it is rebuilt and revalidated.

The ancestry check is necessary but not sufficient. The current artifact lock
is `config/y2-beta2-current-accepted-baseline.json`. Until another baseline is
physically accepted and that lock is intentionally advanced, every candidate
must use the exact Integrity V3 package as its firmware input and retain its
submodule fixes. Rebuilding from V99/V88, the P09 package, Integrity V2, or the
old P10 package is prohibited even if Git ancestry appears correct.
