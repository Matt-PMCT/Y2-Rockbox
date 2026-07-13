# Y2 Rockbox System Prototype V15 Readable Dual-Boot Build

Date: 2026-07-14

## Purpose

V15 follows the V14 physical result. V14 launched Rockbox, extracted resources, entered native `main()`, created a readable 480x360 framebuffer path, and reached first framebuffer update. The remaining observed issues were:

- The default theme was too hard to read on the Y2 screen.
- The extraction/loading dialog produced a noisy progress stream before Rockbox displayed.
- Browsing storage appeared to return to stock/launcher flow after USB storage interaction.
- The current launch path auto-started Rockbox after stock Android boot, rather than offering an explicit firmware choice.

## V14 Physical Result

The V14 marker was preserved from the connected Y2:

```text
Progress logs/y2_rockbox_v14_landscape_marker_physical_root.txt
Progress logs/y2_rockbox_v14_landscape_marker_physical_app.txt
```

Important marker lines:

```text
RockboxService:System.loadLibrary rockbox success
RockboxService:extract complete
RockboxService:writing default config path=/storage/sdcard0/.rockbox/config.cfg
RockboxService:native main begin
RockboxFramebuffer:constructed displayMetrics=480x360 densityDpi=160 density=1.0
RockboxFramebuffer:surfaceChanged format=4 surface=480x360 native=480x360 dst=0,0-480,360
RockboxFramebuffer:firstUpdate mode=rect 0,0-480,360 native=480x360 surface=480x360 bitmap=480x360 dst=0,0-480,360
```

Interpretation:

- V14 fixed the V13 orientation/framebuffer mismatch.
- V14 did not record an uncaught Java exception.
- Rockbox paused/stopped later during user/USB interaction, so V15 keeps marker logging but reduces extraction progress spam.
- The live V14 config still used `24-Terminus-Bold`, MacClassic backdrop, black-on-white colors, and a tight viewport.

## V15 Changes

- Changed marker file name to:

```text
y2_rockbox_v15_readable_dualboot_marker.txt
```

- Added `Y2BootChoiceActivity`, launched by `Y2BootLaunchService` after boot.
- Boot choice behavior:
  - Opens a landscape full-screen `Y2 Boot` dialog after the existing 60-second stock boot delay.
  - `Rockbox` launches `RockboxActivity`.
  - `Stock`, cancel, back, or 15-second timeout returns to the stock launcher by finishing the choice activity.
  - Menu, DPAD center, play/pause, or enter choose Rockbox.
- Kept this as an Android-level choice screen. It is not a pre-Android bootloader selector; the stock launcher still boots first because we are only modifying `system.img`, not preloader/lk/boot.
- Changed default Rockbox config for readability:
  - No WPS skin.
  - No backdrop.
  - `32-Terminus-Bold.fnt`.
  - White text on black background.
  - Dark selector bar with white selected text.
  - Top statusbar enabled.
  - Larger list separator.
  - Viewport changed to `8,28,464,324`.
- Suppressed repetitive `RESULT_LIB_LOAD_PROGRESS` marker spam; V15 logs only selected extraction progress points.
- Built with `make fullzip` and packed `rockbox-full.zip` into `libmisc.so` so the 32-point font is included in the shipped resource payload.
- Preserved the V14 480x360 landscape native framebuffer configuration.

## Package

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v15-readable-dualboot.zip
```

SHA-256:

```text
7D471D67A85C5A89AD7758F3DD88804D30AB5D0605D1EF8B5B8FEEAD559CB021
```

Reproducible build scripts:

```text
00_tools/build_rockbox_y2_v15_readable_dualboot_wsl.sh
00_tools/build_rockbox_y2_v15_readable_dualboot.sh
00_tools/build_y2_rockbox_v15_readable_dualboot.sh
```

## Rockbox Artifacts

```text
12_build_outputs/rockbox-android-y2-v15/rockbox-y2-v15-readable-dualboot.apk
12_build_outputs/rockbox-android-y2-v15/rockbox-y2-v15-readable-dualboot.zip
12_build_outputs/rockbox-android-y2-v15/rockbox-y2-v15-readable-dualboot-full.zip
```

Hashes:

```text
0DD977A4DA902F7AA1EC3A5595C9AF99D382940BF448A513B8AD8BD8E33F9499  rockbox-y2-v15-readable-dualboot.apk
358C3A5CD8C7DED3F3260CFC90BE6056F35427F8BCA74D2AD05D9883DFE378F3  rockbox-y2-v15-readable-dualboot.zip
358C3A5CD8C7DED3F3260CFC90BE6056F35427F8BCA74D2AD05D9883DFE378F3  rockbox-y2-v15-readable-dualboot-full.zip
```

## Local Validation

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V15_READABLE_DUALBOOT_VALIDATION.md
```

Validation result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed files vs official: system.img
Changed critical files vs official: none
```

V15 `system.img`:

```text
E4FB90A722D2FEEDED8798D065BC2DEEF209907B9B92826FA196A9973873D78E
```

Sparse compatibility:

```text
has_fill_chunks: false
```

Self-audit checks:

- Dumped `/app/Rockbox.apk` from `system.raw.img` matched the V15 APK.
- Dumped `/lib/librockbox.so` from `system.raw.img` matched the APK `librockbox.so`.
- Dumped `/lib/libmisc.so` from `system.raw.img` matched the APK `libmisc.so`.
- `autoconf-v15.h` confirms `LCD_WIDTH 480` and `LCD_HEIGHT 360`.
- `e2fsck -n -f` passed on the modified raw system image.
- Final flash zip contains the same required firmware files as prior validated packages, with only `system.img` changed.

## Physical Test Expectation

After flashing V15, stock Android should boot normally first. After the boot delay, the `Y2 Boot` choice screen should appear.

Test sequence:

1. Let the choice screen timeout. Expected: returns/stays in stock UI.
2. Reboot, choose `Rockbox`. Expected: readable high-contrast Rockbox UI.
3. Browse to `Music` and watch whether it returns to stock, crashes, or stays in Rockbox.
4. Connect USB storage after the test and preserve:

```text
F:\y2_rockbox_v15_readable_dualboot_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v15_readable_dualboot_marker.txt
```

Important marker lines:

```text
Y2BootChoiceActivity:onCreate
Y2BootChoiceActivity:launchRockbox ...
Y2BootChoiceActivity:chooseStock ...
RockboxService:extract progress ...
RockboxFramebuffer:firstUpdate ...
UNCAUGHT_EXCEPTION ...
```

## Physical Result Captured After Flash

Date captured: 2026-07-14

User result:

- V15 flashed and booted.
- Dual boot choice worked.
- User selected Rockbox and reached a readable Rockbox UI.
- Font/display settings were much easier to use than V14.
- After disconnecting USB storage mode, visible UI returned to stock firmware/launcher.
- User wants Rockbox selection to be sticky for the current boot session: after choosing Rockbox, stock firmware should not become visible again until power-off/restart.
- User expected stock-style categories such as Music, Videos, Audiobooks, and Podcasts. Rockbox instead showed its normal file/database/settings-oriented UI.

Marker files found on the connected device:

```text
F:\y2_rockbox_v15_readable_dualboot_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v15_readable_dualboot_marker.txt
```

Important physical marker lines:

```text
Y2BootReceiver:onReceive action=android.intent.action.BOOT_COMPLETED
Y2BootLaunchService:onStartCommand action=org.rockbox.y2.BOOT_COMPLETED
Y2BootLaunchService:launching Y2BootChoiceActivity
Y2BootChoiceActivity:onCreate
Y2BootChoiceActivity:launchRockbox reason=dialog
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

Interpretation:

- V15 achieved the intended launch/readability target.
- No uncaught Java exception was found in the physical marker.
- The return to stock after USB storage disconnect appears to be Android activity/task lifecycle behavior, not a native Rockbox crash.
- V15 lacks a boot-session "Rockbox selected" state and lacks a remount/disconnect receiver to bring Rockbox back to foreground.
- Rockbox's default Android root menu is not the stock Y2 launcher category UI. A category-style UI would need explicit Rockbox menu/UI work, not just a theme or config tweak.

Screenshots:

- Searched mounted internal storage and SD card for screenshots.
- Checked visible `DCIM`, `Pictures`, and broader non-theme image locations.
- No user screenshots were found.
- Only bundled theme/Rockbox image assets were present.

Follow-up plan:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_PLAN.md
```
