# No Support Response Fallback Plan

Date: 2026-07-13

## Purpose

This plan defines what to do if Innioasis support does not reply with an ADB, Developer Options, or APK sideload procedure.

The goal is still:

```text
Run Rockbox on Y2 while preserving stock firmware and recovery options.
```

The fallback strategy is staged. Do not skip straight to firmware modification.

## Current Blocker

Confirmed on stock Y2 firmware 3.1.7:

- `probe.apk` is visible on internal storage and microSD.
- Stock File Manager cannot open it.
- PackageInstaller does not appear.
- No Developer Options, USB debugging, Security, Unknown sources, Applications, or build-number unlock route is visible.
- Normal powered-on USB exposes storage, not ADB.

Offline firmware analysis confirms useful Android components exist, but stock UI does not expose them.

## Path A - Exhaust Normal Android Entry Points

Risk:

```text
Low
```

Work items:

1. Install Android SDK Platform Tools on the Windows host.
2. Re-test normal powered-on USB with:

```text
adb devices
```

3. Test while the Y2 is in each available USB state:
   - normal powered on
   - USB storage mode started
   - USB storage mode stopped/ejected
   - powered off then connected

4. Do not run `adb install` unless the device appears as an authorized or usable ADB device.

Exit condition:

- If ADB appears, install only `probe.apk` first.
- If ADB never appears, proceed to Path B.

## Path B - Offline Hidden Entrypoint Search

Risk:

```text
Low
```

Work items:

1. Continue static analysis of the Y2 launcher and settings apps for:
   - hidden button sequences
   - unlisted menus
   - factory/test panels
   - secret-code senders
   - exported activity bridges
   - package names that can launch `com.mediatek.filemanager`

2. Build an offline map of exported activities from:
   - `Settings.apk`
   - `FileManager.apk`
   - `PackageInstaller.apk`
   - `MyLauncher.apk`

3. Document whether any route can be triggered from visible stock UI.

Exit condition:

- If a reachable route is found, use it only to launch Development Settings, standalone MediaTek FileManager, or PackageInstaller.
- If no reachable route exists, proceed to Path C.

## Path C - Build A Dry-Run Y2 Updater Validator

Risk:

```text
Low, if dry-run only
```

Purpose:

Create tooling that understands Y2 firmware packages without writing to the device.

Required behavior:

- Accept a Y2 firmware folder or `rom_y2.zip`.
- Verify this is Y2, not Y1:
  - MT6582 scatter
  - `preloader_eastaeon82_wet_kk.bin`
  - expected Y2 image set
- List every partition that a full updater would write.
- Hash every image.
- Compare package images against the preserved official Y2 3.1.7 files.
- Print SP Flash Tool and MTKClient command plans.
- Refuse to execute writes.

Exit condition:

- We understand the exact Y2 restore package format and write plan.
- Proceed to Path D only after dry-run tooling is correct.

## Path D - Read-Only Physical Device Backup Plan

Risk:

```text
Medium
```

Purpose:

Before any custom firmware package is considered, preserve the physical device state and verify partition offsets.

Work items:

1. Build an MBR/EBR-aware read-only MTKClient plan.
2. Use the official Y2 preloader only for DRAM init if needed.
3. Read partition tables and selected small partitions first.
4. Hash and compare against official Y2 package images.
5. Only consider larger reads after the small reads prove offsets are correct.

Hard stop:

```text
No write, erase, unlock, format, or flash commands.
```

Exit condition:

- Physical device partition layout is confirmed.
- Restore confidence is high enough to evaluate a firmware package approach.

## Path E - Build Y2 Rockbox APK Offline

Risk:

```text
Low to medium
```

This can happen in parallel with Path C/D because it does not touch the device.

Work items:

1. Patch Y1 Rockbox Android for Y2 assumptions:
   - Y2 keycodes
   - Y2 storage roots
   - remove root/SU requirements where possible
   - remove HOME/launcher replacement for the first build
   - avoid `/system` and `/proc` writes

2. Build a Y2-safe Rockbox APK.
3. Inspect manifest and native payload.
4. Do not install until Path A finds ADB/APK install or Path F is approved.

Exit condition:

- A Y2-safe Rockbox APK exists as an offline artifact.

## Path F - Modified Firmware Package Prototype

Risk:

```text
High
```

Only start this after:

- Path C dry-run validator exists.
- Path D read-only backup/restore confidence exists.
- Path E produces a Y2-safe APK.
- The user explicitly approves firmware-package prototyping.

Prototype rules:

- Start from official Y2 3.1.7.
- Keep preloader, MBR, EBR, lk, boot, recovery, secro, and logo unchanged unless there is a specific reason.
- Modify the smallest possible Android image surface.
- Prefer adding a harmless non-HOME app first, not replacing stock launcher.
- Build a package diff report before any flash attempt.

Exit condition:

- A modified Y2 package can be inspected offline.
- No real-device flashing until separately approved.

## Recommended Next Work If Support Does Not Reply

Immediate next steps:

1. Install Android SDK Platform Tools and run controlled `adb devices` checks.
2. Build the dry-run Y2 updater validator.
3. Draft the MBR/EBR-aware read-only backup plan.
4. Build the Y2-safe Rockbox APK offline without installing it.

Do not:

- flash a modified package
- run Y1 updater packages on Y2
- install Rockbox before the probe path is solved
- write `/system`, `/proc`, boot, recovery, preloader, MBR, EBR, or userdata
- use the pinhole except for documented firmware restore/update or an approved read-only low-level session
