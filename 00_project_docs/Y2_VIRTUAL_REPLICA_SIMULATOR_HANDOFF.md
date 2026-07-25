# Y2 Virtual Replica Simulator Handoff

Date: 2026-07-17 (Australia/Sydney)

## Status

This work is paused. Finish the current physical-build correction path first, then
return here before building the simulator.

The current `12_build_outputs/y2-simulator` is not the requested tool. It is a
Rockbox UI simulator tree that launches Rockbox directly. It does not model the
Innioasis Y2 firmware package, stock UI boot, LK/recovery button routes, virtual
flashing, or failure logging across the full Y2 boot flow.

## Requested outcome

Build a virtual replica of the Innioasis Y2 test workflow, not just a Rockbox
simulator.

The simulator should:

- start from official Y2 stock firmware every run
- expose a Y2-like stock UI as the base state
- accept the same complete V-build ZIPs from `12_build_outputs`
- perform a virtual flash into the stock baseline
- simulate Y2 boot routes and hardware buttons, especially Volume Down
- show stock, Rockbox, and Boot Settings routes
- collect detailed logs and evidence for Codex debugging
- reject builds before physical flashing when known failure conditions are detected
- reduce physical flashing to only larger stable candidates that need real-world proof

## User answers incorporated

Source files:

- `00_project_docs/Y2_VIRTUAL_DEVICE_SIMULATOR_QUESTIONS.txt`
- `00_project_docs/Y2_VIRTUAL_DEVICE_SIMULATOR_FOLLOWUP_QUESTIONS.txt`

Important decisions:

- First useful version may be behavioral. It does not need to boot the real MT6582
  Android 4.4.2 image as a true hardware emulator.
- The simulator should still feel like a virtual physical Y2, with stock firmware/UI
  as the starting point.
- It may reject builds by static or simulated dynamic inspection, as long as the
  rejection is logged clearly enough to drive the next build.
- The simulator should always begin from official stock, not from a previous failed
  virtual state.
- Do not start automated tests yet. First create the virtual Y2 foundation; virtual
  testing will come shortly after.

## Reality check

A full hardware emulator that boots the real Y2 Android 4.4.2 firmware would be a
separate, high-risk emulator project. The Y2 is an MT6582-family Android device with
board-specific LK, kernel, ramdisk, storage layout, display, power, USB, and hardware
button behavior. Reproducing that in QEMU or another emulator would require device
modeling that is not currently present in the repo.

The practical first simulator should be a behavioral firmware/boot-route harness:

- unpack and validate real Y2 firmware ZIPs
- compare each build against official stock
- model the known boot sequence and route decisions
- model Y2 button inputs using confirmed Android keycodes
- inspect changed `lk.bin`, `boot.img`, `recovery.img`, `system.img`, APKs, and
  route scripts
- simulate known timing windows and environment availability
- emit evidence in the same style as physical test captures

This will not prove a build passes on hardware, but it can catch many failures before
physical flashing. V55 is the example: a simulator should have flagged the
`post-fs-data` Java `am` dispatch risk, missing `BOOTCLASSPATH` proof, and unbounded
retry-counter defect before the physical Volume Down test.

## Existing facts to model

Confirmed Y2 baseline:

```text
Device: Innioasis Y2
Firmware/system version: 3.1.7
Android base: Android 4.4.2 / SDK 19
Platform/SoC: MediaTek MT6582 family
Board/platform: eastaeon82_wet_kk
Partition layout: MBR/EBR
Stock firmware root: Y2 - Stock/y2_v3.1.7-20260601/y2_v3.1.7-20260601
```

Confirmed key map:

```text
19 = wheel/up movement
20 = wheel/down movement
21 = left / previous
22 = right / next
4  = back
85 = play/pause
66 = center / OK
24 = volume up
25 = volume down
```

Boot-route intent from `BOOT_FLOW_QUESTIONS.txt`:

```text
No button = configured default, initially Rockbox
MENU = Stock
Center = Boot Settings
Left = Default/no-button action
Right = Default/no-button action
Play/Pause = Default/no-button action
Volume Down = current firmware route under test for Rockbox in V39+ route builds
Volume Up = Boot Settings in V39+ route builds
Both Volume Up + Volume Down = LK fastboot in V39+ route builds
```

Known first simulator failure class:

```text
V55 passed no-key stock boot.
V55 failed cold Volume Down route.
LK/recovery selection worked.
Native Binder readiness and primary-storage mount worked.
Route failed because the recovery post-fs-data service launched Java `am` without
an Android BOOTCLASSPATH.
All 72 `am` clients failed before Activity Manager received a broadcast.
The retry counter also became unbounded because `expr` was unavailable/unusable.
```

## Proposed work outline

### Phase 1: virtual firmware workspace

Create a new simulator workspace separate from the existing Rockbox UI simulator,
for example:

```text
00_tools/y2_virtual_device/
12_build_outputs/y2-virtual-device/
```

Core behavior:

- reset virtual device state from official stock
- select a V-build ZIP
- unpack it into a run-specific evidence folder
- validate package shape using existing firmware validation logic where possible
- compute partition/file diffs against stock
- record virtual flash manifest and hashes

### Phase 2: virtual flasher

Implement a virtual flashing layer that applies ZIP contents into a synthetic device
state instead of touching hardware.

It should track:

- critical partitions changed
- system image changed files
- boot/recovery ramdisk scripts changed
- LK changes relevant to key routing
- APK changes and manifest route receivers
- stock baseline reset status

It should not modify the real Y2 or call any physical flashing tool.

### Phase 3: boot-route model

Implement a route model for:

- no-key stock boot
- Volume Down Rockbox route
- Volume Up Boot Settings route
- both-volume LK fastboot route
- stock UI visibility/popup failure states
- fallback route through Android boot-complete when explicitly intended

The first model should be evidence-driven from V39 through V55 docs and logs.

### Phase 4: build rejection checks

Add checks that produce actionable logs rather than silent pass/fail:

- Java `am` use before proven `BOOTCLASSPATH`
- unbounded or external-tool-dependent retry loops in early init scripts
- missing route broadcast receiver or changed package/action names
- storage-readiness assumptions before `/storage/sdcard0` is mounted
- stock HOME visibility where the route contract forbids it
- unsafe critical partition changes
- stale or missing changed artifacts inside the ZIP
- mismatched hashes versus declared `.sha256.txt`

### Phase 5: virtual Y2 UI shell

After the headless virtual device foundation exists, add a UI that resembles the Y2.

Required controls:

- virtual power
- Volume Up
- Volume Down
- center/OK
- menu/back where applicable
- left/right
- play/pause
- wheel up/down
- reset to stock
- flash selected build
- export evidence

Required screens:

- stock Y2 UI state
- Boot Settings state
- Rockbox route state
- failure/log state

The UI should be driven by the same simulator state engine as the headless tool, so
Codex can still run it from PowerShell and inspect logs.

## Suggested command shape later

Do not implement yet unless simulator work is resumed.

Possible first command interface:

```powershell
python 00_tools\y2_virtual_device\y2_virtual_device.py reset-stock
python 00_tools\y2_virtual_device\y2_virtual_device.py flash "12_build_outputs\y2-v56-....zip"
python 00_tools\y2_virtual_device\y2_virtual_device.py boot --button volume-down
python 00_tools\y2_virtual_device\y2_virtual_device.py export-evidence
```

Possible all-in-one dry run:

```powershell
python 00_tools\y2_virtual_device\y2_virtual_device.py run `
  --stock "Y2 - Stock\y2_v3.1.7-20260601\y2_v3.1.7-20260601" `
  --build "12_build_outputs\y2-v56-....zip" `
  --button volume-down
```

## Evidence output goal

Each virtual run should produce a folder similar to:

```text
12_build_outputs/y2-virtual-device/runs/YYYYMMDD-HHMMSS-build-name/
  manifest.json
  stock-baseline.json
  virtual-flash.json
  partition-diff.json
  route-model.json
  boot-trace.txt
  failure-analysis.md
  logs/
```

The simulator should make the next build task obvious. For example:

```text
FAIL: recovery post-fs-data route uses Java am before BOOTCLASSPATH is proven.
FAIL: route dispatch retry loop has no bounded counter if expr is unavailable.
PASS: LK Volume Down route points at Rockbox/recovery path.
PASS: no-key route leaves stock baseline selected.
```

## Deferred questions

These do not block current build work, but should be resolved before implementation:

1. What exact stock UI visual reference should be used for the virtual shell?
2. Should the UI be a browser app, desktop app, or terminal-first tool with later UI?
3. Should virtual failures be scored as hard fail, warning, or unknown when hardware
   behavior cannot be proven?
4. Which physical logs should be normalized first into machine-readable fixtures:
   V39, V52, V53, V54, or V55?
5. Should the simulator include deliberate contamination states later, even though
   first version always resets to stock?

## Resume instruction

When simulator work resumes:

1. Re-read this handoff.
2. Re-read the latest build handoff, because V56+ may change the route model.
3. Do not reuse `12_build_outputs/y2-simulator` as the full simulator. Treat it as
   Rockbox-only reference output.
4. Build the virtual firmware workspace first.
5. Keep all simulator runs offline and non-destructive.
