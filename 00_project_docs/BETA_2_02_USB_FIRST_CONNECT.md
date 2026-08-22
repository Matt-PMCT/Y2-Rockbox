# Beta V2 Item 2 — USB First Connect

Status: **FOCUSED PHYSICAL PASS — P12 FINAL INTEGRATED REGRESSION OPEN**

The original result remains accepted evidence. Later integrated changes must
repeat this gate on the exact release candidate before final closure; see
`BETA_2_GATE_EXECUTION_ORDER.md`.

Branch: `beta2/02-usb-first-connect`

## Acceptance evidence

- Rockbox first insertion opened USB Storage after approximately three seconds.
- Stock first insertion opened USB Storage after approximately four seconds.
- Stock presented an immediately active `Turn on USB storage` button.
- Direct unplug without enabling mass storage returned cleanly to the active
  route on both Rockbox and Stock.
- No second insertion was required and no crash, freeze, or foreground-route
  error occurred.

The accepted v6 baseline already satisfies this item, so no runtime source
change was required on this branch. Full enable/eject/disable/unplug behavior is
owned by checklist item 3 and its separate branch.
