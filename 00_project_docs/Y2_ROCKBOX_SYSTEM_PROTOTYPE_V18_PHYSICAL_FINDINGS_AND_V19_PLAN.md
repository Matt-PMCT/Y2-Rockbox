# Y2 Rockbox System Prototype V18 Physical Findings And V19 Plan

Date: 2026-07-14

Status: V18 physically tested; V19 planning only. Do not build V19 yet.

## V18 Physical Findings

User flashed V18 and reported:

- Boot behavior is improved. The Rockbox/Stock choice is remembered and the annoying boot chooser behavior appears fixed.
- A Rockbox prompt appears at startup: `Database is not ready, update now?`.
- PictureFlow works once external album art is provided. Some album art remains malformed/corrupt in the library and will be fixed separately.
- Now Playing album art is no longer skewed with the V18 `iClassic-MOD` theme.
- Database can pause/fail and force a reboot when first started.
- If the boot-time database initialization prompt is declined, opening PictureFlow first and then returning to Database can make Database work.
- Database album sorting still shows the current Now Playing artwork on the right side rather than the album art for the highlighted database selection.
- Launching Now Playing from the main menu and pressing Back returns to the root of the Database menu.
- PictureFlow works, but currently lives under Shortcuts. User would prefer it under Database if practical.
- Center-click wake still works, but response takes several seconds.

## Marker Files Preserved

Copied from connected Y2 storage:

```text
Progress logs/y2_rockbox_v18_database_boot_marker_physical_root.txt
Progress logs/y2_rockbox_v18_database_boot_marker_physical_app.txt
```

Source files on Y2:

```text
F:\y2_rockbox_v18_database_boot_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v18_database_boot_marker.txt
```

## Marker Interpretation

The two marker files are identical in size and content for the captured run.

Confirmed good:

- First V18 boot began with `default=ask selected=unset`, displayed `Y2BootChoiceActivity`, and then persisted `default=rockbox selected=rockbox`.
- Later boot handling shows `default=rockbox selected=rockbox` and `skip chooser, Rockbox already selected`, matching the user report that boot behavior is now correct.
- `/storage/sdcard0` is readable/writable.
- `/storage/sdcard1/Music` exists and contains 34 top-level directories.
- V18 generated `/storage/sdcard0/.rockbox/config.cfg`.
- V18 generated `/storage/sdcard0/.rockbox/shortcuts.txt`.
- PictureFlow plugin assets are present:
  - `/.rockbox/rocks/demos/pictureflow.rock`
  - `/.rockbox/rocks/demos/pictureflow_splash.bmp`
  - `/.rockbox/rocks/demos/pictureflow_emptyslide.bmp`
- `iClassic-MOD` and original `iClassic` theme assets are present.
- Native Rockbox starts and creates a correct `480x360` framebuffer.

Database evidence:

- Early boot/database attempts show `database_idx.tcd` missing while `database_tmp.tcd` exists and grows. This matches the user report of a first-start database pause/fail.
- Later marker lines show a completed database set:
  - `database_idx.tcd` exists, size `257496`
  - `database_0.tcd` through `database_8.tcd` exist
  - `database_12.tcd` exists
  - `database_9.tcd`, `database_10.tcd`, and `database_11.tcd` are absent
  - `database_tmp.tcd` still exists but is only `12` bytes
- This suggests the database can eventually complete, but the startup path and/or stale tmp handling is fragile.

Potential churn:

- The marker shows repeated `MEDIA_MOUNTED`, `UMS_DISCONNECTED`, `REASSERT_ROCKBOX`, `launchRockbox reason=storage-reassert`, `BOOT_COMPLETED`, and `already-selected` launches.
- The service repeatedly runs resource extraction before native startup, even when `rockboxInfoExists=true`.
- This can contribute to perceived startup/wake slowness and may also interfere with database startup if native Rockbox is relaunched while tagcache is building.

## Is The Database Prompt Standard?

The prompt itself is standard Rockbox behavior when the configured startup path enters Database before the database is ready. In V18 it is made worse by the generated config starting in Database by default.

V19 should avoid forcing the user into Database at boot until a completed `database_idx.tcd` is present. The goal is not to remove Rockbox's legitimate warning everywhere; it is to avoid triggering it on every boot.

## V19 Stability Goals

V19 should be a stabilization build, not a feature expansion build.

Priorities:

1. Stop the startup `Database is not ready` prompt loop.
2. Make database initialization less fragile.
3. Reduce duplicate Android launch/reassert churn.
4. Reduce resource extraction during normal relaunch/wake.
5. Keep the working V18 boot-default behavior.
6. Keep `iClassic-MOD` as default because it fixed Now Playing art skew.
7. Keep PictureFlow available and working.

## Proposed V19 Changes

### 1. Startup Path

Change generated config from Database-first startup to a stable landing page:

```text
start in screen: root
default browser: database
root menu order: shortcuts,database,wps,files,settings,playlists,system_menu
```

Rationale:

- Boot should land somewhere that does not require a completed database.
- Database should remain prominent but should not be auto-entered before tagcache is valid.
- Shortcuts can expose the working music routes without triggering Database's readiness prompt.

### 2. Database Guard

Before native startup, inspect:

```text
/.rockbox/database_idx.tcd
/.rockbox/database_tmp.tcd
/.rockbox/database_*.tcd
```

If `database_idx.tcd` is missing and `database_tmp.tcd` exists from a previous failed run, V19 should either:

- leave Rockbox on root/Shortcuts and let the user explicitly initialize Database, or
- optionally move stale `database_tmp.tcd` aside before first launch, after logging it.

Do not delete database files silently without logging.

### 3. Launch/Reassert Debounce

Tighten Android-side launch logic:

- Ignore storage reassert launches while `RockboxActivity` is already resumed.
- Ignore duplicate `REASSERT_ROCKBOX` events within a short window.
- During `BOOT_COMPLETED`, if Rockbox is already selected and activity/service startup is already in progress, do not launch a second activity.
- Keep the successful V18 chooser suppression behavior.

### 4. Resource Extraction Cache

Avoid extracting the full Rockbox resource payload on every service start when the installed resource marker/version already matches V19.

Expected behavior:

- Extract on first V19 launch.
- Extract after APK/resource version change.
- Skip extraction on normal reboot, storage remount, foreground reassert, and wake relaunch when resources are current.

This is likely the easiest safe win for startup/wake responsiveness.

### 5. PictureFlow Placement

PictureFlow can stay in Shortcuts with no source changes.

Putting PictureFlow inside the Database menu likely requires a Rockbox source/menu patch or a custom Y2 root/music menu. V19 should prefer the lower-risk approach:

- Keep PictureFlow in Shortcuts.
- Make Shortcuts the first root menu item.
- Label the first shortcuts as music actions:
  - PictureFlow
  - Database
  - Shuffle Songs
  - SD Music
  - Internal Music
  - Now Playing

If a true `Database -> PictureFlow` entry is still wanted after V19 stability work, implement it as a separate source patch once Database startup is stable.

### 6. Database Selection Artwork

The artwork shown on the right while browsing/sorting Database appears to be the theme/status side art for the current playing track, not the highlighted database item.

V19 should not attempt a deep custom database browser unless required. Safer options:

- For Database screens, hide the stale Now Playing art panel in the SBS so it does not imply it belongs to the highlighted row.
- Keep album-specific browsing through PictureFlow, which already displays hovered album art.

Displaying art for the current Database selection would likely require a custom browser or deeper Rockbox theme/source integration.

### 7. Now Playing Back Behavior

V18 behavior: Now Playing from the main menu, then Back, lands at the root of Database.

For V19, expected behavior should be:

- Back from WPS returns to the stable root/Shortcuts screen when launched from root.
- Back should not dump the user into raw storage roots.

This may improve automatically if V19 stops booting directly into Database.

### 8. Wake Timing

V18 marker logs show activity resume/framebuffer updates after relaunch, but not the full physical delay from center press to Android event delivery.

V19 should:

- Add wake/input timing markers around center key delivery, `onResume`, first framebuffer update, and service/resource extraction decisions.
- Reduce extraction/reassert churn first.
- Only investigate lower-level wake/input handling after the avoidable Android-side relaunch/extraction delay is removed.

## Proposed V19 User-Facing Layout

Root menu order:

```text
Shortcuts
Database
Now Playing
Files
Settings
Playlists
System
```

Generated Shortcuts order:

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

Database remains available as the normal Rockbox database. PictureFlow remains the visual album browser.

## V19 Acceptance Test

After flashing V19:

1. Reboot twice and confirm the Y2 chooser stays suppressed when Rockbox is default.
2. Confirm no `Database is not ready, update now?` prompt appears automatically at boot.
3. Confirm root lands on Shortcuts or another stable non-Database screen.
4. Confirm music still plays from Files.
5. Initialize/update Database intentionally and note whether it completes without reboot.
6. Confirm `database_idx.tcd` exists after successful database build.
7. Confirm `database_tmp.tcd` is absent or harmless after successful database build.
8. Launch PictureFlow and verify album art still works.
9. Confirm Now Playing art remains unskewed.
10. Test center wake and compare perceived delay against V18.
11. Preserve V19 marker files before any V20 planning.

## Do Not Start Yet

Do not build V19 until this plan is reviewed. The next implementation should start from:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_PHYSICAL_FINDINGS_AND_V19_PLAN.md
Progress logs/y2_rockbox_v18_database_boot_marker_physical_root.txt
Progress logs/y2_rockbox_v18_database_boot_marker_physical_app.txt
```
