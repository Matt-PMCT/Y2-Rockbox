# Y2 Rockbox System Prototype V16 Plan

Date: 2026-07-14

Status: implementation/build in progress. User explicitly requested V16 build on 2026-07-14.

## V16 Build Scope Update

V16 is now the iClassic/sticky-session prototype, not just a plan.

Implemented scope:

- Shorten Android-level boot dispatch from 60 seconds to 5 seconds.
- Add persisted boot default choices: ask every boot, Rockbox by default, or stock by default.
- Add a Boot Settings dialog reachable from the initial boot chooser.
- Set a boot-session selected firmware flag when Rockbox or stock is chosen.
- Reassert Rockbox after USB storage disconnect/remount when Rockbox was selected for the current boot session.
- Package the iClassic 360p theme into the Rockbox resource payload and make it the default generated V16 config.
- Preserve user theme selection after first run by only overwriting missing or older Y2-generated configs.
- Copy every APK `lib/armeabi/*.so` into `/system/lib`, not only `librockbox.so` and `libmisc.so`.

Not implemented in V16:

- True pre-Android bootloader-level dual boot.
- Held-button boot mapping at power-on.
- Save-and-reboot from Boot Settings.
- Stock-style category launcher rewrite inside Rockbox.

Reason:

- The current `system.img` prototype starts after Android has booted far enough to deliver `BOOT_COMPLETED`.
- Power-on held-button routing needs earlier boot-stage work, likely `lk`/boot image or stock launcher/key input integration.
- V16 starts the boot settings model safely at the Android layer while Rockbox playback and stock fallback are still being stabilized.

## V15 Physical Result

User flashed V15 and confirmed:

- Device booted into Rockbox.
- Android-level dual boot choice worked.
- Font/display readability was much improved.
- After disconnecting USB storage mode, the visible UI returned to stock firmware/launcher.
- Rockbox UI did not look like the stock Y2 category UI; user expected Music, Videos, Audiobooks, Podcasts, etc., but mainly saw Rockbox-style settings/file-manager surfaces.

Marker files found on mounted internal storage:

```text
F:\y2_rockbox_v15_readable_dualboot_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v15_readable_dualboot_marker.txt
```

Screenshots:

- Searched internal storage and SD card mounted as `F:\` and `G:\`.
- Checked `F:\DCIM`, `F:\Pictures`, `G:\DCIM`, and broader non-theme image locations.
- No user screenshots were found.
- Only bundled Rockbox/theme image assets were present.
- If screenshots were captured, they were not exposed through USB mass storage.

## Marker Interpretation

Important V15 marker sequence:

```text
Y2BootReceiver:onReceive action=android.intent.action.BOOT_COMPLETED
Y2BootLaunchService:onStartCommand action=org.rockbox.y2.BOOT_COMPLETED
Y2BootLaunchService:launching Y2BootChoiceActivity
Y2BootChoiceActivity:onCreate
Y2BootChoiceActivity:launchRockbox reason=dialog
RockboxActivity:onCreate start
RockboxActivity:checkExternalStorage attempt=0 state=mounted path=/storage/sdcard0 exists=true isDirectory=true canRead=true canWrite=true
RockboxService:System.loadLibrary rockbox success
RockboxService:extract complete
RockboxService:writing default config path=/storage/sdcard0/.rockbox/config.cfg
RockboxService:native main begin
RockboxFramebuffer:constructed displayMetrics=480x360 densityDpi=160 density=1.0
RockboxFramebuffer:surfaceChanged format=4 surface=480x360 native=480x360 dst=0,0-480,360
RockboxFramebuffer:firstUpdate mode=full native=480x360 surface=480x360 bitmap=480x360 dst=0,0-480,360
RockboxActivity:onPause
RockboxActivity:onStop
```

Findings:

- V15 successfully reached native Rockbox and displayed a readable framebuffer.
- There was no `UNCAUGHT_EXCEPTION` in the marker.
- Rockbox paused/stopped about two minutes after launch.
- The stock return after USB disconnect is likely an Android activity/task lifecycle problem, not a native Rockbox crash.
- Current `RockboxActivity.onPause()` and `onStop()` only log and detach visibility/activity; they do not reassert Rockbox as foreground after USB mass storage exits.
- V15 does not persist a "Rockbox was selected for this boot session" flag, so nothing knows to bring Rockbox back after stock/USB surfaces interrupt it.

## Version / Upstream Notes

V15 extracted Rockbox info:

```text
Target: android
Target id: 74
Version: -260713
Binary: librockbox.so
Features: crossfade:headphone_detection:hotkey:lcd_bitmap:lcd_non-mono:lcd_color:pitchscreen:quickscreen:rtc:swcodec:tagcache:touchscreen:large_plugin_buffer:ab_repeat_buttons:albumart:perceptual_volume:codec_aac_he
```

Interpretation:

- V15 is a custom Rockbox Android/Y2 build from 2026-07-13 source state, not an official stable release package.
- Local Android source is based on `multiwirth/rockbox-y1`, branch `y1`.
- Local source currently has Y2 commits ahead of `origin/y1`.
- GitHub Rockbox mirror reports upstream HEAD separately from this Y1 Android fork, and tag `v4.0-final` exists upstream.
- Do not blindly switch to upstream Rockbox master for V16; the Y1 Android fork carries the Android-hosted port shape we are using. Upstream comparison can be a later task.

## Rockbox Menu / Category Finding

The stock Y2 launcher has category tiles/assets such as Music, Videos, Audiobooks, Podcasts/ebook-style sections, Photos, FM, Settings, etc.

Rockbox does not present that stock launcher model by default. Local source confirms the root menu is built from Rockbox concepts in:

```text
11_rockbox_android/rockbox-y1/apps/root_menu.c
```

Default order includes entries such as:

```text
bookmarks
files
database
wps / now playing
settings
playlists
system_menu
shortcuts
```

Android builds also exclude `plugins` from the default root menu with:

```c
#if !(CONFIG_PLATFORM & PLATFORM_ANDROID)
    { "plugins", &rocks_browser },
#endif
```

V16 should not promise a stock-style media-category launcher unless we explicitly patch Rockbox UI/menu behavior. The practical near-term fix is to make Rockbox start in a useful browser location and optionally configure root menu ordering/shortcuts.

External Rockbox UI research:

- Rockbox's documented iPod Video/iPod Classic-style main menu entries are Rockbox concepts, not stock-DAP tiles: Recent Bookmarks, Files, Database, Now Playing/Resume Playback, Settings, Recording, Playlist, Plugins, System, and Quick Screen.
- The Files browser is a filesystem browser.
- The Database browser is the closest Rockbox-native equivalent to a DAP music UI because it organizes by metadata such as artist, album, genre, and song.
- Rockbox theme selection is normally done inside Rockbox through Settings -> Theme Settings -> Browse Themes. Installed `.cfg` files under `/.rockbox/themes` are selectable by the user.
- Rockbox Utility also has a theme installation path through its integrated theme browser, but on the Y2 prototype we are prepackaging the theme into the firmware payload instead of relying on network/theme-manager installation on-device.

V16 UI conclusion:

- Default to iClassic visual styling.
- Start in Database where possible and set the default browser to Database.
- Keep Files available because it is useful for troubleshooting and manual browsing.
- Leave Settings and Theme Settings accessible so the user can still change themes normally.
- Do not hide Rockbox's settings/system menus until playback and database behavior are stable.

Research sources:

- Rockbox iPod Video manual, Main Menu: `https://docs.huihoo.com/rockbox/rockbox-ipodvideo/rockbox-buildch5.html`
- Rockbox iPod Video manual, Browsing and Playing: `https://docs.huihoo.com/rockbox/rockbox-ipodvideo/rockbox-buildch4.html`
- Rockbox iPod Video manual, Theme Settings: `https://docs.huihoo.com/rockbox/rockbox-ipodvideo/rockbox-buildch8.html`
- Rockbox Themes site: `https://themes.rockbox.org/`

## V16 Goals

Primary goals:

- Shorten the boot choice auto-launch delay.
- After the user selects Rockbox, keep Rockbox as the only visible firmware UI until the device is powered off or restarted.
- Recover foreground Rockbox after USB storage mode disconnect/remount.
- Wrap Rockbox in the downloaded iClassic 360p theme while preserving a readable fallback if the theme fails.
- Add marker logging that proves what happens around USB/storage transitions.

Secondary goals:

- Make the first visible Rockbox screen more useful to the Y2 user.
- Avoid pretending Rockbox has stock Y2 categories unless we implement them.
- Keep V16 as a system-image-only change; do not touch preloader, LK, boot, recovery, partition tables, or userdata logic beyond the existing package flow.

Playback fix goal:

- User reported Rockbox could not play music and appeared to skip through each song.
- V15 APK contained codec shared libraries such as `libmpa.so`, `libflac.so`, `libaac.so`, and `libvorbis.so`.
- V15 system packaging copied only `librockbox.so` and `libmisc.so` into `/system/lib`.
- The Android Rockbox port loads codecs as shared libraries from the binary path on Android.
- V16 packaging must install the full APK `lib/armeabi/*.so` set into `/system/lib`; otherwise playback can fail even though the UI launches.

## Proposed Code Changes

### 1. Shorten boot choice delay

File:

```text
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootLaunchService.java
```

V15:

```java
private static final long LAUNCH_DELAY_MS = 60000L;
```

V16 implemented:

```java
private static final long BOOT_LAUNCH_DELAY_MS = 5000L;
```

Rationale:

- V15 marker confirms stock boot is complete enough for the choice screen.
- User wants less waiting before auto-launch/choice.
- Use 5 seconds first; if stock boot races appear, increase to 10 seconds.

### 2. Add boot-session Rockbox selection state

Add a small Android-side helper:

```text
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootState.java
```

Use private app `SharedPreferences` or an app-private marker file, with values:

```text
default_boot = ask | rockbox | stock
selected_firmware = rockbox | stock | unset
boot_elapsed_ms = ...
```

Important behavior:

- Set `rockbox` when `Y2BootChoiceActivity.launchRockbox(...)` runs.
- Set `stock` when `Y2BootChoiceActivity.chooseStock(...)` runs.
- Clear/reset naturally on power cycle if possible. If using persistent storage, include boot/session discrimination so a previous Rockbox choice does not force Rockbox forever after a reboot.

Recommended Android 4.4-compatible session discriminator:

- Store the value only after `BOOT_COMPLETED`.
- Store `SystemClock.elapsedRealtime()` with the choice.
- Treat the choice as valid only if elapsed realtime is plausible for the current boot, for example less than 24 hours and not greater than current elapsed realtime.
- On each new `BOOT_COMPLETED`, reset the choice to `unset` before showing the choice screen.

### 3. Bring Rockbox back after USB/storage interruption

Add a receiver or service path that can relaunch/foreground Rockbox when storage remounts and the current boot-session choice is `rockbox`.

Candidate manifest receiver actions:

```text
android.intent.action.MEDIA_MOUNTED
android.intent.action.MEDIA_SCANNER_FINISHED
android.intent.action.MEDIA_UNMOUNTED
android.intent.action.MEDIA_SHARED
android.intent.action.UMS_CONNECTED
android.intent.action.UMS_DISCONNECTED
```

Notes:

- Android storage broadcasts vary by version/device, so log all relevant actions first.
- `MEDIA_MOUNTED` receivers require a `file` data scheme in the intent filter.
- Avoid relaunching while storage is unavailable. Relaunch only after `/storage/sdcard0` is mounted/readable/writable.
- Use a short delay after remount, e.g. 1500-3000 ms, before starting `RockboxActivity`.

New files:

```text
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootState.java
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2StorageReceiver.java
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootSettingsActivity.java
```

Candidate behavior:

```text
onReceive(action):
  marker log action + storage state
  if boot-state says Rockbox selected:
    start Y2RockboxForegroundService or RockboxActivity after remount delay
```

### 4. Avoid finishing Rockbox on transient storage unavailability

File:

```text
11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxActivity.java
```

Current storage wait failure:

```java
Toast.makeText(this, "Storage is not ready for Rockbox.", Toast.LENGTH_LONG).show();
Y2Marker.write(this, "RockboxActivity:storage unavailable, not starting service");
finish();
```

V16 consideration:

- If Rockbox was selected for this boot, do not simply finish back to stock after transient USB/storage state.
- Keep a simple "Waiting for storage..." full-screen Activity state or retry for longer after USB disconnect.
- If final failure is necessary, log exact state and show a Rockbox-owned error rather than silently revealing stock.

### 5. Reassert foreground on resume/remount

Files:

```text
RockboxActivity.java
RockboxService.java
```

Current:

- `onPause()` logs and `setVisible(false)`.
- `onStop()` logs and `setServiceActivity(false)`.
- Service may continue, but foreground Activity is no longer visible.

V16 should log and test:

- Whether `RockboxService.getInstance()` remains non-null after USB storage mode.
- Whether native Rockbox is still running after `onStop`.
- Whether starting `RockboxActivity` again reattaches framebuffer cleanly.

Do not kill/restart native Rockbox unless logs prove it is dead. Prefer reattaching the Activity/framebuffer to an existing service first.

## Default Config / UI Adjustments

V15 generated config on device:

```text
font: /.rockbox/fonts/32-Terminus-Bold.fnt
start directory: /storage/sdcard0/
ui viewport: 8,28,464,324,1,FFFFFF,000000
show icons: off
statusbar: top
```

Requested V16 theme:

```text
Source URL: https://github.com/y1-community/themes/tree/main/iClassic_v1.2_360p/.rockbox
Local checkout: 13_external_tools/y1-community-themes
Theme path: 13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox
Source commit: b026e4e55889800bd742dbae85f298698ab702f1
Theme config: .rockbox/themes/iClassic.cfg
```

iClassic 360p theme inventory:

```text
.rockbox/backdrops/iClassic_bd.bmp
.rockbox/fonts/*.fnt
.rockbox/icons/Barebones-4x14.bmp
.rockbox/themes/iClassic.cfg
.rockbox/wps/iClassic.wps
.rockbox/wps/iClassic.sbs
.rockbox/wps/iClassic.fms
.rockbox/wps/iClassic/*.bmp
```

Theme config currently sets:

```text
wps: /.rockbox/wps/iClassic.wps
sbs: /.rockbox/wps/iClassic.sbs
backdrop: /.rockbox/backdrops/iClassic_bd.bmp
font: /.rockbox/fonts/27-Pragmatica-Bold.fnt
iconset: /.rockbox/icons/Barebones-4x14.bmp
viewers iconset: /.rockbox/icons/Barebones-4x14.bmp
background color: FFFFFF
foreground color: 000000
statusbar: off
scrollbar: off
selector type: bar (gradient)
show icons: on
list padding: 10
```

Theme license / attribution note:

```text
The iClassic.cfg header says the theme is Creative Commons Attribution-Share Alike 3.0.
If modified/derived, include attribution text:
"Modified/Derived from iClassic theme for iPod Video (CC-BY-SA 3.0) by Humberto Santana"
```

V16 options:

1. Include the complete iClassic `.rockbox` subtree in the Rockbox resource payload for V16.
2. Set generated default config to use iClassic as the active theme:

```text
wps: /.rockbox/wps/iClassic.wps
sbs: /.rockbox/wps/iClassic.sbs
backdrop: /.rockbox/backdrops/iClassic_bd.bmp
font: /.rockbox/fonts/27-Pragmatica-Bold.fnt
iconset: /.rockbox/icons/Barebones-4x14.bmp
viewers iconset: /.rockbox/icons/Barebones-4x14.bmp
statusbar: off
show icons: on
```

3. Preserve a documented fallback to the V15 high-contrast config if iClassic has unreadable text, missing assets, or WPS/SBS parse failures on the Y2.
4. Change start directory to `/storage/sdcard1/Music` if SD card is present, otherwise `/storage/sdcard0/Music`.
5. Consider `start in screen` / `browser_default` settings so boot lands in Files or Database rather than settings-heavy menus.
6. Consider a custom root menu order if Rockbox accepts it cleanly:

```text
root menu order: files,database,wps,playlists,settings,system_menu,shortcuts
```

Avoid for V16 unless tested locally:

- Deep Rockbox UI surgery to create stock-style Music/Videos/Audiobooks/Podcasts categories.
- Further theme-heavy changes beyond installing iClassic as requested.

Packaging note for V16:

- Do not merely copy the theme to the device after boot; it should be included in the V16 `libmisc.so` / Rockbox resource zip path so first launch extracts it automatically.
- The V15 build used `make fullzip` and packed `rockbox-full.zip` into `libmisc.so`; V16 should merge/copy the iClassic `.rockbox` files into the resource tree before packing.
- Verify final `rockbox-full.zip` or equivalent contains `themes/iClassic.cfg`, `wps/iClassic.wps`, `wps/iClassic.sbs`, the `wps/iClassic/` bitmap folder, `backdrops/iClassic_bd.bmp`, fonts, and icons.
- Keep the attribution/license text in the packaged theme files.

## Marker Logging To Add

V16 marker file should be:

```text
y2_rockbox_v16_iclassic_sticky_marker.txt
```

Add logs for:

```text
Y2BootLaunchService:delayMs=...
Y2BootChoiceActivity:launchRockbox reason=...
Y2BootState:setSelected rockbox/stock elapsed=...
Y2StorageReceiver:onReceive action=... state=... selected=...
Y2StorageReceiver:scheduledRelaunch delay=...
Y2StorageReceiver:skipRelaunch reason=...
RockboxActivity:onPause selected=... serviceExists=...
RockboxActivity:onStop selected=... serviceExists=...
RockboxActivity:onResume selected=... serviceExists=...
RockboxService:isRunning / rockbox_running state if accessible
RockboxActivity:reattach framebuffer/service if added
```

Physical test markers to preserve:

```text
F:\y2_rockbox_v16_sticky_dualboot_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v16_sticky_dualboot_marker.txt
```

Actual V16 marker files:

```text
F:\y2_rockbox_v16_iclassic_sticky_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v16_iclassic_sticky_marker.txt
```

## V16 Test Plan

1. Flash V16.
2. Confirm choice/default dispatch happens after about 5 seconds, not 60 seconds.
3. If default is `ask`, confirm the boot chooser appears.
4. Open Boot Settings from the chooser and test `Ask every boot`, `Boot Rockbox by default`, and `Boot Stock by default` across reboots.
5. Select Stock once:
   - Expected: remains stock for that boot/session.
   - Marker should show `selected=stock`.
6. Reboot and select Rockbox:
   - Expected: readable V15-style Rockbox display.
   - Marker should show `selected=rockbox`.
7. Confirm iClassic is the active theme and `Settings -> Theme Settings -> Browse Themes` still lists/selects installed themes.
8. Initialize/update the Rockbox Database if prompted.
9. Test music playback from Database and Files.
10. Connect USB storage mode from Rockbox.
11. Disconnect/eject USB storage.
12. Expected:
   - Rockbox returns to foreground automatically.
   - Stock launcher should not remain visible unless the device was restarted or powered off.
13. Preserve V16 marker files.
14. If screenshots are attempted again, verify whether the device actually creates files in `DCIM`, `Pictures`, or another visible path.

## Do Not Do In V16

- Do not build from unrelated upstream Rockbox master without checking the Android/Y1 hosted-port implications.
- Do not change preloader, LK, boot, recovery, MBR/EBR, or secro.
- Do not replace or remove stock launcher.
- Do not introduce HOME/launcher replacement behavior yet.
- Do not use `/proc/tpd_keys_enable`.
- Do not add root/SU commands.
- Do not erase user media or assume SD card layout.
- Do not move to LK/bootloader held-button mapping until V16 playback and stock/Rockbox defaults have been tested.

## Codex Notes For Resume

Start by reading:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_PLAN.md
00_project_docs/PROGRESS.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V15_READABLE_DUALBOOT_BUILD.md
```

Then inspect these source files:

```text
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootLaunchService.java
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootChoiceActivity.java
11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxActivity.java
11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxService.java
11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2Marker.java
11_rockbox_android/rockbox-y1/android/AndroidManifest.xml
```

Current source state is dirty from previous V15 work and local Y2 changes. Do not revert user or previous prototype changes. Build scripts for V15 are the closest template for V16:

```text
00_tools/build_rockbox_y2_v15_readable_dualboot_wsl.sh
00_tools/build_rockbox_y2_v15_readable_dualboot.sh
00_tools/build_y2_rockbox_v15_readable_dualboot.sh
```

V16 scripts now exist:

```text
00_tools/build_rockbox_y2_v16_iclassic_sticky_wsl.sh
00_tools/build_rockbox_y2_v16_iclassic_sticky.sh
00_tools/build_y2_rockbox_v16_iclassic_sticky.sh
```

Build notes for resume:

- The theme dependency is expected at `13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox`.
- The APK build script overlays that `.rockbox` subtree into `rockbox-full.zip` before `make apk`.
- The system image script extracts all APK `lib/armeabi/*.so` libraries into `/system/lib` and refuses to overwrite existing stock libraries.
- If the system package build fails with a `/system/lib` name conflict, inspect whether the stock library name collides with a Rockbox codec name before forcing anything.
