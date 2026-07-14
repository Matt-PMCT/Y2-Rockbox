# Y2 Rockbox Android Patch Plan

Newest updates go at the top of this file.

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
