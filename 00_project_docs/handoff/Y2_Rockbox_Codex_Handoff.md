# Innioasis Y2 Rockbox Port — Codex Handoff

## Project Goal

Port Rockbox to the Innioasis Y2 safely.

Primary goal:
- Run Rockbox on the Innioasis Y2.
- Prefer an Android-hosted Rockbox app / launcher-replacement approach.
- Preserve stock firmware wherever possible.
- Avoid risky flashing or partition writes until a proven recovery/dump path exists.

Secondary goals:
- Keep stock firmware available, ideally through launcher switching or dual boot.
- Later implement a custom lock mode where the power button enters a locked state and unlock requires a full-circle scroll-wheel gesture.

## Current Status - 2026-07-14 V18 Physical Test / V19 Planning

V18 has been built, offline-validated, flashed, and physically tested. V19 is planning only; do not build it yet.

Artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v18-database-boot.zip`
- Flash package SHA-256: `A45AC2BD9EF6C359BF54751F1B44D743C7DBE212DA9A2A197C3D83C64DAC5D7F`
- APK: `12_build_outputs/rockbox-android-y2-v18/rockbox-y2-v18-database-boot.apk`
- APK SHA-256: `fbeee6c00e4871261bc5199897c5b154c4143c2b928d9f25a0a0c5f3debdd2f8`
- Build notes: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_DATABASE_BOOT_BUILD.md`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_DATABASE_BOOT_VALIDATION.md`

What V18 changes:

- Marker: `y2_rockbox_v18_database_boot_marker.txt`
- Boot chooser no longer returns on normal reboot once Rockbox or Stock has been selected.
- Choosing Rockbox or Stock persists that UI as the boot default.
- V17 selected state migrates into default state where possible.
- Boot dispatch delay is about 2 seconds.
- Boot Settings only offers Rockbox default or Stock default.
- Generated config is V18, Database-first, and Shortcuts-visible.
- Generated shortcuts include PictureFlow, SD/Internal Music, playlist menu entries, and Shuffle when no user shortcuts file exists.
- Default theme is `iClassic-MOD` from `iClassic_Square_Reworked_360p`; original iClassic remains packaged as fallback.
- Marker diagnostics log storage, database files, PictureFlow files, and theme files before native startup.

Physical V18 result:

- Boot behavior works now: remembered/default Rockbox boot suppresses the repeated chooser.
- Startup shows `Database is not ready, update now?`; this is standard Rockbox behavior when Database is entered before the database is ready, but V18 triggers it too often because it starts in Database.
- PictureFlow works after external album art is provided.
- Some album art remains malformed/corrupt in the user's library and is a library cleanup task.
- `iClassic-MOD` fixed the skewed Now Playing album art.
- Database can pause/fail and force a reboot on first start, but later works after declining initialization and going through PictureFlow.
- Database album sorting shows current Now Playing art on the right rather than highlighted-album art.
- Now Playing from the main menu, then Back, returns to the root of Database.
- PictureFlow currently lives under Shortcuts; user would prefer it under Database if practical.
- Center-click wake works but still takes several seconds.

V18 physical marker files copied into repo:

- `Progress logs/y2_rockbox_v18_database_boot_marker_physical_root.txt`
- `Progress logs/y2_rockbox_v18_database_boot_marker_physical_app.txt`

Marker debrief:

- V18 persisted `default=rockbox selected=rockbox` and later skipped the chooser correctly.
- V18 config, shortcuts, PictureFlow, `iClassic-MOD`, and original iClassic assets are present.
- Database initially had no `database_idx.tcd` while `database_tmp.tcd` existed and grew.
- Later marker lines show `database_idx.tcd` and most database files present, with `database_tmp.tcd` reduced to 12 bytes.
- Repeated `MEDIA_MOUNTED` / `UMS_DISCONNECTED` / `REASSERT_ROCKBOX` launch events and repeated resource extraction are visible and should be reduced in V19.

V19 plan:

- Main plan: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V18_PHYSICAL_FINDINGS_AND_V19_PLAN.md`
- Use a Shortcuts-first stable root layout instead of auto-entering Database at boot.
- Debounce duplicate Android reassert launches.
- Skip full resource extraction when resources are already current.
- Keep `iClassic-MOD` default.
- Keep PictureFlow in Shortcuts for V19; a true Database menu item probably needs a later Rockbox menu/source patch.
- Add wake timing markers before lower-level wake/input changes.

Validation result:

- Rockbox Android build completed.
- Flash package generated successfully.
- `e2fsck -n -f` passed.
- Sparse `system.img` has no fill chunks.
- Firmware validator reports valid Y2 package shape.
- Injected APK and all injected `/system/lib/*.so` dumps match source hashes.
- Direct comparison against the proven no-fill base package shows preloader, MBR/EBR, LK, boot, recovery, secro, logo, cache, and userdata unchanged; only `system.img` is intentionally modified.

Important boundary:

- V18 is still Android-level boot management. It suppresses the Y2 boot chooser during normal remembered/default boot, but it does not implement a true held-button-at-power-on chooser. That requires later boot/input-layer work.

Next step:

- Review the V19 plan.
- Do not start a V19 build until explicitly requested.

## Previous Status - 2026-07-14 V16

V15 physical test succeeded enough to move forward:

- V15 flashed and booted into Rockbox.
- Android-level dual boot choice worked.
- Readability improved.
- V15 marker files confirmed native Rockbox reached first framebuffer update with no uncaught Java exception.
- USB storage disconnect returned the visible UI to stock, so V16 adds a sticky Rockbox session and storage remount relaunch path.

V16 has been built and validated offline as the `iClassic sticky` prototype:

- Marker: `y2_rockbox_v16_iclassic_sticky_marker.txt`
- Default theme: downloaded `iClassic_v1.2_360p` from `y1-community/themes`
- Local theme path: `13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox`
- Theme source commit: `b026e4e55889800bd742dbae85f298698ab702f1`
- Boot chooser: Rockbox, Stock, Boot Settings
- Boot defaults: ask every boot, Rockbox by default, stock by default
- Storage behavior: if Rockbox was selected this boot, remount/scanner events re-launch Rockbox
- Playback fix: V16 system package installs all APK `lib/armeabi/*.so` codec libraries into `/system/lib`, not only `librockbox.so` and `libmisc.so`

V16 artifacts:

- Flash package: `12_build_outputs/y2-rockbox-system-prototype-rom-v16-iclassic-sticky.zip`
- Flash package SHA-256: `C50F76A84C2A886AA061665A6290810BFCFFBA5F48D6BA4C307A943CEC5DBD46`
- APK: `12_build_outputs/rockbox-android-y2-v16/rockbox-y2-v16-iclassic-sticky.apk`
- APK SHA-256: `F0A2B2A253B538E5D02CDA4FBB2CEAA591FCEA17A1AD228CA7083E1E2B1838E8`
- Validation report: `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_ICLASSIC_STICKY_VALIDATION.md`

Validation result:

- Valid Y2 package shape: true
- Changed files vs official: `system.img`
- Changed critical files vs official: none
- Sparse `has_fill_chunks`: false
- `e2fsck -n -f`: passed
- Dumped Rockbox APK and all 43 Rockbox `/system/lib/*.so` files matched source hashes

Important V16 boundary:

- This is still Android-level boot management. It does not yet implement true pre-Android held-button boot mapping.
- The later requested center-button boot settings and MENU-to-stock mapping likely require `lk`/boot image or earlier stock-input integration after playback and default boot behavior are stable.

Resume docs:

- `00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_PLAN.md`
- `00_project_docs/PROGRESS.md`
- V16 scripts:
  - `00_tools/build_rockbox_y2_v16_iclassic_sticky_wsl.sh`
  - `00_tools/build_rockbox_y2_v16_iclassic_sticky.sh`
  - `00_tools/build_y2_rockbox_v16_iclassic_sticky.sh`

## Absolute Safety Rules

Do **not** do any of the following without explicit user approval and a verified backup/recovery path:

- Do not flash the device.
- Do not erase partitions.
- Do not format partitions.
- Do not unlock the bootloader.
- Do not write to the Y2 eMMC.
- Do not run Y1 installers, Y1 updaters, or Y1 ROMs on the Y2.
- Do not write to `/proc/tpd_keys_enable` on the real device yet.
- Do not assume Y1 firmware packages are compatible with Y2.

Current safe strategy:
- Analyse offline firmware files.
- Analyse decompiled APKs.
- Use MTKClient read-only only.
- Treat the official Innioasis Y2 updater as recovery-only, because it formats/updates once started.
- Do not modify the real device until recovery/dumping is proven.

## Known Device Facts

```text
Device: Innioasis Y2
User firmware/system version: 3.1.7
Android base: Android 4.4.2 / SDK 19
Platform/SoC: MediaTek MT6582
Board/platform name: eastaeon82_wet_kk
Product/model/device strings: Y2
```

USB observations:

```text
Powered-on normal USB mode:
- Presents as Linux USB mass-storage gadget.
- Internal storage and microSD are exposed.
- No normal ADB detected so far.
- No Developer Options / ADB option found in stock UI so far.
```

Preloader/BROM observations:

```text
Powered-off preloader:
- VID_0E8D&PID_2000

BROM mode:
- Reached by holding Volume Up + Volume Down while plugging in USB.
- MTKClient can handshake when using the official Y2 preloader for DRAM init.

Partition table:
- The Y2 uses old MBR/EBR partition layout, not GPT.
```

## Official Firmware Package

Known local source path:

```text
C:\Users\<user>\Downloads\Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601
```

Important files:

```text
MT6582_Android_scatter.txt
preloader_eastaeon82_wet_kk.bin
MBR
EBR1
EBR2
boot.img
recovery.img
system.img
userdata.img
cache.img
lk.bin
logo.bin
secro.img
```

Important image facts:

```text
system.img, userdata.img, and cache.img are Android sparse images.
system.img was converted to a raw ext filesystem image.
system_raw.img was extracted with 7-Zip.
```

## Project Folder

Root project folder:

```text
C:\Users\<user>\OneDrive\Documents\Github\Y2 RockBox
```

Recommended folder structure:

```text
Y2 RockBox/
  00_project_docs/
    Y2_Rockbox_Codex_Handoff.md
    inventory/
    handoff/

  00_tools/
    jadx-1.5.5/

  04_theme_analysis/
    y2_jadx_decompile_MyLauncher_log.txt
    y2_jadx_important_files_clean.txt
    y2_jadx_source_search_clean.txt
    y2_key_source_files_combined.txt
    y2_key_source_focused_hits.txt
    y2_key_handling_code_sections.txt
    y2_base_key_dispatch_search.txt
    y2_player_control_and_lock_dependency_code.txt

  08_vendor_firmware_raw/
    official firmware package copies, original images, hashes

  09_vendor_firmware_extracted/
    system_raw.img
    system_7zip_extract/
      build.prop
      priv-app/MyLauncher.apk
      usr/keylayout/
      usr/keychars/
      lib/libipod.so
      bin/ipod
    MyLauncher_jadx_decompiled_YYYYMMDD_HHMMSS/

  10_device_dumps/
    future read-only dumps from the real Y2

  11_rockbox_android/
    future Rockbox source / Android app work

  12_build_outputs/
    future APKs, logs, build artifacts

  13_patches/
    future keymap patches, manifest changes, diffs

  Progress logs/
    older human-readable progress notes
```

## Current Extraction / Decompile Status

Completed:
- Official Y2 firmware package obtained.
- Scatter file inspected.
- Sparse `system.img` converted to raw ext image.
- `system_raw.img` extracted with 7-Zip.
- `MyLauncher.apk` extracted from `/system/priv-app`.
- `MyLauncher.apk` decompiled with JADX CLI 1.5.5.
- Decompiled source output created successfully.

Known decompile folder:

```text
C:\Users\<user>\OneDrive\Documents\Github\Y2 RockBox\09_vendor_firmware_extracted\MyLauncher_jadx_decompiled_20260711_195253
```

JADX reported 8 decompile errors, but the important source files were still produced and readable.

## Important Decompiled Files

Key stock app files:

```text
sources/com/innioasis/y1/activity/MainActivity.java
sources/com/innioasis/y1/activity/SplashActivity.java
sources/com/innioasis/y1/music/service/PlayerService.java
sources/com/innioasis/y1/receiver/BootCompletedReceiver.java
sources/com/innioasis/y1/receiver/SDReceiver.java
sources/com/innioasis/y1/service/DatabaseRefreshService.java
sources/com/innioasis/y1/settings/screenOffKey/ScreenOffKeySwitchActivity.java
sources/com/innioasis/y1/ui/receiver/PlayControllerReceiver.java
sources/com/innioasis/y1/ui/base/BaseActivity.java
sources/com/innioasis/y1/Y1Application.java
sources/C/c.java
sources/a0/c.java
sources/B/f.java
sources/C0/d.java
sources/F/o.java
```

Important observation:

```text
The APK comes from Y2 firmware, but most app code still uses the namespace com.innioasis.y1.
This strongly suggests the Y2 firmware/app stack is derived from the Y1 app stack.
```

## Confirmed Button / Key Map

Main key handler:

```text
sources/com/innioasis/y1/ui/base/BaseActivity.java
```

Relevant method:

```text
dispatchKeyEvent(KeyEvent event)
```

Confirmed stock Y2 Android key map:

```text
19 = wheel/up movement                 -> antiClockwise()
20 = wheel/down movement               -> clockwise()
21 = left                              -> previous / LEFT direction
22 = right                             -> next / RIGHT direction
4  = back                              -> TOP / back-style direction
85 = play/pause                        -> BOTTOM direction
66 = centre / OK                       -> confirm()
24 = volume up                         -> passed through to Android
25 = volume down                       -> passed through to Android
```

Stock app consumed key list:

```text
sources/B/f.java
```

Code:

```java
public static final List f11a = t.p(19, 20, 21, 22, 4, 85, 66);
```

Meaning:

```text
Stock launcher consumes:
19, 20, 21, 22, 4, 85, 66

Volume keys are not consumed by this list:
24, 25

Volume keys are passed through to Android.
```

Direction enum:

```text
sources/C0/d.java
```

Values:

```text
LEFT
RIGHT
BOTTOM
TOP
LLEFT
LRIGHT
LBOTTOM
LTOP
```

## Media Button / Player Control Findings

Media button receiver:

```text
sources/com/innioasis/y1/ui/receiver/PlayControllerReceiver.java
```

It receives:

```java
android.intent.extra.KEY_EVENT
```

It reads:

```java
keyEvent.getAction()
keyEvent.getKeyCode()
```

Known media-button mappings:

```text
21 or 88 = previous / left
22 or 87 = next / right
85 or 79 = play/pause
```

Player controller:

```text
sources/C/c.java
```

Important methods:

```text
C.c.h() = next track / next FM frequency
C.c.i() = previous track / previous FM frequency
C.c.o() = play/pause
C.c.k() = long-press right action, likely seek/fast-forward
C.c.l() = long-press left action, likely seek/rewind
C.c.m() = release/end long-press action
```

For music/audiobook mode:

```text
C.c.o() -> PlayerService.s()
C.c.h() -> PlayerService.o()
C.c.i() -> PlayerService.u()
```

Interpretation for Rockbox:

```text
The Y2 stock app uses normal Android KeyEvent keycodes for control.
Rockbox Android should not need a strange proprietary input layer for basic buttons.
The Rockbox Android keymap should target the confirmed Y2 keycodes.
```

## Lock / Screen-Off Findings

Settings screen:

```text
sources/com/innioasis/y1/settings/screenOffKey/ScreenOffKeySwitchActivity.java
```

Options:

```text
0 = Media Mode
1 = Full Lock
```

User-facing strings found:

```text
Media Mode:
Allowed Ops: PLAY/STOP, PREV, NEXT.
Disabled Ops: MENU, OK.

Full Lock:
After screen off, all disabled except POWER.
```

Save logic:

```java
a0.c.H(getMark() == 1)
```

Lock settings / kernel control file:

```text
sources/a0/c.java
```

Relevant method:

```java
public static void H(boolean z2) throws IOException {
    AbstractC0058a.L(new File("/proc/tpd_keys_enable"), z2 ? "0" : "1");
    editor.putBoolean("com_innioasis_y1_key_lock", z2);
    editor.commit();
}
```

Meaning:

```text
Full Lock true  -> writes "0" to /proc/tpd_keys_enable
Full Lock false -> writes "1" to /proc/tpd_keys_enable
```

Preference key:

```text
com_innioasis_y1_key_lock
```

Safety note:

```text
Treat /proc/tpd_keys_enable as read-only for now.
Do not experiment with it on the real Y2 until recovery is proven.
For custom Rockbox lock behaviour, implement app-level lock handling first.
```

## Storage Findings

Storage helper:

```text
sources/F/o.java
```

Detected storage roots:

```text
/storage/sdcard0 = internal storage
/storage/sdcard1 = microSD card
```

Likely Rockbox browser roots:

```text
/storage/sdcard0
/storage/sdcard0/Music
/storage/sdcard1
/storage/sdcard1/Music
```

## Current Port Interpretation

Best current path:

```text
Android-hosted Rockbox app / launcher replacement.
```

Not recommended at this stage:

```text
Bare-metal firmware replacement.
Kernel replacement.
Bootloader replacement.
Full ROM flash.
```

Reasoning:

- Y2 stock firmware is Android-based.
- Stock launcher is an Android APK.
- Stock button handling uses normal Android `KeyEvent` keycodes.
- Storage uses normal Android/Linux mount paths.
- Y1 Rockbox was Android-hosted, making the Y1 Rockbox Android work the likely starting point.

## Current Prototype Status As Of 2026-07-14

Latest physically tested prototype:

```text
V15 readable dual-boot
```

V15 package:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v15-readable-dualboot.zip
```

V15 physical result:

- User flashed V15 successfully.
- Device booted into Rockbox.
- Android-level dual boot choice worked.
- Rockbox display/font readability was much improved.
- After disconnecting USB storage mode, visible UI returned to stock firmware/launcher.
- User wants Rockbox to remain the only visible firmware after Rockbox is selected, until power-off/restart.

V15 marker files found on internal storage:

```text
F:\y2_rockbox_v15_readable_dualboot_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v15_readable_dualboot_marker.txt
```

Important marker interpretation:

- `BOOT_COMPLETED` path worked.
- `Y2BootChoiceActivity` launched after about 60 seconds.
- User selected Rockbox from the dialog.
- `System.loadLibrary rockbox success`.
- `extract complete`.
- `native main begin`.
- `RockboxFramebuffer:firstUpdate mode=full native=480x360 surface=480x360 bitmap=480x360 dst=0,0-480,360`.
- Later `RockboxActivity:onPause` and `RockboxActivity:onStop` were logged.
- No uncaught Java exception was found.

Screenshots:

- Searched mounted internal storage and SD card (`F:\` and `G:\`) for screenshots.
- No user screenshots were found in visible storage.
- Bundled stock/Rockbox theme assets are present and should not be mistaken for screenshots.

Dedicated V16 planning document:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_PLAN.md
```

Read that document before starting V16 work.

Immediate V16 direction:

- Do not build V16 until the user asks.
- Shorten boot choice delay from 60 seconds to about 5 seconds.
- Add boot-session state so choosing Rockbox means "keep Rockbox visible this boot".
- Add USB/storage broadcast logging and relaunch/reforeground Rockbox after storage remount/disconnect.
- Wrap Rockbox in the requested iClassic 360p theme while keeping V15 high-contrast config as a fallback if the theme fails on-device.
- Improve Rockbox startup/browser usefulness, but do not promise stock-style Music/Videos/Audiobooks/Podcasts categories unless explicitly implementing custom Rockbox UI/menu changes.

Downloaded V16 theme reference:

```text
Source URL: https://github.com/y1-community/themes/tree/main/iClassic_v1.2_360p/.rockbox
Local checkout: 13_external_tools/y1-community-themes
Theme path: 13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox
Source commit: b026e4e55889800bd742dbae85f298698ab702f1
Theme config: .rockbox/themes/iClassic.cfg
```

V16 theme packaging note:

- Include the complete iClassic `.rockbox` subtree in the Rockbox resource zip/libmisc payload, not as a post-boot manual copy.
- Set first-launch config to use `/.rockbox/themes/iClassic.cfg` behavior: `iClassic.wps`, `iClassic.sbs`, `iClassic_bd.bmp`, Pragmatica font, Barebones iconset.
- Preserve theme attribution. The theme header says CC-BY-SA 3.0 and requests: `Modified/Derived from iClassic theme for iPod Video (CC-BY-SA 3.0) by Humberto Santana`.

## Development Roadmap

### Phase 0 — Safety and Preservation

Goal:
- Preserve recovery options before any device writes.

Tasks:
- Keep official Y2 firmware untouched.
- Hash important firmware files.
- Document scatter layout.
- Avoid flashing.
- Avoid Y1 installers.
- Use MTKClient read-only only.
- Create future actual-device dumps under `10_device_dumps`.

Exit criteria:
- Known good official firmware package.
- Known good documentation.
- Known dump/recovery strategy.

### Phase 1 — Compare with Y1 Rockbox Android

Goal:
- Understand the Y1 Rockbox Android implementation and compare it to the confirmed Y2 app stack.

Tasks:
- Bring Rockbox/Y1 source into `11_rockbox_android`.
- Locate Android target files.
- Locate Y1 Android keymap.
- Locate APK manifest.
- Locate launcher/home intent setup.
- Locate storage browser defaults.
- Locate any system-app/signature assumptions.

Y2 key map to target:

```text
KEYCODE_DPAD_UP             19 -> wheel/up/antiClockwise
KEYCODE_DPAD_DOWN           20 -> wheel/down/clockwise
KEYCODE_DPAD_LEFT           21 -> left/previous
KEYCODE_DPAD_RIGHT          22 -> right/next
KEYCODE_BACK                 4 -> back
KEYCODE_MEDIA_PLAY_PAUSE    85 -> play/pause
KEYCODE_ENTER               66 -> centre/OK
KEYCODE_VOLUME_UP           24 -> volume up
KEYCODE_VOLUME_DOWN         25 -> volume down
```

Exit criteria:
- Exact Rockbox source files to patch are known.
- Y2 keymap patch is drafted.

### Phase 2 — Build Minimal Safe Test APK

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

Current blocker:

```text
Normal ADB install path is not available yet.
Need a safe APK install method.
```

Exit criteria:
- APK builds.
- Safe install path is understood.

### Phase 3 — Adapt Rockbox Android

Goal:
- Adapt Y1 Rockbox Android app to Y2.

Tasks:
- Patch keymap.
- Patch storage roots.
- Patch display/screen assumptions if needed.
- Confirm audio output.
- Confirm screen-off behaviour.
- Confirm package/signing strategy.
- Avoid launcher replacement until safe install/recovery is understood.

Exit criteria:
- Rockbox starts.
- Buttons map correctly.
- File browser can access internal and microSD storage.
- Audio plays.

### Phase 4 — Launcher / Stock Switching

Goal:
- Allow safe switching between stock UI and Rockbox.

Tasks:
- Study HOME/LAUNCHER intent behaviour.
- Study Y1 Rockbox stock-switch method.
- Avoid replacing stock launcher until recovery is proven.
- Prefer safe launcher selection or explicit intents first.

Exit criteria:
- Safe stock-to-Rockbox and Rockbox-to-stock path is documented.
- No irreversible system replacement.

### Phase 5 — Custom Lock Behaviour

Goal:
- Implement desired lock behaviour.

Concept:
- Power button enters locked state.
- Wheel full-circle gesture unlocks.
- Accidental button presses ignored while locked.

Preferred implementation order:
1. Implement inside Rockbox app-level key handling.
2. Test without touching `/proc/tpd_keys_enable`.
3. Only later consider deeper integration with stock/kernel lock behaviour.

Exit criteria:
- Lock works in Rockbox without risk of device input lockout.

## Open Questions

- How can APKs be installed without normal ADB?
- Does stock firmware allow APK install from storage?
- Does stock firmware allow launcher selection?
- Is there a hidden installer/factory menu?
- Can actual device partitions be dumped safely with MTKClient?
- Does recovery mode allow sideload/update?
- How close is the Y1 Rockbox Android source to the Y2 firmware environment?
- Does the Y2 require Rockbox to be installed as a privileged/system app for full key capture?
- Does the Y2 audio stack behave normally for third-party Android apps?

## What Codex Should Do First

Codex should start with source comparison, not device modification.

First tasks for Codex:

1. Inspect/import the Y1 Rockbox Android source into:

```text
C:\Users\<user>\OneDrive\Documents\Github\Y2 RockBox\11_rockbox_android
```

2. Locate the Android Rockbox keymap.

3. Compare against the Y2 key map:

```text
19 up/wheel anticlockwise
20 down/wheel clockwise
21 left/previous
22 right/next
4 back
85 play/pause
66 OK/centre
24 volume up
25 volume down
```

4. Identify the minimal patch set needed for a Y2 Android Rockbox build.

5. Do not produce flashing instructions.

6. Do not write to device partitions.

7. Do not use Y1 firmware packages.

8. Prefer a harmless APK/keylogger build before modifying Rockbox.

## One-Line Summary for Codex

This project is a safety-first Android-hosted Rockbox port for the Innioasis Y2, based on Y1 Rockbox Android work, targeting Android 4.4.2 / MT6582 with confirmed stock keycodes `19,20,21,22,4,85,66,24,25` and storage roots `/storage/sdcard0` and `/storage/sdcard1`.
