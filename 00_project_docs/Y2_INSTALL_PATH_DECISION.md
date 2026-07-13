# Y2 Install Path Decision

Date: 2026-07-13

## Current Decision

Use the Y1-style firmware package install method as the primary Y2 bring-up path.

ADB and PackageInstaller discovery are now optional nice-to-have routes, not the main blocker. The official Innioasis Y2 firmware package and support recovery PDF give us a vendor-supported stock restore lane, so the project should move from "find stock APK install access" to "build a Y2-specific firmware package safely."

If ADB or PackageInstaller access is discovered later, switch back to it for inspection and APK installation because it is still lower-risk than firmware flashing. Until that happens, proceed with the firmware-package path.

Important distinction:

```text
Same method class as Y1: yes.
Same Y1 files/packages: no.
```

The Y2 path must be based only on the official Y2 3.1.7 package:

```text
Y2/y2_v3.1.7-20260601/y2_v3.1.7-20260601
```

Never use Y1 ROMs, Y1 scatter files, Y1 preloaders, or Y1 updater outputs on the Y2.

## Why The Decision Changed

Earlier planning kept the firmware route behind a read-only dump gate because recovery confidence was incomplete.

That has changed:

- Innioasis support supplied the Y2 firmware package.
- Innioasis support supplied the Y2 recovery/flashing PDF.
- Local analysis confirms the package is Y2-shaped: MT6582, `eastaeon82`, correct preloader and scatter.
- Local updater source contains a Y2 SP Flash config using the same full restore model as the Y1 flow.
- The Y2 has already been observed in MediaTek low-level USB states needed by the restore path.

This does not make modified firmware risk-free. It does make the official stock restore path credible enough to stop spending primary effort on hidden ADB.

## New Primary Track: Y2 Firmware Package

Goal:

```text
Create and test a Y2-specific modified firmware package that installs an Android-hosted app.
```

Staged order:

1. Keep the official stock restore package unchanged and validated.
2. Keep a dry-run validator that refuses Y1 markers and reports the exact partition write plan.
3. Use the no-FILL probe system-app prototype first.
4. Flash only the probe prototype before any Rockbox package.
5. If probe launch/key/storage behavior is acceptable, build a Rockbox app/resources prototype.
6. Defer button-select/dual-launch behavior until Rockbox itself is confirmed running.

## First Device-Facing Prototype

The first modified package should be:

```text
12_build_outputs/y2-probe-system-prototype
```

Expected diff from official stock:

```text
system.img only
```

Critical files must remain byte-identical to stock:

```text
preloader_eastaeon82_wet_kk.bin
MBR
EBR1
EBR2
lk.bin
boot.img
recovery.img
secro.img
```

Current flashable candidate, if a later physical session is approved:

```text
12_build_outputs/y2-probe-system-prototype-rom-v4-nofill-0644.zip
```

The earlier v1/v2/v3 probe zips are superseded. The v2 flash failed with `S_DA_SDMMC_WRITE_FAILED (3154)` after `FormatAll`; offline analysis points to sparse `system.img` FILL chunks as the likely package compatibility issue. The current v4 package removes FILL chunks and sets the probe APK mode to `0644`.

The probe APK is intentionally small and harmless. It is used to prove:

- Android can launch the added app.
- Y2 key events are visible to third-party/system apps.
- `/storage/sdcard0` and `/storage/sdcard1` behave as expected.
- App lifecycle/audio assumptions are sane enough to justify a Rockbox prototype.

## ADB / PackageInstaller Track

ADB is no longer the primary unblocker.

Support update: Innioasis replied on 2026-07-13 at 19:31 that they can only provide firmware for flashing and that the Y Player does not support installing other applications.

Follow-up support update: Innioasis also replied that `Y2 does not support downloading third-party apps in APK format.`

Use ADB or PackageInstaller only if it appears naturally, independent research finds a real route, or a future support answer contradicts the current vendor responses. If it appears, use it for inspection and APK install before doing further firmware flashing.

Closed as primary work:

- repeating stock File Manager APK-open tests
- repeating powered-on `adb devices` checks in the same USB state
- repeating HTC-style mass-storage ADB-enable commands
- treating powered-off MediaTek preloader/BROM states as Android ADB

## Device Needed?

Not needed for:

- doc updates
- package validation
- hash/diff checks
- system image offline inspection
- dry-run command planning

Needed for:

- stock restore rehearsal
- flashing the probe prototype
- confirming the probe app appears/launches
- any later Rockbox firmware prototype

## Current Execution Gate

Before plugging in for the next test session:

1. Revalidate the official stock package.
2. Revalidate the no-FILL probe prototype against official stock.
3. Confirm the only changed required file is `system.img`.
4. Confirm no critical restore files changed.
5. Prepare a device-session runbook that starts with stock restore readiness and then flashes only the no-FILL probe prototype.

The next physical session should not chase ADB first. It should use the official restore process and Y2-specific package validation as the safety basis.
