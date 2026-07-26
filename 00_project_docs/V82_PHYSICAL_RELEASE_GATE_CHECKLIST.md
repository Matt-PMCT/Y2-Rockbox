# V82 Physical Release Gate Checklist

Status: **FAILED at changed-map save. V82 is rejected; do not release or
reflash it.**

Physical evidence and the next-build plan:
`00_project_docs/Y2_V82_PHYSICAL_FAILURE_AND_V83_PLAN.md`

Candidate: Y2 V82 Settings Commit

Artifact:
`build-intermediates/y2-v82-settings-commit.zip`

Expected size: `366,779,768` bytes

Expected SHA-256:
`BDA35D7C730F6228717626848ACA79E01CA5DDAB8F03F22F29544B77756C0073`

This is a hard release gate. Record PASS or FAIL for every item. Stop on the
first hard failure; do not compensate by formatting, mixing packages, or
repeatedly flashing.

## 1. Preconditions

- [ ] The Y2 is identified as the Innioasis Y2 running the official 3.1.7
  baseline; no Y1 package is present in the test directory.
- [ ] The official Y2 3.1.7 recovery package and proven recovery instructions
  are available locally.
- [ ] User data and the current `.rockbox` directory are backed up.
- [ ] The battery has sufficient charge for the complete session.
- [ ] The known-good USB cable and proven SP Flash Tool environment are ready.
- [ ] A diagnostic microSD is inserted and has enough free space.
- [ ] The candidate is copied to a short, non-cloud-synchronised test path.
- [ ] The candidate size and SHA-256 exactly match the values above.
- [ ] `python .\00_tools\validate_y2_v82_settings_commit.py` passes 13/13 plus
  generic validation immediately before the physical session.

Operator: ____________________

Date/time: ____________________

Pre-test firmware state: ____________________

## 2. Flash gate

- [ ] Extract the candidate into a new empty directory.
- [ ] Load only its `MT6582_Android_scatter.txt`.
- [ ] Confirm every selected path resolves inside that one extracted directory.
- [ ] Select **Download Only**.
- [ ] Confirm **Format All** and **Firmware Upgrade** are not selected.
- [ ] Start the proven powered-off Y2 connection procedure.
- [ ] Do not disturb the cable or computer until SP Flash Tool reports success.
- [ ] Disconnect USB before the first cold boot.

Result: PASS / FAIL

Notes: ________________________________________________________________

## 3. Boot Settings direct route

1. Start fully powered off.
2. Hold Volume Down before pressing Power.
3. Keep it held until the normal haptic release cue.

- [ ] Boot Settings opens directly.
- [ ] No crash dialog, black stall, Stock overlay, or repeated Starting loop
  appears.

Result: PASS / FAIL

## 4. Changed-map save and automatic restart

Set exactly:

```text
No button = Y2 Stock
Volume Up = Rockbox
Volume Down = Boot Settings
```

- [ ] All three destinations are visibly distinct.
- [ ] Selecting Save shows `Saving...`.
- [ ] It then shows `Saved - restarting...`.
- [ ] The device restarts automatically within 20 seconds.
- [ ] There is no timeout or manual reboot.

Observed restart time: __________ seconds

Result: PASS / FAIL

## 5. Persisted route matrix

Always begin each row from fully powered off with USB disconnected.

| Input | Required destination | Result |
|---|---|---|
| No volume button | Stable Y2 Stock | PASS / FAIL |
| Volume Up | Stable Rockbox | PASS / FAIL |
| Volume Down | Boot Settings | PASS / FAIL |

- [ ] No route shows the wrong UI before or after its destination.
- [ ] The saved mapping survives all three cold boots.

## 6. Idempotent save

In Boot Settings, save the same map again.

- [ ] `Saving...` appears.
- [ ] `Saved - restarting...` appears.
- [ ] Automatic restart completes within 20 seconds.
- [ ] All three routes remain unchanged.

Result: PASS / FAIL

## 7. Invalid-map protection

Attempt to assign one destination to two inputs.

- [ ] Save is blocked locally.
- [ ] No success acknowledgement or restart occurs.
- [ ] After leaving and reopening Boot Settings, the last valid map remains.
- [ ] The three valid cold-boot routes still work.

Result: PASS / FAIL

## 8. Fixed fastboot safety route

From fully powered off, hold both volume buttons before pressing Power.

- [ ] The fixed fastboot route opens.
- [ ] It is unaffected by the remapped three-way route table.
- [ ] The device can be exited or powered off using the already proven safe
  procedure.

Result: PASS / FAIL

## 9. Rockbox functional regression

Boot Rockbox with Volume Up.

- [ ] Rockbox opens once without Stock appearing.
- [ ] Wheel up/down navigation works.
- [ ] Previous and Next work.
- [ ] Centre/OK works.
- [ ] Back works.
- [ ] Play/Pause works.
- [ ] Volume Up/Down controls audio volume inside Rockbox.
- [ ] A real track plays from internal storage.
- [ ] A real track plays from microSD.
- [ ] OneBitMono fills the expected menu width without clipping.
- [ ] No crash dialog or persistent top-row/display artifact appears.

Test track(s): _________________________________________________________

Result: PASS / FAIL

## 10. Power and wake regression

Complete five consecutive sleep/centre-wake cycles:

| Cycle | Sleep | Centre wake | UI/audio stable |
|---|---|---|---|
| 1 | PASS / FAIL | PASS / FAIL | PASS / FAIL |
| 2 | PASS / FAIL | PASS / FAIL | PASS / FAIL |
| 3 | PASS / FAIL | PASS / FAIL | PASS / FAIL |
| 4 | PASS / FAIL | PASS / FAIL | PASS / FAIL |
| 5 | PASS / FAIL | PASS / FAIL | PASS / FAIL |

- [ ] A roughly three-second Power hold performs the expected power action.
- [ ] No Stock power UI, black-screen lockout, or delayed wake regression
  occurs.

Result: PASS / FAIL

## 11. USB and theme round trip

- [ ] Start USB export from Rockbox.
- [ ] The expected storage volumes appear on the computer.
- [ ] Read a known file from internal storage.
- [ ] Read a known file from microSD.
- [ ] Safely eject every exposed Y2 volume.
- [ ] Disable USB storage if the device requests it.
- [ ] Disconnect the cable.
- [ ] Storage remounts and Rockbox returns without Stock takeover.
- [ ] Playback works after USB return.
- [ ] Apply a known-compatible theme.
- [ ] Cold boot Rockbox and confirm the theme persists.

Theme: ____________________

Result: PASS / FAIL

## 12. Diagnostic evidence gate

Power the Y2 off before removing the diagnostic microSD.

- [ ] Copy the complete V81-named debug folder and root marker files without
  editing them.
- [ ] Hash the copied evidence and confirm zero copy mismatches.
- [ ] Preserve the original SD until the copied evidence is accepted.
- [ ] Confirm one non-empty request ID appears consistently in:

```text
settings_broker=received ... transport=run-as
settings_broker=verified ...
settings_broker=acknowledged ... status=ok
settings_broker=reboot ...
```

- [ ] No `request-access-failed`, empty request ID, response write failure,
  rejected valid permutation, or save timeout appears.

Request ID: ____________________

Evidence copy path: ____________________

Evidence SHA-256 manifest: ____________________

Result: PASS / FAIL

## 13. Official-stock rollback gate

Only begin after V82 evidence is safely copied.

- [ ] Restore the exact official Y2 3.1.7 package using the proven documented
  recovery flow and **Download Only**.
- [ ] Official Stock cold boots normally.
- [ ] Display, audio, buttons, sleep/wake, power, USB, internal storage, and
  microSD behave as expected.
- [ ] No V82 Rockbox route or modified boot behavior remains.

Result: PASS / FAIL

## Final decision

V82 release gate: PASS / FAIL

Official-stock rollback: PASS / FAIL

Release recommendation:

- [ ] Release candidate accepted.
- [ ] Release stopped; preserve all evidence and investigate.

Operator notes:

________________________________________________________________________

________________________________________________________________________

Any timeout, empty request ID, wrong route, missing restart, flash error,
Stock overlay on the Rockbox route, power regression, USB regression, evidence
copy mismatch, or rollback failure is a release stop.
