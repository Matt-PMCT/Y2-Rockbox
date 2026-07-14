# Y2 Rockbox System Prototype V21 Rollback Stability Build Plan

Date: 2026-07-14

Status: completed. V21 was built and offline-validated on 2026-07-14.

Final build and validation docs:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_BUILD.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_VALIDATION.md
```

## Starting Point

Start V21 from the current patched Rockbox source after V20, but treat V21 as a rollback/stabilization build.

Read first:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_PHYSICAL_FINDINGS_AND_V21_PLAN.md
00_project_docs/Y2_ROCKBOX_PATCH_PLAN.md
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_root.txt
Progress logs/y2_rockbox_v20_fm_bt_boot_theme_marker_physical_app.txt
```

Do not carry forward V20's "manual USB theme install only" decision. V21 must ship the known community themes in the firmware resource payload again.

## V21 Goals

Primary goals:

1. Restore a known-good visual state by packaging community themes again.
2. Use an explicit default theme instead of the raw fallback UI.
3. Keep the V20 boot-key concept but make it readable and usable.
4. Make Center-held during the boot-key window open Boot Settings.
5. Improve marker logs enough to correlate with the user's boot video.
6. Fix resource-cache logic so resources do not extract every reboot when current.
7. Preserve V19/V20 startup stability: no automatic Database-first boot.

Out of scope for V21:

- Bootloader-level held-button detection.
- New Bluetooth/FM behavior beyond keeping existing V20 entries if they do not interfere.
- Deep custom Database browser changes.
- New visual theme design work beyond packaging/selecting existing themes.

## Planned Build Identity

Use these names:

```text
Marker: y2_rockbox_v21_rollback_stability_marker.txt
APK dir: 12_build_outputs/rockbox-android-y2-v21
APK: 12_build_outputs/rockbox-android-y2-v21/rockbox-y2-v21-rollback-stability.apk
Resource zip: 12_build_outputs/rockbox-android-y2-v21/rockbox-y2-v21-rollback-stability-full.zip
Flash package: 12_build_outputs/y2-rockbox-system-prototype-rom-v21-rollback-stability.zip
Raw package dir: 12_build_outputs/y2-rockbox-system-prototype-v21-rollback-stability-fullraw
Build doc: 00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_BUILD.md
Validation doc: 00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_VALIDATION.md
```

Build scripts to create by copying and adapting V20 scripts:

```text
00_tools/build_rockbox_y2_v21_rollback_stability_wsl.sh
00_tools/build_rockbox_y2_v21_rollback_stability.sh
00_tools/build_y2_rockbox_v21_rollback_stability.sh
```

## Source Changes

### Versioning

Update Android/Rockbox source constants:

```text
Y2_CONFIG_VERSION = "21"
Y2_RESOURCE_VERSION = "21"
Marker filename = y2_rockbox_v21_rollback_stability_marker.txt
```

If there are hardcoded V20 marker strings or log labels, update them to V21.

### Theme Packaging

V21 must overlay these complete `.rockbox` subtrees into `rockbox-full.zip` before `make apk`:

```text
13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox
13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p/.rockbox
13_external_tools/y1-community-themes/SNAZZ3_360p/.rockbox
13_external_tools/y1-community-themes/PodOne_360p/.rockbox
```

Expected WSL script variables:

```bash
ICLASSIC_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_v1.2_360p"
SQUARE_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p"
SNAZZ3_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/SNAZZ3_360p"
PODONE_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/PodOne_360p"
```

Expected overlay commands:

```bash
(cd "$ICLASSIC_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$SQUARE_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$SNAZZ3_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$PODONE_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
```

Before overlaying, fail early if any required theme cfg is missing.

### Default Theme

Use conservative default for V21:

```text
wps: /.rockbox/wps/iClassic-MOD.wps
sbs: /.rockbox/wps/iClassic-MOD.sbs
fms: /.rockbox/wps/iClassic-MOD.fms
backdrop: /.rockbox/backdrops/iClassic_bd-MOD.bmp
font: /.rockbox/fonts/27-Adobe-Helvetica-Bold.fnt
```

Reason: `iClassic-MOD` fixed V18 Now Playing artwork geometry and is the safest rollback default after V20's broken fallback UI.

Keep `PodOne` and `SNAZZ3` selectable through Theme Settings for visual testing.

### Generated Config

Generated V21 config should remain root/Shortcuts-first:

```text
root menu order: shortcuts,database,wps,files,settings,playlists,system_menu
start in screen: root
default browser: database
```

But add explicit theme lines from the default theme section above.

Keep database scan paths:

```text
database scan paths: /storage/sdcard1/Music:/storage/sdcard0/Music:/sdcard/Music:/sdcard
```

Shortcut order should avoid making a database-dependent item first:

```text
SD Music
Internal Music
PictureFlow
Play SD Music...
Play Internal Music...
Shuffle
```

PictureFlow remains packaged, but should not be first because it requires a ready/enabled database.

### Boot-Key UX

Keep Android-level boot-key capture.

Set:

```text
NO_BUTTON_TIMEOUT_MS = 8000-10000
BOOT_LAUNCH_DELAY_MS = 1000-2000
```

Desired mapping:

```text
No button -> Rockbox
MENU -> Stock
Center -> Boot Settings
Left -> None
Right -> None
Play/Pause -> None
```

Add a visible countdown or update the text every second so the video can show whether the timeout is behaving.

Center-held requirement:

- Holding or pressing Center during the boot-key window must open `Y2BootSettingsActivity`.
- Rockbox must not be launched underneath Boot Settings.

### Boot/Reassert Guard

Add guard state while boot UI is visible:

```text
bootKeyCaptureActive=true
bootSettingsActive=true
```

Storage receivers and launch service must skip Rockbox foreground/reassert while either flag is true.

Log skipped reasserts with reason:

```text
skip reassert reason=boot-key-active
skip reassert reason=boot-settings-active
```

### Resource Cache

Do not use `/rocks/credits.rock` as the extraction sentinel.

V21 should decide extraction from:

```text
y2_resource_version.txt == 21
required theme/resource files exist
```

Required resource files for cache decision:

```text
/.rockbox/themes/iClassic-MOD.cfg
/.rockbox/wps/iClassic-MOD.wps
/.rockbox/themes/iClassic.cfg
/.rockbox/themes/PodOne.cfg
/.rockbox/wps/PodOne.wps
/.rockbox/themes/SNAZZ3.cfg
/.rockbox/wps/SNAZZ3.wps
/.rockbox/rocks/demos/pictureflow.rock
```

If marker is current and required files exist, skip extraction.

If marker is missing/outdated or any required file is missing, extract and then rewrite marker.

### Marker Logging

Improve marker format enough to match the user's boot video.

Each important line should include:

```text
buildVersion=21
bootSessionId=<id>
elapsedMs=<SystemClock.elapsedRealtime>
wallMs=<System.currentTimeMillis>
component=<receiver/service/activity>
event=<event>
defaultBoot=<value>
selectedFirmware=<value>
actions noButton/menu/center/left/right/play=<values>
bootKeyCaptureActive=<true/false>
bootSettingsActive=<true/false>
rockboxServiceRunning=<true/false>
rockboxActivityAttached=<true/false>
```

Minimum required event logs:

```text
BootReceiver:onReceive
BootLaunch:onStartCommand
BootLaunch:dispatchBootDefault
BootKey:onCreate timeoutMs=...
BootKey:countdown remainingMs=...
BootKey:onKeyDown keyCode=... repeat=...
BootKey:onKeyUp keyCode=...
BootKey:applyAction reason=... action=...
BootKey:finish reason=...
BootSettings:onCreate
BootSettings:saved
BootSettings:cancel
StorageReceiver:onReceive
StorageReceiver:skip reassert reason=...
ResourceCheck: requiredFile path=... exists=... size=...
ResourceCheck: decision=extract|skip reason=...
ThemeState: iClassicMOD/iClassic/PodOne/SNAZZ3 exists=...
ConfigState: activeWps/activeSbs/activeFont=...
DatabaseState: idx/tmp/tmpSize/databaseFiles=...
DatabaseGuard: action=allow|avoid reason=...
RockboxActivity:onCreate/onResume/onPause/onStop
RockboxFramebuffer:firstUpdate
```

## Validation Gates

V21 validation must fail if any of these are false:

- APK builds.
- `rockbox-full.zip` exists.
- `rockbox-full.zip` contains:

```text
.rockbox/themes/iClassic-MOD.cfg
.rockbox/wps/iClassic-MOD.wps
.rockbox/wps/iClassic-MOD.sbs
.rockbox/themes/iClassic.cfg
.rockbox/wps/iClassic.wps
.rockbox/themes/PodOne.cfg
.rockbox/wps/PodOne.wps
.rockbox/themes/SNAZZ3.cfg
.rockbox/wps/SNAZZ3.wps
.rockbox/rocks/demos/pictureflow.rock
```

- APK contains required native libraries.
- Flash package validates as Y2 package shape.
- Sparse `system.img` has no fill chunks.
- Dumped `/app/Rockbox.apk` matches source APK.
- Dumped injected `/system/lib/*.so` files match APK libraries.
- Critical firmware files remain unchanged vs the proven base package.

## Physical Test Checklist

User will film boot.

After flashing V21:

1. First boot with no button:
   - Rockbox starts.
   - No automatic database prompt appears.
   - Default theme is `iClassic-MOD`, not fallback.
2. Reboot with no button:
   - Boot-key screen remains readable for at least 8 seconds.
   - Rockbox starts after timeout.
3. Reboot and hold MENU during boot-key screen:
   - Stock remains active.
   - Rockbox does not foreground itself.
4. Reboot and hold Center during boot-key screen:
   - Boot Settings opens.
   - Rockbox does not launch underneath it.
5. In Rockbox:
   - `Settings -> Theme Settings -> Browse Themes` lists `iClassic`, `iClassic-MOD`, `PodOne`, and `SNAZZ3`.
6. Confirm stable navigation:
   - Shortcuts first.
   - SD Music/Internal Music are before PictureFlow.
7. Manually update Database:
   - No reboot/freeze.
   - `database_idx.tcd` exists after completion.
8. Reboot again:
   - No repeated resource extraction progress if resources are current.
9. Preserve V21 marker files:

```text
F:\y2_rockbox_v21_rollback_stability_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v21_rollback_stability_marker.txt
```

## Next Work When Resuming

When the user returns and asks to start V21:

1. Read this file and the V20 physical findings doc.
2. Inspect current dirty worktree before editing.
3. Patch source for V21 versioning, boot-key timing, reassert guard, resource cache, config/theme defaults, shortcuts, and marker logging.
4. Create V21 build scripts by copying V20 script names and adapting artifact names/theme overlays.
5. Run build and validation.
6. Write V21 build and validation docs.
7. Do not flash or instruct flashing until validation passes.
