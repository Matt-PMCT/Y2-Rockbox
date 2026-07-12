# Development Roadmap

Newest updates go at the top of this file.

## 2026-07-12 - Folder Consolidation Note

Status: partially complete

Completed:
- Copied the legacy folder `C:\Users\bryce\OneDrive\Documents\Y2 Rockbox` into the main project folder.
- New copied location: `C:\Users\bryce\OneDrive\Documents\Github\Y2 RockBox\Y2 Rockbox`.
- Confirmed the main working project remains `C:\Users\bryce\OneDrive\Documents\Github\Y2 RockBox`.

Important finding:
- The legacy folder only contained an empty `.git` directory with no commits and no remote.
- Windows/Codex had the legacy folder locked, so the original folder still exists at `C:\Users\bryce\OneDrive\Documents\Y2 Rockbox`.

Next:
- Treat `C:\Users\bryce\OneDrive\Documents\Github\Y2 RockBox` as the real project folder.
- The copied legacy folder can be kept as a temporary archive or removed later after closing anything that may be locking the original folder.

## 2026-07-12 - Offline Pre-Device Plan Implemented

Status: complete for offline scope

Completed:
- Added `00_project_docs/OFFLINE_PRE_DEVICE_PLAN.md`.
- Added `00_project_docs/PROBE_APK_DEVICE_TEST_CHECKLIST.md`.
- Added `00_project_docs/BASELINE_ROCKBOX_BUILD_NOTES.md`.
- Added `00_project_docs/BASELINE_BRANCH_PLAN.md`.
- Confirmed the next device-facing action remains the harmless probe APK only.

Next:
- Do not plug in or modify the Y2 for this offline phase.
- When the user approves a physical test session, copy/install only the probe APK through normal Android package installation.
- Record keycode and storage results before creating the baseline Rockbox branch.

## 2026-07-12 - Future Feature Backlog Captured

Status: documented

Completed:
- Added `00_project_docs/FUTURE_FEATURES.md`.
- Captured deferred feature branches for lock/wake/volume long-press behavior.
- Clarified that these features wait until baseline Rockbox is running.

Next:
- Keep `main` as the stable baseline branch.
- Test the probe APK install/key/storage path before any Rockbox runtime changes.
- Defer future input features to separate branches after baseline success.

## 2026-07-12 - MTKClient Log Interpretation Updated

Status: documented

Completed:
- Reviewed every file under `Progress logs`.
- Documented the test history in `00_project_docs/MTKCLIENT_TEST_HISTORY.md`.
- Updated project understanding: official Y2 preloader resolves DRAM init and reaches stage 2/eMMC info; `printgpt` is the wrong query for this MBR/EBR device.

Next:
- Do not repeat `printgpt` as the main recovery/dump step.
- Keep any future MTKClient work read-only and explicitly approved.
- Continue the app-first Rockbox path unless the user chooses a read-only dump planning session.

## 2026-07-12 - Probe APK Build Complete

Status: complete for local artifact

Completed:
- Built and signed `12_build_outputs/y2-key-storage-probe/y2-key-storage-probe-debug.apk`.
- Verified Android 4.4 compatibility target: min/target SDK 19.
- Verified no root permission and no HOME launcher category.
- Verified probe includes `classes.dex`.

Next:
- Keep the APK as a local artifact.
- Do not install it on the Y2 without explicit approval.
- Use a normal Android package install path only; do not use firmware updater/flashing paths.

## 2026-07-12 - Y1 Source Imported and Probe Work Started

Status: active

Completed:
- Added Y1 Rockbox Android fork under `11_rockbox_android/rockbox-y1`.
- Identified the key Y1 Android files for manifest, key handling, root behavior, and storage assumptions.
- Added `00_project_docs/Y1_ANDROID_SOURCE_REVIEW.md`.
- Added `00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md`.
- Added `00_project_docs/SAFE_INSTALL_PATH_NOTES.md`.
- Added `11_rockbox_android/y2_key_storage_probe` as the harmless Android 4.4 test APK project.

Next:
- Build the probe APK locally.
- Verify the probe APK manifest has no root permission and no HOME category.
- Verify all target Y2 keycodes are handled by the probe.
- Keep real-device install blocked until the user explicitly approves a normal Android install attempt.

## 2026-07-12 - Repo and Documentation Baseline

Status: active

Goal:
- Convert the handoff into a local git repository with durable, top-updated project docs.

Completed:
- Created `00_project_docs` with handoff and inventory subfolders.
- Added safety, progress, roadmap, repository layout, and Codex working docs.
- Set git ignore rules so large/generated firmware artifacts do not swamp source control.

Next:
- Import or link the Y1 Rockbox Android source into `11_rockbox_android`.
- Locate the Android keymap, manifest, launcher/home intent handling, storage roots, and any privileged-app assumptions.
- Draft the minimal Y2 Android key/storage patch set.
- Build a harmless Android 4.4-compatible key/storage test APK before modifying Rockbox.

## Phase 0 - Safety and Preservation

Status: in progress

Goal:
- Preserve recovery options before any device writes.

Tasks:
- Keep the official Y2 firmware package untouched.
- Keep hashes and inventory for important firmware files.
- Document scatter and MBR/EBR layout.
- Use MTKClient read-only only.
- Create future actual-device dumps under `10_device_dumps`.

Exit criteria:
- Known good official firmware package.
- Known good documentation.
- Known dump/recovery strategy.

## Phase 1 - Compare with Y1 Rockbox Android

Status: next

Goal:
- Understand the Y1 Rockbox Android implementation and compare it to the confirmed Y2 app stack.

Tasks:
- Bring Rockbox/Y1 source into `11_rockbox_android`.
- Locate Android target files.
- Locate Y1 Android keymap.
- Locate APK manifest.
- Locate launcher/home intent setup.
- Locate storage browser defaults.
- Locate system-app or signature assumptions.

Y2 key map to target:

```text
KEYCODE_DPAD_UP             19 -> wheel/up
KEYCODE_DPAD_DOWN           20 -> wheel/down
KEYCODE_DPAD_LEFT           21 -> left/previous
KEYCODE_DPAD_RIGHT          22 -> right/next
KEYCODE_BACK                 4 -> back
KEYCODE_MEDIA_PLAY_PAUSE    85 -> play/pause
KEYCODE_ENTER               66 -> center/OK
KEYCODE_VOLUME_UP           24 -> volume up
KEYCODE_VOLUME_DOWN         25 -> volume down
```

Exit criteria:
- Exact Rockbox source files to patch are known.
- Y2 keymap patch is drafted.

## Phase 2 - Build Minimal Safe Test APK

Status: blocked by install path

Goal:
- Build a harmless Android 4.4-compatible test APK before touching Rockbox.

Tasks:
- Build a test APK targeting Android 4.4 / SDK 19 compatibility.
- Add key-event logger screen.
- Add storage browser test for `/storage/sdcard0` and `/storage/sdcard1`.
- Do not request root.
- Do not modify `/system`.
- Do not write to `/proc`.
- Do not replace the stock launcher yet.

Exit criteria:
- APK builds.
- Safe install path is understood.

## Phase 3 - Adapt Rockbox Android

Status: planned

Goal:
- Adapt Y1 Rockbox Android app to Y2.

Tasks:
- Patch keymap.
- Patch storage roots.
- Patch display/screen assumptions if needed.
- Confirm audio output.
- Confirm screen-off behavior.
- Confirm package/signing strategy.
- Avoid launcher replacement until safe install/recovery is understood.

Exit criteria:
- Rockbox starts.
- Buttons map correctly.
- File browser can access internal and microSD storage.
- Audio plays.

## Phase 4 - Launcher / Stock Switching

Status: planned

Goal:
- Allow safe switching between stock UI and Rockbox.

Tasks:
- Study HOME/LAUNCHER intent behavior.
- Study Y1 Rockbox stock-switch method.
- Avoid replacing stock launcher until recovery is proven.
- Prefer safe launcher selection or explicit intents first.

Exit criteria:
- Safe stock-to-Rockbox and Rockbox-to-stock path is documented.
- No irreversible system replacement.

## Phase 5 - Custom Lock Behavior

Status: planned

Goal:
- Implement the desired lock behavior.

Concept:
- Power button acts like an iPod-style hold/lock switch.
- Wheel buttons can wake, but unlocking requires a deliberate full wheel-rotation gesture.
- Center click may wake the screen if Android delivers the event.
- Optional future volume long-press behavior can map volume up/down to next/previous track while preserving short-press volume.
- Accidental button presses are ignored while locked.

Preferred implementation order:
- Implement inside Rockbox app-level key handling.
- Test without touching `/proc/tpd_keys_enable`.
- Only later consider deeper stock/kernel lock integration.
- Develop and test each behavior on its own feature branch after baseline Rockbox works.

Exit criteria:
- Lock works in Rockbox without risking device input lockout.
