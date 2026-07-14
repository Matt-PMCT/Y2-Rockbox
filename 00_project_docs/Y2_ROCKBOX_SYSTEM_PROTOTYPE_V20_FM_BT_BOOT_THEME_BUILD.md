# Y2 Rockbox System Prototype V20 FM Bluetooth Boot Theme Build

Date: 2026-07-14

Status: built and offline-validated; ready for physical flash test.

## Purpose

V20 is a public-test preparation build based on V19 physical marker findings.

Primary goals:

- Prevent the V19 practical lockout from Boot Settings after Rockbox became the saved default.
- Add an Android-level boot-key screen before applying the saved default.
- Use this default boot mapping:

```text
No Buttons - RockBox
MENU - Y2 Stock
Centre - Boot settings
Left - None
Right - None
Play/Pause - None
```

- Add Rockbox menu entries for Bluetooth Settings, FM Radio Probe, Boot Settings, and Switch To Stock.
- Keep user themes outside the flashed system image and use the normal USB-visible `.rockbox` folder.

## V19 Marker Debrief

Copied physical V19 marker files into:

```text
Progress logs/y2_rockbox_v19_stability_marker_physical_root.txt
Progress logs/y2_rockbox_v19_stability_marker_physical_app.txt
```

The V19 marker showed the user opened Boot Settings first, saved Rockbox as default/selected, then V19 suppressed the chooser on later boot:

```text
Y2BootSettingsActivity:saved default=rockbox selected=rockbox firstChoice=true
Y2BootLaunchService:dispatchBootDefault default=rockbox selected=rockbox firstChoice=true
Y2BootLaunchService:skip chooser, Rockbox already selected
```

V20 changes this by launching `Y2BootKeyCaptureActivity` from the boot launch service before dispatching the default.

## Source Changes

Boot:

- Added `Y2BootKeyCaptureActivity`.
- Added V20 boot action storage in `Y2BootState`.
- Added `BOOT_SETTINGS` and `BOOT_NONE`.
- `Y2BootLaunchService` now calls the boot-key capture activity instead of immediately skipping the chooser or launching Rockbox when a Rockbox/stock default exists.
- `Y2BootSettingsActivity` displays and saves the requested fixed V20 mapping.

Rockbox config/resources:

- Generated config version is now `20`.
- Resource version is now `20`.
- Default generated config no longer forces `iClassic-MOD` or other community theme files.
- Marker logs include `.rockbox/themes`, stock internal `Themes`, and SD `Themes` folder visibility.

External Android entries:

- Added `Y2 Bluetooth Settings`.
- Added `Y2 FM Radio Probe`.
- Added `Y2 Boot Settings`.
- Added `Y2 Switch To Stock`.

FM probe:

- Stock firmware evidence found:
  - `09_vendor_firmware_extracted/system_7zip_extract/build.prop` contains `fmradio.driver.enable=1`.
  - Stock launcher manifest exposes `com.innioasis.y1.fm.FMMainActivity`.
  - Stock launcher manifest exposes `com.innioasis.y1.fm.FmRadioService`.
  - Decompiled stock launcher contains `com.innioasis.y1.fm` classes and MediaTek FM native references.
- V20 now tries `com.innioasis.y1/com.innioasis.y1.fm.FMMainActivity` first, then older MediaTek/Android FM guesses.
- Physical test still needs to prove whether the Y2 unit has the antenna/audio path and whether the stock FM UI actually opens and receives stations.

Bluetooth:

- V20 exposes Android Bluetooth Settings from Rockbox.
- It first tries `Settings.ACTION_BLUETOOTH_SETTINGS`, then direct Settings component fallbacks.
- Physical test still needs pairing/audio confirmation.

Themes:

- Stock Y2 USB storage mode exposes internal storage as `F:\`.
- `F:\.rockbox\themes`, `F:\.rockbox\wps`, `F:\.rockbox\backdrops`, `F:\.rockbox\fonts`, and `F:\.rockbox\icons` were visible from the PC.
- V20 keeps only Rockbox default theme cfgs in the packaged resource zip:

```text
.rockbox/themes/MacClassic.cfg
.rockbox/themes/MacClassic-Dark.cfg
```

- Extra theme hits for `iClassic`, `PodOne`, and `SNAZZ3`: `0`.
- Public theme install method should be drag/drop into the visible `F:\.rockbox` folder while the stock USB storage mode is connected.

## Build Scripts

```text
00_tools/build_rockbox_y2_v20_fm_bt_boot_theme_wsl.sh
00_tools/build_rockbox_y2_v20_fm_bt_boot_theme.sh
00_tools/build_y2_rockbox_v20_fm_bt_boot_theme.sh
```

## Artifacts

Flash package:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v20-fm-bt-boot-theme.zip
SHA-256: A0AC33EBC3B1A53C12625649C9A4AD62ADBF1306F83556ECA54F6DA896A3807D
Size: 357,867,434 bytes
```

Rockbox APK/resource artifacts:

```text
12_build_outputs/rockbox-android-y2-v20/rockbox-y2-v20-fm-bt-boot-theme.apk
SHA-256: 701CAD78DD5CF8EF2B1E010481C6CF08F6215F4901FA0DFF174CC0E9F7C2BC30
Size: 8,106,277 bytes

12_build_outputs/rockbox-android-y2-v20/rockbox-y2-v20-fm-bt-boot-theme-full.zip
SHA-256: 71EA45C0DED5C59C0A8CAFF6AD71E6814CCAC523F0574D83E85640B97E0C1AB4
Size: 5,820,076 bytes
```

Raw build directory:

```text
12_build_outputs/y2-rockbox-system-prototype-v20-fm-bt-boot-theme-fullraw
```

Validation reports:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_FM_BT_BOOT_THEME_VALIDATION.md
12_build_outputs/y2-rockbox-system-prototype-v20-fm-bt-boot-theme-fullraw/validation.json
```

System hashes:

```text
system.raw.img SHA-256: 2388BA582FCB05FC3992DC1D3E7CD1EDFBE0F0A34F000218C561EF2203512FDD
system.img SHA-256:     39B3E57F8F8F02359262CC032395D0AC5D5EF02C9E53FA0F40801DD3E0F209B6
```

## Offline Validation

Passed:

- Rockbox Android build completed.
- Flash package generated successfully.
- Firmware validator reports valid Y2 package shape.
- `e2fsck -n -f` completed all five passes for `system.raw.img`.
- Sparse `system.img` has `has_fill_chunks: false`.
- Dumped `/app/Rockbox.apk` matches the V20 APK.
- Dumped 42 injected `/system/lib/*.so` files match the APK libraries.
- Resource zip contains only `MacClassic` and `MacClassic-Dark` theme cfgs.

Validation boundary:

- The validator's copied markdown report did not perform the same official-stock diff comparison shown in the V19 report; treat this as package-shape validation plus explicit APK/lib/sparse checks.

Build warning:

- The APK build emitted existing fullzip/theme packaging warnings about `icons/` directory copies and `24-Terminus-Bold.bdf`. These warnings also appeared in prior builds and did not stop the APK build or validation.

## Physical Test Checklist

After flashing V20:

1. Boot with no button held and confirm Rockbox starts.
2. Reboot and hold MENU during the V20 boot-key screen; confirm stock Y2 remains active.
3. Reboot and hold Centre during the V20 boot-key screen; confirm Boot Settings opens.
4. Confirm Boot Settings displays the requested V20 mapping.
5. Press Save & Exit, reboot, and confirm Centre can still reopen Boot Settings.
6. In Rockbox, open `Y2 Bluetooth Settings`; pair and play audio through a Bluetooth device.
7. In Rockbox, open `Y2 FM Radio Probe`; record whether the stock FM UI opens and whether reception works.
8. In stock USB storage mode, confirm the PC can see `F:\.rockbox\themes`.
9. Copy a test theme into the correct `F:\.rockbox` subfolders.
10. Reboot Rockbox and confirm the copied theme appears in `Settings -> Theme Settings -> Browse Themes`.
11. Preserve V20 marker files:

```text
F:\y2_rockbox_v20_fm_bt_boot_theme_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v20_fm_bt_boot_theme_marker.txt
```

## Known Limitations

- V20 boot-key capture is Android-level after `BOOT_COMPLETED`, not a true bootloader-level held-button hook.
- The Boot Settings screen saves the requested default mapping as a fixed mapping. Per-button editing can be added after this default behavior is physically proven.
