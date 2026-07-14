# Y2 Rockbox Android Patch Plan

Newest updates go at the top of this file.

## 2026-07-14 - V23 Boot Authority Build Completed

Status: built and offline-validated; ready for physical flash test

Output:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v23-boot-authority.zip
SHA-256: DBE7E7FB9BE24BC68C294CBB571F683882FBD2CF759791F4083E4A7F2BDBE09E
```

Docs:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V23_BOOT_AUTHORITY_PLAN.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V23_BOOT_AUTHORITY_BUILD.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V23_BOOT_AUTHORITY_VALIDATION.md
00_project_docs/Y2_TARGET_BOOT_FLOW_SEQUENCE.md
```

V23 implements:

- Marker/config version `23`.
- `y2_rockbox_v23_boot_authority_marker.txt`.
- `Default` boot action replacing `None`.
- Default mapping: no button Rockbox, MENU Stock, Center Boot Settings, Left/Right/Play Default.
- Quiet Android-level boot capture instead of a visible countdown/help screen.
- Route-based Stock blocking instead of fixed timer lockout.
- Explicit Rockbox launch clears stale Stock lockout.
- Boot Settings `Save & Exit` saves mappings and requests reboot.
- Back with unsaved Boot Settings changes prompts for `Save & Exit` or `Cancel`.
- Rockbox route reasserts foreground on storage/USB/media/activity interruptions.
- Conservative `Y2SystemControl` foreground/reboot attempts only.
- Removed normal Rockbox external entries for `Y2 Boot Settings` and `Y2 Switch To Stock`.

Physical test should focus on no-button, MENU, Center, Default mapping, Save & Exit reboot, Back prompt, and Rockbox/Stock authority after interruptions.

## 2026-07-14 - Target Boot Flow Updated From User Answers

Status: target behavior documented; implementation pending

Source:

```text
BOOT_FLOW_QUESTIONS.txt
00_project_docs/Y2_TARGET_BOOT_FLOW_SEQUENCE.md
```

Updated target:

- Boot Settings must rule all power-up routing.
- Final UX should not show a normal Android boot-key/countdown screen.
- Held-button state should be inferred as early as possible.
- Initial defaults:
  - No button -> Rockbox
  - MENU -> Stock firmware
  - Center -> Boot Settings
  - Left -> Default
  - Right -> Default
  - Play/Pause -> Default
- `Default` means resolve to the saved no-button action.
- Editable actions should be Rockbox, Stock firmware, Boot Settings, and Default.
- Boot Settings is reachable only during power-up via the configured held button.
- Boot Settings `Save & Exit` saves settings and forces a device restart.
- Back with unsaved changes should prompt for `Save & Exit` or `Cancel`.
- Rockbox-selected boots must always reassert Rockbox to the foreground after storage, USB, media scanner, or activity interruptions.
- Stock-selected boots block Rockbox until a later manual Rockbox selection. Do not use a fixed timer as the source of truth.
- Explicit Rockbox selection must clear stale Stock lockout state.
- Root/system-level control is allowed only to launch/foreground Rockbox reliably.
- Do not stop, hide, disable, or modify stock firmware apps/services unless marker logs prove a specific stock process is causing the problem.

## 2026-07-14 - V22 Boot Reliability Build Completed

Status: built and offline-validated; ready for physical flash test

Output:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v22-boot-reliability.zip
SHA-256: 01ED57C89309BD672133A3054D1895B10A25A77FEAD978F0FD21D20FB99EF7E0
```

Docs:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_BUILD.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_VALIDATION.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_PHYSICAL_FINDINGS_AND_V22_BOOT_PLAN.md
```

V22 implements:

- `RockboxLaunchGuard` for all Rockbox startup/reassert paths.
- Explicit Rockbox launch blocking for Stock, Boot Settings, and None actions.
- Stock lockout window after Stock selection.
- Guard checks in `Y2StorageReceiver`, `Y2BootLaunchService`, `RockboxActivity`, and `RockboxService`.
- Editable Boot Settings mappings for No button, MENU, Center, Left, Right, and Play/Pause.
- Save/Cancel from Boot Settings does not launch Rockbox.
- `Y2 Switch To Stock` uses the same blocking state.
- MacClassic generated default WPS/backdrop/font/color config, while keeping community themes packaged/selectable.

Next physical test should focus only on firmware switching reliability. Do not test FM or Bluetooth as part of the V22 result except to confirm their entries did not interfere.

## 2026-07-14 - V22 Boot Reliability Branch Planned From V21 Physical Test

Status: planned only; do not build until implementation starts

Start V22 from:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_PHYSICAL_FINDINGS_AND_V22_BOOT_PLAN.md
Progress logs/y2_rockbox_v21_rollback_stability_marker_physical_root.txt
Progress logs/y2_rockbox_v21_rollback_stability_marker_physical_app.txt
12_build_outputs/v21_video_review/
```

Branch split:

- V22 is boot-sequence and firmware-switching reliability only.
- FM radio gets a later separate branch.
- Bluetooth gets a later separate branch.
- PictureFlow buffering/cache work gets a later separate branch unless only a boot-prompt avoidance change is needed.

V21 physical findings:

- Theme/resource packaging is fixed and resources skip extraction once current.
- Boot-key countdown and Center-held Boot Settings work.
- MENU/Stock selection still fails because Rockbox later foregrounds itself.
- Boot Settings Save & Exit still relaunches or resumes Rockbox.
- Stock media-scanner dialogs cover the Y2 boot UI.
- Database prompts still appear when Rockbox is incorrectly launched during stock/settings paths.

V22 implementation priorities:

- Add one centralized `canLaunchRockbox(reason)` guard.
- Route every Rockbox activity/service/storage reassert launch through that guard.
- Treat `stock`, `settings`, and `none` actions as explicit Rockbox launch blockers.
- Add a stock lockout period after Stock is selected, so storage/media events cannot reassert Rockbox.
- Make Boot Settings Save/Cancel persist mappings and finish without launching Rockbox.
- Allow Boot Settings to edit no-button, MENU, Center, Left, Right, and Play/Pause actions.
- Keep default mappings: no button Rockbox, MENU Stock, Center Boot Settings, Left/Right/Play None.
- Keep Rockbox startup at root/Shortcuts and avoid automatic Database/PictureFlow entry.
- Default to MacClassic or the stock Rockbox theme, while keeping community themes selectable.

Target identity:

```text
y2_rockbox_v22_boot_reliability_marker.txt
12_build_outputs/rockbox-android-y2-v22/rockbox-y2-v22-boot-reliability.apk
12_build_outputs/y2-rockbox-system-prototype-rom-v22-boot-reliability.zip
```

## 2026-07-14 - V21 Rollback Stability Build Completed

Status: built and offline-validated; ready for physical flash test

Output:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v21-rollback-stability.zip
SHA-256: 482DFB8D407F9D0BB726C14AC58FB6A145A9EA6B20DDAEE54F97BA2AD9702096
```

Docs:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_BUILD.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_VALIDATION.md
```

V21 implements:

- `iClassic-MOD` default theme.
- Packaged `iClassic`, `iClassic-MOD`, `SNAZZ3`, and `PodOne`.
- Boot-key timeout increased to `10000 ms` with countdown.
- Center during boot-key capture opens Boot Settings.
- MENU during boot-key capture selects stock.
- Storage/reassert guard while boot-key capture or Boot Settings is visible.
- Resource-cache check based on required files and resource version `21`.
- More detailed V21 marker logs for video correlation.

Next physical test should focus on boot video, theme availability, Center/Menu boot-key behavior, resource extraction repeat behavior, and marker collection.

## 2026-07-14 - V21 Rollback Stability Build Plan Ready

Status: planned only; do not build until user resumes

Start the V21 build from:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_BUILD_PLAN.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_PHYSICAL_FINDINGS_AND_V21_PLAN.md
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_root.txt
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_app.txt
```

Planned V21 identity:

```text
y2_rockbox_v21_rollback_stability_marker.txt
12_build_outputs/rockbox-android-y2-v21/rockbox-y2-v21-rollback-stability.apk
12_build_outputs/y2-rockbox-system-prototype-rom-v21-rollback-stability.zip
```

Implementation priorities:

- Re-package `iClassic`, `iClassic-MOD`, `SNAZZ3`, and `PodOne`.
- Use `iClassic-MOD` as the conservative default theme.
- Keep `PodOne` and `SNAZZ3` selectable.
- Increase boot-key timeout to `8000-10000 ms`.
- Make Center-held reliably open Boot Settings.
- Skip storage reassert while boot-key capture or Boot Settings is active.
- Fix resource-cache extraction decisions using explicit required files instead of `credits.rock`.
- Improve marker logs for video correlation.
- Keep root/Shortcuts-first startup and stable SD/Internal Music shortcuts before PictureFlow.

## 2026-07-14 - V20 Physical Failure And V21 Rollback/Stabilization Plan

Status: V20 physically tested; V21 planning only

Physical debrief and V21 plan:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_PHYSICAL_FINDINGS_AND_V21_PLAN.md
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_root.txt
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_app.txt
```

V20 positives:

- First boot reached Rockbox.
- The automatic database-not-ready prompt did not appear on first boot.
- The Android-level boot-key screen appears on reboot.
- Database eventually completed by the final marker pass.

V20 failures:

- Community themes were not packaged. On-device `.rockbox/themes` only contains `MacClassic.cfg` and `MacClassic-Dark.cfg`.
- The generated V20 config did not select a real theme, WPS, SBS, font, iconset, or backdrop, so Rockbox loaded into a plain fallback UI.
- The boot-key screen only waits 3 seconds and times out to Rockbox before the user can reliably read/use it.
- Reboot path still hit `Database is not ready, Update Now?` while `database_tmp.tcd` existed and `database_idx.tcd` was missing.
- Resource extraction still runs even when `resourcesCurrent=true` because the arbitrary extraction sentinel is missing.

V21 should go backwards on theme packaging:

- Re-package `iClassic`, `iClassic-MOD`, `SNAZZ3`, and `PodOne`.
- Add validation that fails if those theme cfg/WPS files are absent from `rockbox-full.zip`.
- Use `iClassic-MOD` as the conservative V21 default unless the build is explicitly a visual `PodOne` test.
- Keep `PodOne` and `SNAZZ3` selectable.

V21 should keep the boot-key concept but make it usable:

- Increase the no-button timeout from `3000 ms` to around `8000-10000 ms`.
- Ignore storage reassert while boot-key capture is active.
- Treat Center-held during the boot-key window as the intended route into Boot Settings.
- Keep firmware switching simple: no button boots Rockbox, MENU boots stock, Center opens Boot Settings.
- Fix resource-cache extraction so a current resource marker plus required files skips extraction.
- Improve V21 marker logs with boot session IDs, countdown/key events, resource decisions, theme presence, active config, and database guard state so user video can be correlated frame-by-frame.
- Keep root/Shortcuts-first startup and avoid opening database-dependent screens while tagcache is incomplete.

## 2026-07-14 - V19 Stability Build

Status: built and offline-validated

V19 build output:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v19-stability.zip
SHA-256: 8450ACFA66428EDB724C3F3BD21D10866104D93FD5C053C35B5952C762ECE8D0
```

Build details:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V19_STABILITY_BUILD.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V19_STABILITY_VALIDATION.md
```

V19 implements the conservative stability plan from the V18 physical test:

- Keep V18's remembered/default boot behavior.
- Keep `iClassic-MOD` as default.
- Stop starting directly in Database.
- Put Shortcuts first in the root menu.
- Upgrade only Y2-generated V18 config/shortcuts to V19.
- Add resource-version caching so extraction can be skipped after first V19 launch.
- Debounce duplicate storage/boot reassert launches.

Important limitation:

- Rockbox native shortcuts cannot enter Database nodes. V19 therefore does not generate fake Database or Shuffle Songs shortcuts. Database is the second root menu item; PictureFlow remains in Shortcuts.

Physical test focus:

- Verify the boot-time database-not-ready prompt is gone.
- Verify Database manual entry is more stable.
- Verify PictureFlow and Now Playing artwork still work.
- Verify wake is improved or marker logs show where the delay remains.

## 2026-07-14 - V20 Theme Candidates: SNAZZ3 And PodOne

Status: planning only; do not build V20 yet

Theme planning doc:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_THEME_CANDIDATES.md
```

User requested `SNAZZ3_360p` for build V20 reference:

```text
https://github.com/y1-community/themes/tree/main/SNAZZ3_360p
13_external_tools/y1-community-themes/SNAZZ3_360p/.rockbox
```

SNAZZ3 is already present in the same local y1-community theme checkout used by V16/V18/V19 packaging. It should be packaged as a selectable V20 theme.

Best-fit candidate for the requested older iPod Video/5th gen-style full-width menu is `PodOne_360p`:

```text
https://github.com/y1-community/themes/tree/main/PodOne_360p
13_external_tools/y1-community-themes/PodOne_360p/.rockbox
```

Why PodOne is the recommended V20 default theme candidate:

- Its SBS uses a full-width menu viewport: `%Vi(-,0,43,480,313,-)`.
- Its WPS does not use album-art draw tags (`%Cl`/`%Cd`).
- It avoids the current iClassic-MOD split left-list/right-art menu treatment.
- It is closer to the iPod Video/5th gen list style than the current 6th gen-like iClassic layout.

V20 should package `iClassic`, `iClassic-MOD`, `SNAZZ3`, and `PodOne`, then default to `PodOne` for the first full-width/no-art layout test.

## 2026-07-14 - V19 Planned Layout From V18 Physical Test

Status: planning only; do not build V19 yet

V18 physical test results and marker debrief:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_PHYSICAL_FINDINGS_AND_V19_PLAN.md
Progress logs/y2_rockbox_v18_database_boot_marker_physical_root.txt
Progress logs/y2_rockbox_v18_database_boot_marker_physical_app.txt
```

V18 should be treated as successful for:

- remembered/default Rockbox boot behavior
- PictureFlow availability
- external album art flow once art files exist
- `iClassic-MOD` Now Playing artwork geometry

V18 should be treated as incomplete for:

- database startup stability
- avoiding the automatic `Database is not ready, update now?` prompt
- duplicate storage/boot reassert launches
- repeated resource extraction on relaunch
- center-click wake latency
- Database browser art semantics

Proposed V19 root layout:

```text
Shortcuts
Database
Now Playing
Files
Settings
Playlists
System
```

Proposed V19 generated shortcuts:

```text
PictureFlow
Database
Shuffle Songs
Now Playing
SD Music
Internal Music
Playlists
Files
```

Implementation direction:

- Stop auto-entering Database on boot; boot to root/Shortcuts to avoid the standard Rockbox database-not-ready prompt.
- Keep Database prominent and make explicit initialization/update user-driven.
- Debounce Android storage/boot reassert launch events.
- Skip full Rockbox resource extraction when the installed resource marker/version is current.
- Keep PictureFlow in Shortcuts for V19. A true `Database -> PictureFlow` item likely needs a source/menu patch and should wait until database startup is stable.
- Avoid trying to show highlighted Database item artwork in V19 unless implementing a custom browser; hide or simplify stale Now Playing art in database browsing if it misleads.
- Add wake timing markers before deeper wake/input changes.

## 2026-07-14 - V18 Database Boot Build

Status: built and offline-validated

V18 build output:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v18-database-boot.zip
SHA-256: A45AC2BD9EF6C359BF54751F1B44D743C7DBE212DA9A2A197C3D83C64DAC5D7F
```

Build details:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_DATABASE_BOOT_BUILD.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_DATABASE_BOOT_VALIDATION.md
```

V18 implements the safe Android-level portion of the requested boot behavior:

- First launch can still show the Y2 chooser when no choice has been made.
- Choosing Rockbox or Stock persists that choice as the default.
- Normal reboot auto-dispatches to the remembered/default UI and suppresses the Y2 chooser.
- V17 `selected=rockbox` or `selected=stock` can be migrated into the persistent default.
- The user-facing `Ask every boot` option is removed.

Boundary:

- True held-button-at-power-on chooser logic is not implemented in V18. Current app-level code cannot reliably see a held button before Android boot/`BOOT_COMPLETED`. That remains a later boot/input-layer task.

Database-focused changes:

- Default root menu order is `database,shortcuts,wps,files,settings,playlists,system_menu`.
- Generated config starts in Database and uses Database as the default browser.
- V18 writes generated shortcuts for PictureFlow, SD/Internal Music, playlist menus, and Shuffle if no user shortcuts file exists.
- Marker logs now include storage, database `.tcd` files, `database_tmp.tcd`, PictureFlow files, and installed theme files before native startup.

Theme change:

- `iClassic_Square_Reworked_360p` is packaged and set as default via `iClassic-MOD`.
- Original `iClassic_v1.2_360p` remains packaged as fallback.

Do not start V19 until V18 physical marker files and user test results are read.

## 2026-07-14 - V18 Theme Candidate: iClassic Square Reworked

Status: planning only; do not build yet

User suggested `iClassic_Square_Reworked_360p` for the skewed-artwork issue.

Local source:

```text
13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p/.rockbox
```

V18 should package it as an additional theme and make it the default test theme:

```text
themes/iClassic-MOD.cfg
wps/iClassic-MOD.wps
wps/iClassic-MOD.sbs
wps/iClassic-MOD.fms
backdrops/iClassic_bd-MOD.bmp
fonts/21-Adobe-Helvetica-Bold.fnt
fonts/27-Adobe-Helvetica-Bold.fnt
wps/iClassic-MOD/*
```

Use default config:

```text
wps: /.rockbox/wps/iClassic-MOD.wps
sbs: /.rockbox/wps/iClassic-MOD.sbs
backdrop: /.rockbox/backdrops/iClassic_bd-MOD.bmp
font: /.rockbox/fonts/27-Adobe-Helvetica-Bold.fnt
```

Keep the original `iClassic_v1.2_360p` packaged too. The reworked theme is a good V18 test candidate, but not a guaranteed fix because the current WPS and reworked WPS both use a square `207x207` Now Playing album-art viewport.

## 2026-07-14 - V18 Planned Direction From V17 Marker

Status: planning only; do not build yet

V17 marker files were read from connected Y2 storage and copied to `Progress logs`.

Important V18 changes to make when approved:

- Persist the user's chosen UI. After the first Rockbox/Stock selection, normal reboot should go straight to the remembered/default UI without showing the Y2 boot chooser.
- Stop `BOOT_COMPLETED` from blindly resetting `selected=rockbox` to `unset` when Rockbox has already been launched/reasserted.
- Suppress `Y2BootChoiceActivity` unless the default is genuinely `ask` and no remembered/default UI should be used.
- Keep true held-button-at-power-on boot chooser as a later boot-layer phase; V18 remains Android-level.
- Add database artifact/state logging because the Android marker does not expose native tagcache status.
- Expose `Shuffle Songs`, PictureFlow, Albums/Artists/All Songs, and Files as music-first routes.
- Fix iClassic/Y2 WPS album-art geometry.
- Add wake timing markers before changing wake behavior.

Useful evidence:

- Rockbox launches successfully and framebuffer is `480x360`.
- Reassert works when `selected=rockbox`.
- Database files exist, but `database_tmp.tcd` remains.
- PictureFlow is already packaged as `F:\.rockbox\rocks\demos\pictureflow.rock`.
- No external cover-art files were found on exposed storage, so embedded-art extraction/conversion is needed for useful PictureFlow.

## 2026-07-14 - V17 Physical Playback And Usability Findings

Status: planning only; do not build next package yet

V17 physically booted and can play music from Files. User-reported next issues are Database initialization, file-browser-heavy navigation, Now Playing Back behavior, slow wake, skewed WPS album art, lack of cover-flow/artwork-flow browsing, and lack of an obvious shuffle-all route.

Detailed findings and next-build plan:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V17_PHYSICAL_FINDINGS_AND_NEXT_PLAN.md
```

Research result:

- Use Rockbox PictureFlow as the cover-flow base rather than writing a new browser first.
- PictureFlow requires a working Database and external BMP/JPEG cover art; embedded art alone is not enough.
- Expose Rockbox's Database `Shuffle Songs` shortcut or a Y2 root shortcut for all-track shuffle.
- Fix iClassic/Y2 WPS album-art viewport geometry before treating artwork as a library problem.
- Wait for V17 marker files and manual database-rescan result before implementation.

## 2026-07-13 - V10 Baseline Implemented

Status: built and validated offline

V10 implements the first Rockbox-bearing Y2 package:

- Adds a Rockbox-owned `BOOT_COMPLETED` receiver and delayed launch service.
- Builds Android target 201 as `800x480` landscape.
- Keeps stock `MyLauncher.apk` unchanged.
- Injects Rockbox as `/app/Rockbox.apk`.
- Keeps normal `MAIN` plus `LAUNCHER` behavior, with no HOME category.
- Maps V9-confirmed Y2 keycodes into the Rockbox Android target.
- Adds WPS previous/next handling for Y2 `DPAD_LEFT` and `DPAD_RIGHT`.

## 2026-07-12 - Minimal Safe Patch Set Draft

Do not patch or run Rockbox on the Y2 until the harmless probe APK has been built and a safe install path is confirmed.

## Required Y2 Key Mapping

Target keycodes:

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

Rockbox patch targets:

```text
firmware/target/hosted/android/app/android_keyevents.h
firmware/target/hosted/android/app/button-application.c
firmware/target/hosted/android/button-android.c
android/src/org/rockbox/RockboxFramebuffer.java
android/src/org/rockbox/RockboxService.java
android/AndroidManifest.xml
```

## First Y2 Rockbox Build Rules

- Restore Android key constants so `KEYCODE_DPAD_LEFT = 21`, `KEYCODE_DPAD_RIGHT = 22`, `KEYCODE_MEDIA_NEXT = 87`, and `KEYCODE_MEDIA_PREVIOUS = 88`.
- Map Y2 `21` and `22` as left/previous and right/next directly, instead of relying on the Y1 media/dpad swap.
- Keep `19` and `20` as wheel/up and wheel/down.
- Keep `66` as center/OK.
- Keep `85` as play/pause.
- Keep `24/25` as volume up/down.
- Remove or feature-gate root calls before any Y2 test:
  - `Shell.SU.run("input keyevent POWER")`
  - `Shell.SU.run("reboot -p")`
  - `Shell.SU.run("date -s ...")`
- Remove `ACCESS_SUPERUSER` from the first Y2 manifest.
- Remove the HOME intent from the first Y2 manifest; keep only normal LAUNCHER until launcher replacement is proven safe.
- Do not write `/proc/tpd_keys_enable`.
- Do not write `/system`.

## Storage Patch Direction

First Y2 Rockbox build should prefer visible, normal Android storage roots:

```text
/storage/sdcard0
/storage/sdcard0/Music
/storage/sdcard1
/storage/sdcard1/Music
```

Do not assume `/sdcard/.rockbox` is enough for browsing music or for microSD access. If Rockbox still requires `.rockbox` resources, keep that separate from browser roots.

## Acceptance Criteria Before Rockbox Edits

- Probe APK builds locally.
- Probe APK is confirmed to request no root and no HOME launcher replacement.
- Offline install-path investigation is documented.
- Any real-device install attempt is explicitly approved by the user.
