# Y2 Rockbox System Prototype V17 Physical Findings And Next Plan

Date: 2026-07-14

Status: V17 physically booted and played music. Marker files read. Planning only; do not build the next package yet.

## User-Reported V17 Results

- V17 flashed and booted.
- The stock UI is still visible first before the Y2/Rockbox boot screen appears.
- Music can be played from the Files app.
- Files navigation is annoying for normal music browsing:
  - `MENU/BACK` climbs to the SD card root.
  - Repeated back navigation reaches the storage selection menu.
  - This is bad when trying to browse artists or albums.
- Database did not appear to load properly while it was initializing.
- User will manually scan the database from Rockbox settings and report back.
- Selecting `Now Playing` shows the playing track.
- Pressing `Back` from `Now Playing` does not return to the menu where `Now Playing` was selected; it backs through the previous file-browser path.
- Pressing center click wakes the device, but wake is slow.
- Album artwork is skewed in the Now Playing screen.
- There is no cover-flow/artwork-flow album browser yet.
- There does not appear to be an obvious `All Songs` route or obvious shuffle-all command.

## Interpretation

V17 is a real usability milestone because playback from Files works. The next work should focus on making Rockbox behave like a music player first and a file manager second.

The highest-value fixes are:

1. Make Database initialization reliable and visible.
2. Add an obvious `Shuffle Songs` / all-tracks playback route.
3. Make album browsing use artwork, preferably through Rockbox PictureFlow.
4. Fix the Y2/iClassic WPS album-art geometry.
5. Make Back/Menu behavior less surprising around Now Playing and file browsing.
6. Reduce the stock-first delay where possible inside the Android-level boot path.
7. Investigate wake latency separately from UI navigation.

## V17 Marker Files Read

Found on connected Y2 storage:

```text
F:\y2_rockbox_v17_playback_menu_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v17_playback_menu_marker.txt
```

Copied into repo progress logs:

```text
Progress logs/y2_rockbox_v17_playback_menu_marker_physical_root.txt
Progress logs/y2_rockbox_v17_playback_menu_marker_physical_app.txt
```

The root marker has 885 lines, but only 295 unique lines. The app marker has 295 unique lines. This means the root marker is mostly triple-written duplicates of the same event stream.

Useful marker facts:

- `BOOT_COMPLETED` is delivered after Android/storage has already been active for a while.
- First observed boot path:
  - `Y2BootReceiver:onReceive BOOT_COMPLETED`
  - `Y2BootReceiver:resetSession default=ask selected=unset`
  - 5 seconds later, `Y2BootLaunchService:dispatchBootDefault default=ask`
  - `Y2BootLaunchService:launched Y2BootChoiceActivity`
  - user selects Rockbox
  - `RockboxActivity:onCreate start default=ask selected=rockbox`
  - `System.loadLibrary rockbox success`
  - `extract complete`
  - `native main begin`
  - framebuffer is correctly `480x360`
- Reassert behavior works while `selected=rockbox`:
  - storage broadcasts trigger `ACTION_REASSERT_ROCKBOX`
  - service launches Rockbox with `reason=storage-reassert`
- The annoying reboot/boot-screen problem is visible in the marker:
  - storage/media events can reassert Rockbox before delayed `BOOT_COMPLETED` handling finishes
  - then `BOOT_COMPLETED` calls `Y2BootState.resetSession`
  - `selected=rockbox` becomes `selected=unset`
  - 5 seconds later `default=ask` launches `Y2BootChoiceActivity` over Rockbox
  - this pauses/stops Rockbox and shows the Y2 boot chooser again
- No Java uncaught exception was recorded.
- No codec/library load failure was recorded.
- No useful Rockbox-native Database/tagcache logs are present in the Android marker.
- `RockboxService:shouldWriteDefaultConfig generated=true v17=true shouldWrite=false` shows later launches preserve the existing V17 config instead of overwriting it.

Database artifacts found on Y2 storage:

```text
F:\.rockbox\database_0.tcd
F:\.rockbox\database_1.tcd
F:\.rockbox\database_2.tcd
F:\.rockbox\database_3.tcd
F:\.rockbox\database_4.tcd
F:\.rockbox\database_5.tcd
F:\.rockbox\database_6.tcd
F:\.rockbox\database_7.tcd
F:\.rockbox\database_8.tcd
F:\.rockbox\database_12.tcd
F:\.rockbox\database_idx.tcd
F:\.rockbox\database_tmp.tcd
```

The database did create files, but `database_tmp.tcd` remained. That could be harmless leftover state or a sign the scan/update did not fully finalize. V18 needs better database completion/failure evidence than the current Android marker provides.

V17 config found on device:

```text
root menu order: database,files,wps,settings,playlists,system_menu,shortcuts
start in screen: db
default browser: database
database scan paths: /storage/sdcard1/Music:/storage/sdcard0/Music:/sdcard/Music:/sdcard
tagcache_autoupdate: on
start directory: /storage/sdcard1/Music/
```

This confirms V17 already tried to make Database primary. The remaining problem is not just menu ordering; database initialization and/or the user-facing library path still needs work.

PictureFlow state on device:

```text
F:\.rockbox\rocks\demos\pictureflow.rock
F:\.rockbox\rocks\demos\pictureflow_splash.bmp
F:\.rockbox\rocks\demos\pictureflow_emptyslide.bmp
```

PictureFlow is packaged and present. Searches of both exposed volumes found no external `folder.jpg`, `cover.jpg`, JPEG, or BMP cover files outside `.rockbox`. PictureFlow can be exposed in V18, but artwork browsing will need an album-art extraction/conversion path for libraries that only have embedded art.

## Rockbox Research Findings

### Database and Shuffle All

Rockbox is playlist-oriented. Selecting a song from Files or Database creates a dynamic playlist from the listed songs. The current Rockbox manual source says the Database browser is built from audio tags and supports browsing by Artist, Album, Genre, Song Name, and similar tags.

The manual also documents a Database-menu `Shuffle Songs` shortcut that creates and starts a mix with all existing music tracks. That means the best Y2-facing answer for "shuffle all tracks" is:

```text
Database -> Shuffle Songs
```

If Database is not initialized yet, the file-browser fallback is:

```text
Settings -> General Settings -> Playlists -> Recursively Insert Directories -> Yes
Files -> select the top music folder -> context menu -> Playing Next... -> Play Shuffled
```

V18 should make `Shuffle Songs` obvious from the root menu, a shortcut, or a Y2-specific simplified music menu once the database is reliable.

Sources checked:

- Rockbox manual source, Database: `https://raw.githubusercontent.com/Rockbox/rockbox/master/manual/rockbox_interface/tagcache.tex`
- Rockbox manual source, Playlists: `https://raw.githubusercontent.com/Rockbox/rockbox/master/manual/working_with_playlists/main.tex`
- Local source: `11_rockbox_android/rockbox-y1/manual/rockbox_interface/tagcache.tex`
- Local source: `11_rockbox_android/rockbox-y1/manual/working_with_playlists/main.tex`

### Cover Flow / Artwork Flow

Rockbox already has a cover-flow-like album browser named `PictureFlow`. It is a plugin, not a normal root menu screen by default.

Important constraints from the Rockbox manual and local source:

- PictureFlow is a visual album browser.
- It depends on both the Rockbox Database and album art.
- The database must work correctly before PictureFlow can work.
- PictureFlow does not support embedded album art.
- PictureFlow builds an album index and writes an album-art cache on first launch.
- After each database update, PictureFlow's cache should be updated too.
- Large cover art works but takes longer to scale.
- Album art files must be BMP or JPEG, with progressive/multi-scan JPEGs unsupported.
- Supported file-art locations include:
  - `./filename.{jpeg,jpg,bmp}`
  - `./albumtitle.{jpeg,jpg,bmp}`
  - `./cover.{jpeg,jpg,bmp}`
  - `./folder.jpg`
  - `/.rockbox/albumart/albumartist-albumtitle.{jpeg,jpg,bmp}`
  - parent-folder variants

Sources checked:

- Rockbox manual source, PictureFlow: `https://raw.githubusercontent.com/Rockbox/rockbox/master/manual/plugins/pictureflow.tex`
- Rockbox manual source, Album Art: `https://raw.githubusercontent.com/Rockbox/rockbox/master/manual/appendix/album_art_info.tex`
- Rockbox source mirror, PictureFlow plugin: `https://github.com/Rockbox/rockbox/blob/master/apps/plugins/pictureflow/pictureflow.c`
- Local source: `11_rockbox_android/rockbox-y1/apps/plugins/pictureflow/pictureflow.c`
- Local source: `11_rockbox_android/rockbox-y1/apps/plugins/SOURCES`
- Local source: `11_rockbox_android/rockbox-y1/apps/plugins/CATEGORIES`

### Existing Local PictureFlow Build State

The local Rockbox source already contains PictureFlow:

```text
11_rockbox_android/rockbox-y1/apps/plugins/pictureflow.c
11_rockbox_android/rockbox-y1/apps/plugins/pictureflow/pictureflow.c
11_rockbox_android/rockbox-y1/apps/plugins/pictureflow/pictureflow.make
```

The plugin is listed in:

```text
11_rockbox_android/rockbox-y1/apps/plugins/SOURCES
11_rockbox_android/rockbox-y1/apps/plugins/CATEGORIES
```

So the likely next build task is not "write cover flow"; it is:

1. Confirm the Android-hosted Y2 build includes plugin binaries/resources in the packaged `.rockbox` tree.
2. Confirm PictureFlow can run on the Y2 Android target.
3. Make it easy to launch, ideally from a root menu shortcut or a Y2 music menu.
4. Provide or generate external cover-art files that PictureFlow can consume.
5. Tune PictureFlow settings for 480x360 landscape and wheel/center/back input.

## Proposed Next-Build Scope

Do not start this build until explicitly requested.

The V17 marker files have now been read. The manual database rescan created database files, but V18 should still add better database diagnostics because the current marker does not show native tagcache state.

## V18 Planned Changes

### 1. Persist The User's UI Choice And Suppress Normal Boot Chooser

Current V17 behavior keeps `default=ask`, resets `selected` on `BOOT_COMPLETED`, and therefore shows `Y2BootChoiceActivity` again after normal reboot. V18 should change the model:

- First boot after flash can show the Y2 boot chooser.
- Choosing Rockbox should persist Rockbox as the normal default UI.
- Choosing Stock should persist Stock as the normal default UI.
- Normal reboot should dispatch directly to the remembered/default UI without showing the Y2 boot screen.
- `BOOT_COMPLETED` must not wipe out an already-active `selected=rockbox` session if Rockbox was launched by storage/media reassert before the boot-completed delay finishes.
- `dispatchBootDefault` should skip the chooser when:
  - `selected=rockbox` and Rockbox is already being reasserted/running
  - default is `rockbox`
  - default is `stock`
- Keep Boot Settings available from the chooser and, if feasible, as a Rockbox shortcut or Android launcher entry.

This addresses the marker-proven interruption where Rockbox is visible, then the boot chooser appears five seconds later and pauses Rockbox.

### 2. Held-Button Boot Screen Direction

The desired final behavior is:

```text
normal power-on -> remembered/default UI
power-on with chosen button held -> Y2 boot screen / boot settings
```

The current V17/V18 mechanism is Android-level. It starts after Android has mounted storage and delivered broadcasts, so it cannot truly own the earliest power-on decision. True held-button-at-power-on behavior probably needs one of:

- an earlier launcher/input integration before the current boot chooser delay
- boot image/init work
- LK/bootloader work

For V18, keep the safe Android-level scope:

- Stop showing the boot chooser during normal remembered/default boot.
- Add marker logging that records why the chooser was or was not shown.
- Leave true power-on held-button chooser as the next boot-layer phase after the music UI is stable.

### 3. Database Reliability And Evidence

V18 should keep Database primary but add better proof:

- Log whether expected database files exist after startup.
- Log `database_idx.tcd`, `database_tmp.tcd`, and core `database_*.tcd` sizes.
- Consider adding a small Rockbox-side diagnostic/plugin or startup check if Android cannot see enough tagcache state.
- Keep `tagcache_autoupdate: on`.
- Avoid overwriting an existing user-modified config unless the config version is older than V18.
- Consider increasing limits if all-track lists are clipped:
  - `Max Entries in File Browser`
  - `Max Playlist Size`

### 4. Music-First Root Navigation

V18 should stop relying on Files as the main music route:

- Keep Database first.
- Add or package shortcuts for:
  - Albums
  - Artists
  - All Songs / Tracks
  - Shuffle Songs
  - PictureFlow
  - Files
  - Settings
- If native shortcut support cannot invoke Database nodes cleanly, patch the Y2 root menu or provide a simple custom menu.

### 5. Shuffle All

Expose the documented Database `Shuffle Songs` function clearly. The target behavior is one obvious menu item:

```text
Shuffle Songs
```

Fallback if direct Database action wiring is not clean:

- provide a default playlist/shortcut route
- document file-browser fallback only as a backup, not the main UX

### 6. PictureFlow / Cover Flow

V18 should expose PictureFlow because the plugin is already present on-device.

Minimum V18 scope:

- Add a visible PictureFlow shortcut.
- Add marker/log checks that PictureFlow assets exist.
- Add guidance/utility plan for external art files because none were found on the current exposed storage.

Not enough for full artwork flow unless album art exists:

- PictureFlow cannot use embedded art directly.
- Need `folder.jpg`, `cover.jpg`, or `/.rockbox/albumart/albumartist-albumtitle.jpg`.
- Add a PC-side extraction/conversion workflow for embedded art before treating PictureFlow as complete.

### 7. Now Playing And Back Behavior

Investigate and patch where practical:

- `Now Playing` launched from root/menu should return to that menu, not unwind the old Files path.
- Candidate V18 behavior: short Back from WPS returns to root menu; file-tree back remains available only while actually browsing Files.
- Add marker logging around Activity pause/resume and possibly Rockbox action contexts if patching native key handling.

### 8. WPS Album Art Geometry

Fix skewed album art in Now Playing:

- Inspect current iClassic WPS album-art viewport.
- Create a Y2-derived iClassic WPS if needed.
- Use a square album-art viewport and centered/scaled display.
- Preserve iClassic CC-BY-SA attribution if modifying/deriving.

Candidate theme update from user:

```text
https://github.com/y1-community/themes/tree/main/iClassic_Square_Reworked_360p
```

Local checkout already contains it:

```text
13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p/.rockbox
```

Source checkout commit:

```text
b026e4e55889800bd742dbae85f298698ab702f1
```

Files of interest:

```text
.rockbox/themes/iClassic-MOD.cfg
.rockbox/wps/iClassic-MOD.wps
.rockbox/wps/iClassic-MOD.sbs
.rockbox/wps/iClassic-MOD.fms
.rockbox/backdrops/iClassic_bd-MOD.bmp
.rockbox/fonts/21-Adobe-Helvetica-Bold.fnt
.rockbox/fonts/27-Adobe-Helvetica-Bold.fnt
.rockbox/wps/iClassic-MOD/*
```

Geometry notes:

- Current V17 theme WPS uses `%Cl(4,6,207,207,c,c)` for Now Playing album art.
- `iClassic_Square_Reworked_360p` WPS also uses `%Cl(4,6,207,207,c,c)`.
- The reworked theme changes `%Cd%?C<frame|>` to plain `%Cd`, meaning it draws album art without conditionally drawing the decorative frame on top.
- The reworked SBS has a full-screen square-art treatment: `%Cl(0,0,360,360,c,c)`.
- This theme is still worth testing because the user-reported skew may come from the current theme/frame/SBS interaction rather than the WPS square dimensions alone.

V18 should package this as an additional selectable theme and make it the default V18 test theme:

```text
wps: /.rockbox/wps/iClassic-MOD.wps
sbs: /.rockbox/wps/iClassic-MOD.sbs
backdrop: /.rockbox/backdrops/iClassic_bd-MOD.bmp
font: /.rockbox/fonts/27-Adobe-Helvetica-Bold.fnt
iconset: /.rockbox/icons/Barebones-4x14.bmp
viewers iconset: /.rockbox/icons/Barebones-4x14.bmp
```

Keep the original `iClassic_v1.2_360p` packaged too so the user can switch back through Rockbox theme settings.

This cannot be proven to fix skew until flashed and tested on-device. It should be treated as the first V18 theme experiment, not as a guaranteed fix.

### 9. Wake Latency

Add timing markers before changing behavior:

- Android key delivery timestamp.
- Activity `onResume` timestamp.
- framebuffer `surfaceChanged` and first redraw timestamp.
- Rockbox/backlight wake path if accessible.

The marker already shows repeated `onPause`/`onResume` and framebuffer redraws, but not the input event that caused them.

### Must Fix First

1. Preserve V17 playback-from-Files success.
2. Read the V17 marker file from:

```text
F:\y2_rockbox_v17_*.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v17_*.txt
```

3. Confirm whether manual Database initialize/update succeeds.
4. If the database fails, add marker logging around:
   - selected storage roots
   - database init/update path
   - tagcache file creation
   - database commit failures
   - visible music directory count
5. Add a startup/default path that prefers Database or a Music-facing shortcut over raw Files once Database is usable.

### Navigation Changes

Candidate changes:

- Keep Files available, but stop making it the primary music path.
- Add a first-screen Y2 music menu or shortcuts:
  - Albums
  - Artists
  - All Songs
  - Shuffle Songs
  - PictureFlow
  - Files
  - Settings
- Investigate `Now Playing` return behavior:
  - Expected Y2 behavior: Back returns to the menu that launched Now Playing.
  - Observed Rockbox behavior: Back unwinds the previous file-tree context.
  - Likely fix path: root-menu / WPS navigation stack patch or a Y2 wrapper shortcut that launches WPS without preserving file-browser context.
- Consider remapping short Back in WPS to root menu, and reserve a long Back/Menu action for file-tree back, if Rockbox action contexts allow this cleanly.

### Database and Shuffle All

Candidate changes:

- Make `Database -> Shuffle Songs` discoverable as a root shortcut.
- If supported by Rockbox config/shortcuts, package a default shortcut entry for Shuffle Songs.
- If not enough, patch the Y2 root menu to expose a `Shuffle Songs` action.
- Increase relevant limits if the all-track list is clipped:
  - `Max Entries in File Browser`
  - `Max Playlist Size`
- Consider defaulting:

```text
database auto update: on
database load to ram: on or quick, if stable on Y2 memory
```

Only enable `Load to RAM` after checking Y2 memory behavior; the manual says it improves browsing but can lengthen boot activity.

### PictureFlow / Cover Flow

Candidate changes:

- Ensure PictureFlow plugin and its bitmap resources are packaged in the full Rockbox resource payload.
- Add a visible `PictureFlow` shortcut.
- Add a first-run instruction marker/log so we can tell whether it is:
  - waiting for database
  - building album index
  - building artwork cache
  - missing cover art
  - failing to open plugin/resource paths
- Package a default `pictureflow.cfg` tuned for 480x360 if the plugin supports config defaults.
- Verify Y2 key mapping in PictureFlow:
  - wheel up/down or left/right scrolls albums
  - center enters track list / plays
  - back exits track list or exits PictureFlow
  - menu opens PictureFlow menu
- Album art plan:
  - Prefer `folder.jpg` / `cover.jpg` in album folders.
  - For libraries with embedded art only, run or provide a PC-side extractor/converter before expecting PictureFlow to work.
  - Avoid progressive JPEGs.
  - Consider resizing to a sane square size for Y2, such as 300x300 or 320x320, to reduce cache-build time.

### Now Playing Album Art Skew

Likely cause is WPS/theme geometry mismatch for the Y2 framebuffer/aspect. V17 uses a 480x360 landscape framebuffer and an iClassic-derived theme; the WPS album-art viewport may be stretching or using dimensions intended for a different target.

Candidate changes:

- Inspect packaged `iClassic.wps` album-art tags and viewport dimensions.
- Compare with Rockbox WPS album-art syntax.
- Use a square viewport sized for Y2 landscape, avoiding stretch:

```text
album art viewport: square
preserve aspect ratio: required
fit within available Now Playing area
```

- If theme syntax cannot preserve aspect as desired, use a local Y2-derived WPS variant instead of modifying the upstream theme files in place.
- Keep CC-BY-SA attribution if deriving from iClassic.

### Boot and Wake

Stock UI first:

- V17 is still Android-level boot management. Stock UI appearing before Rockbox is expected unless we move earlier than `BOOT_COMPLETED` or replace/hook the launcher more aggressively.
- Safer next step: shorten and harden Android-level dispatch only if markers show enough boot margin.
- Riskier later step: launcher-level or boot-image/LK work. Do not combine this with the next music-browser build.

Wake delay:

- Add marker timestamps around Android key delivery, Activity resume, framebuffer redraw, and Rockbox wake/backlight handling.
- Do not assume the center key itself is slow until timestamps separate input latency from redraw/service resume latency.

## Proposed Next Physical Test After Next Build

1. Boot V18 and record whether stock UI still appears before Rockbox and for how long.
2. Confirm music playback still works from Files.
3. Run Database initialize/update and record completion or failure text.
4. Try `Database -> Shuffle Songs`.
5. Try `PictureFlow`; record whether it asks to build cache, shows missing art, or crashes/exits.
6. Start a track, open Now Playing, press Back, and record the destination.
7. Check Now Playing album art aspect ratio.
8. Sleep/wake with center click and record perceived delay.
9. Preserve marker files before flashing any later build.

## Current Decision

Wait for:

- explicit approval to start V18 implementation
- confirmation of whether the SD card library has external `folder.jpg` / `cover.jpg` art or only embedded art

Do not start the next build yet.
