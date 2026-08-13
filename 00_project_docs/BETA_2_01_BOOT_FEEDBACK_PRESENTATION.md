# Beta 2 Issue 01: Boot Feedback and Presentation

Active branch: `beta2/01-boot-feedback-presentation`

## Version history

### v1 — V99 physical result: failed

V99 is the immutable v1 baseline for this issue. Its full package SHA-256 is
`259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81`.

Observed no-button cold boot:

- the panel backlight turned on;
- approximately four seconds later, the first haptic and SPYCE animation began;
- the device then reached the Rockbox root UI;
- MacClassic-Dark remained selected.

The destination and configuration-preservation parts passed. The coordinated
first-feedback requirement failed because the illuminated blank interval makes
the device appear stalled.

## V99 SD evidence

The user supplied the Y2 microSD card after the test. It was mounted read-only
for analysis as `SD_CARD`; no card files were changed.

Relevant captured files:

- `Y2_V81_DEBUG/20220103-151036-rockbox-route-e351ba12-d0e3-46fb-b93d-4b5a92df9926-117/03-bootprof.txt`
- `Y2_V81_DEBUG/20220103-151036-rockbox-route-e351ba12-d0e3-46fb-b93d-4b5a92df9926-117/08-route-dispatch.txt`
- `Y2_V81_DEBUG/20220103-151036-rockbox-route-e351ba12-d0e3-46fb-b93d-4b5a92df9926-117/app-y2_rockbox_v99_runtime_completion_marker.txt`
- `y2_rockbox_v99_runtime_completion_marker.txt`

Monotonic boot profile:

| Stage | Time from boot |
|---|---:|
| Preloader complete | 0.421 s |
| LK complete | 1.473 s |
| Kernel init complete | 2.369 s |
| Android init starts | 4.036 s |
| eMMC mount starts | 4.232 s |
| eMMC mount completes | 4.498 s |

V99's first haptic is inserted in the init-shell route script and therefore
cannot run before Android init. LK owns the earlier panel/backlight transition.
This explains the physical four-second separation and proves that another
Android scheduling adjustment cannot meet the acceptance criterion.

The application marker begins much later, around 61.5 seconds elapsed, and
shows V99's root route dispatch, 39-frame Android animation shield, resource
refresh, and final native readiness. It is useful for the late handoff but
cannot fix first power-on feedback.

## v2 implementation boundary

The first coordinated feedback must move into the pre-Android boot chain.
Boot-v2 work therefore targets LK-level display and haptic ownership while
preserving:

- accepted V88 preloader and LK safety behavior as the binary preimage;
- Volume Up to Stock;
- Volume Down to Boot Settings;
- both-volume fastboot safety;
- charging and error display paths;
- unchanged boot and recovery kernels unless separately justified;
- Android's continuous animation shield for the later handoff.

The v2 candidate must not be built for physical use until exact binary
preimages, patch offsets, control-flow targets, and rollback hashes pass an
offline validator. Any uncertain LK modification remains analysis-only.

## Acceptance criteria

- [ ] Backlight, first haptic, and the first visible animation frame begin as
  one coordinated power-on event.
- [ ] No backlight-only, static-logo, dim-logo, or black interval.
- [ ] Animation remains continuous until the selected UI owns the display.
- [ ] No-button boot reaches Rockbox cleanly.
- [ ] Volume-Up boot reaches Stock cleanly.
- [ ] Volume-Down boot reaches Boot Settings cleanly.
- [ ] Both-volume fastboot safety remains intact.
