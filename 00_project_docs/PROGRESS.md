# Progress Log

Newest updates go at the top of this file.

## 2026-07-12 - First Physical Install-Path Test: SD Card Visible, APK Not Launchable

Summary:
- User copied the probe APK to the root of the SD card and unplugged the Y2.
- Stock File Manager can see the debug APK.
- Center press, play/pause, and right arrow do not open the APK.
- PackageInstaller did not appear and no unknown-sources prompt appeared.

Important interpretation:
- The physical procedure was correct for the first safe install-path test.
- SD-card visibility is confirmed.
- Normal APK install from stock File Manager is still blocked or unsupported through the tested buttons.
- This does not prove the APK is bad; it only disproves this specific launch path so far.

Next work item:
- Try internal storage and a shorter APK filename such as `probe.apk`.
- Keep avoiding firmware updater paths, Rockbox install, flashing, `/system`, `/proc`, and launcher replacement.

## 2026-07-12 - Offline Pre-Device Plan Implemented

Summary:
- Converted the proposed no-Y2 plan into explicit project docs.
- Added a first physical-device checklist for the harmless probe APK.
- Added baseline Rockbox build notes for the old SDK/NDK/Ant-style build path.
- Added a branch plan that keeps feature ideas separate from the first Y2 Rockbox bring-up.

Important interpretation:
- The Y2 does not need to be plugged in for the current work.
- The next physical step is still only a normal Android install test of the probe APK.
- The first Rockbox APK should wait until the probe confirms real key and storage behavior.
- Future power-lock, wheel-unlock, center-wake, and volume-long-press features stay post-baseline.

Next work item:
- If the user approves a device session later, follow `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md`.
- Do not create the baseline Rockbox branch until probe results are recorded.

## 2026-07-12 - Future Feature Backlog Added

Summary:
- Added `00_project_docs/FUTURE_FEATURES.md`.
- Captured future power-button lock, wheel-rotation unlock, center-click wake, and volume long-press track-skip ideas.
- Marked these as post-baseline feature-branch work.

Important interpretation:
- Future lock behavior should be app-level first.
- Do not use `/proc/tpd_keys_enable` for the first lock implementation.
- Do not use root/SU power commands for the first wake implementation.
- Do not mix these features into the first safe Y2 Rockbox bring-up.

Next work item:
- Rename the local trunk from `master` to `main`.
- Keep probe APK and baseline Rockbox bring-up as the immediate path.

## 2026-07-12 - Progress Logs Fully Reviewed

Summary:
- Read all four files in `Progress logs`.
- Added `00_project_docs/MTKCLIENT_TEST_HISTORY.md` to preserve the confirmed MTKClient timeline.
- Clarified that the older DRAM-init blocker is superseded when the official Y2 preloader is used.

Important interpretation:
- BROM handshake works.
- The official Y2 preloader enables DRAM init and DA stage 2 connection.
- eMMC info can be read.
- `printgpt` fails because the Y2 uses MBR/EBR rather than GPT.
- No write/flash/erase/unlock action is justified by these logs.

Next work item:
- Keep Android-hosted Rockbox/probe APK path as the active safe path.
- If future MTKClient work is approved, plan MBR/EBR-aware read-only work instead of more `printgpt`.

## 2026-07-12 - Probe APK Built and Verified

Summary:
- Built `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`.
- Verified the APK is signed and contains `classes.dex`.
- Verified manifest basics with Android build tools:
  - package `org.y2rockbox.probe`
  - `minSdkVersion=19`
  - `targetSdkVersion=19`
  - only permission is `android.permission.READ_EXTERNAL_STORAGE`
  - launch intent is `MAIN` + `LAUNCHER`
  - no HOME category
  - no `ACCESS_SUPERUSER`

Important interpretation:
- The probe APK is suitable as the first harmless app artifact.
- It is still not approved for device installation until the user explicitly chooses a normal Android install attempt.

Next work item:
- If approved later, copy the probe APK to visible Y2 storage and test whether stock File Manager/PackageInstaller can open it.

## 2026-07-12 - Y1 Source Review and Probe APK Scaffold

Summary:
- Added the Y1 Rockbox Android fork as a shallow submodule under `11_rockbox_android/rockbox-y1`.
- Inspected the Android manifest, Java glue, and hosted Android button code.
- Documented Y1 fork hazards for Y2: root/SU calls, HOME intent, `/sdcard/.rockbox` assumptions, and Y1-specific keycode swaps.
- Added a minimal `y2_key_storage_probe` Android app to log Y2 key events and read-only storage visibility.
- Added safe install-path notes from offline firmware inventory.

Important interpretation:
- The Y1 fork is a reference source, not something to run on Y2 as-is.
- The first Y2 Rockbox patch should remove root requirements and HOME replacement before any real-device test.
- Offline firmware contains `PackageInstaller.apk` and `FileManager.apk`, so APK install from storage is plausible but not proven.

Next work item:
- Build and verify `y2-key-storage-probe-debug.apk`, then only test install after explicit approval.

## 2026-07-12 - Local Git Repository Baseline

Summary:
- Interpreted `Y2_Rockbox_Codex_Handoff.md`.
- Created the project documentation structure under `00_project_docs`.
- Copied the original handoff into `00_project_docs/handoff`.
- Copied the confirmed device-info note into `00_project_docs/inventory`.
- Added repo-level docs and ignore rules for safe local git use.

Important interpretation:
- The best current porting path is Android-hosted Rockbox, not firmware replacement.
- Stock firmware and recovery must remain preserved.
- Work should proceed through source comparison and harmless test APKs before any launcher or device-modifying work.

Next work item:
- Import or reference Y1 Rockbox Android source and identify the minimal Y2 patch set.

## 2026-07-11 - Handoff State

Summary:
- Official Y2 firmware package was obtained.
- System image was extracted offline.
- Stock `MyLauncher.apk` was decompiled with JADX.
- Button handling, storage roots, lock settings, and player control paths were identified.

Key findings:
- Y2 stock button handling uses ordinary Android keycodes.
- Stock app code still uses many `com.innioasis.y1` package names.
- `/storage/sdcard0` and `/storage/sdcard1` are the important storage roots.
- `/proc/tpd_keys_enable` controls stock lock behavior and must not be written on the real device yet.
