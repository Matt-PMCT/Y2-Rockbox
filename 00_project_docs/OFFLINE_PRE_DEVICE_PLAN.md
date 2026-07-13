# Offline Pre-Device Plan

Newest updates go at the top of this file.

## 2026-07-12 - Implemented Offline Readiness Pass

Status: complete for current offline scope

This plan covers everything that can be done before the Y2 is plugged in or used for app testing. The goal is to make the next physical-device session small, reversible, and boring.

## Confirmed Complete

- Local git repository exists at `C:\Users\<user>\OneDrive\Documents\Github\Y2 RockBox`.
- Top-updated project docs exist under `00_project_docs`.
- Y1 Rockbox Android fork is present as source/reference under `11_rockbox_android/rockbox-y1`.
- Y1 Android hazards are documented:
  - root/SU calls
  - HOME launcher intent
  - Y1-specific keycode swaps
  - `/sdcard/.rockbox` storage assumptions
- Y2 keycodes are documented and covered by the probe app:
  - `19,20,21,22,4,85,66,24,25`
- Y2 storage roots are documented and covered by the probe app:
  - `/storage/sdcard0`
  - `/storage/sdcard0/Music`
  - `/storage/sdcard1`
  - `/storage/sdcard1/Music`
- Harmless Android 4.4 probe APK exists locally:
  - `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`
- Probe APK manifest has been checked offline:
  - package: `org.y2rockbox.probe`
  - `minSdkVersion=19`
  - `targetSdkVersion=19`
  - permission: `android.permission.READ_EXTERNAL_STORAGE`
  - launch intent: `MAIN` + `LAUNCHER`
  - no HOME category
  - no root/SU permission

## Still Offline, But Not Yet Worth Doing Blind

These are possible without the Y2 connected, but should wait until after the probe confirms real Y2 key/storage behavior:

- Patch Rockbox source for a first Y2 baseline APK.
- Build a first Y2 Rockbox APK.
- Create feature branches for lock/wake/volume long-press behavior.

Reason: the probe APK is already the safer first artifact. It can tell us whether Android delivers the expected key events and whether storage is visible before we alter Rockbox behavior.

## Stop Point Before Y2

Do not move past this point without explicit user approval for a normal app install test.

The next approved device-facing action should be:

1. Copy the probe APK to visible Y2 storage.
2. Open it with the stock File Manager or PackageInstaller.
3. Install only through the normal Android package install flow if available.
4. Run key/storage checks.
5. Record results before building a Rockbox APK.

## Explicitly Out of Scope Before Y2 Testing

- No flashing.
- No firmware updater paths.
- No partition writes.
- No partition erases.
- No formatting.
- No bootloader unlock.
- No `/system` writes.
- No `/proc/tpd_keys_enable` writes.
- No Y1 installer/updater execution on the Y2.
- No launcher replacement.
