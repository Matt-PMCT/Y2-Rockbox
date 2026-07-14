# Y2 Rockbox System Prototype V20 FM Bluetooth Boot Theme Plan

Date: 2026-07-14

Status: implementation started after V19 physical marker review.

## V19 Marker Files Preserved

Copied from connected Y2 storage:

```text
Progress logs/y2_rockbox_v19_stability_marker_physical_root.txt
Progress logs/y2_rockbox_v19_stability_marker_physical_app.txt
```

Source files on Y2:

```text
F:\y2_rockbox_v19_stability_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v19_stability_marker.txt
```

The two visible marker files were both `19425` bytes at capture time.

## V19 Physical Findings

Important marker sequence:

```text
Y2BootChoiceActivity:openBootSettings reason=dialog
Y2BootSettingsActivity:onCreate default=ask selected=unset firstChoice=false
Y2BootSettingsActivity:saved default=rockbox selected=rockbox firstChoice=true
...
Y2BootLaunchService:dispatchBootDefault default=rockbox selected=rockbox firstChoice=true
Y2BootLaunchService:skip chooser, Rockbox already selected
Y2BootLaunchService:skip launch reason=already-selected duplicate deltaMs=4793
...
Y2BootLaunchService:launchRockbox reason=storage-reassert
RockboxActivity:onCreate start default=rockbox selected=rockbox firstChoice=true
```

Interpretation:

- The user opened Boot Settings on first boot.
- Pressing `Save & Exit` saved Rockbox as both default and selected firmware.
- After reboot, V19 suppressed the chooser because Rockbox was already selected/defaulted.
- This created a practical lockout from Boot Settings if Rockbox did not visibly return.
- V20 must not rely on the suppressed chooser as the only way to reach Boot Settings.

## USB Theme Folder Finding

Stock Y2 USB storage mode exposed internal storage as `F:\` and microSD as `G:\`.

Internal storage exposed:

```text
F:\.rockbox
F:\.rockbox\themes
F:\.rockbox\wps
F:\.rockbox\backdrops
F:\.rockbox\fonts
F:\.rockbox\icons
```

Visible Rockbox theme config files:

```text
F:\.rockbox\themes\MacClassic.cfg
F:\.rockbox\themes\MacClassic-Dark.cfg
F:\.rockbox\themes\iClassic.cfg
F:\.rockbox\themes\iClassic-MOD.cfg
```

Stock/Y2 theme folders also exist:

```text
F:\Themes\HoloBubble
F:\Themes\Unseen
F:\Themes\Melody Munchkin
F:\Themes\HoloFacet
F:\Themes\Classic

G:\Themes\iPod-ish
G:\Themes\Naruto Uzumaki
```

Conclusion:

- Use `F:\.rockbox` as the user-facing Rockbox theme install path.
- Users can drag/drop Rockbox theme files into the normal `.rockbox` subfolders over USB storage.
- V20 should avoid embedding extra community themes in the firmware package.
- V20 should keep only default/baseline Rockbox themes in the package, then preserve user-added files on normal boot.

## V20 Goals

1. Add Android-level startup key capture before applying boot defaults.
2. Add the requested default boot mapping:

```text
No Buttons - RockBox
MENU - Y2 Stock
Centre - Boot settings
Left - None
Right - None
Play/Pause - None
```

3. Add Rockbox-accessible Android entries for:
   - Y2 Bluetooth Settings
   - Y2 FM Radio Probe
   - Y2 Boot Settings
   - Y2 Switch To Stock
4. Confirm via marker logs whether Bluetooth Settings resolves and launches.
5. Confirm via marker logs whether an FM app package resolves and launches.
6. Log `.rockbox/themes`, stock internal `Themes`, and SD `Themes` directory visibility.
7. Keep V19 stability work: root startup, debounce, resource cache, and no database prompt at boot.

## Boot Design Boundary

V20 startup key capture is Android-level, not bootloader-level.

That means:

- It starts after Android sends `BOOT_COMPLETED`.
- It can catch hardware key events only once the activity is running.
- It is still the safest next test before touching `lk.bin`, kernel input handling, boot image init, or stock launcher internals.

If V20 proves the UX and mappings, a later build can investigate earlier bootloader/init-level held-button detection.

## V20 Physical Test Checklist

1. Flash V20.
2. On first Android boot, hold no button and confirm Rockbox starts.
3. Reboot and hold MENU during the V20 boot-key screen; confirm stock Y2 remains active.
4. Reboot and hold Centre during the V20 boot-key screen; confirm Boot Settings opens.
5. In Boot Settings, confirm the displayed mapping is:
   - No Buttons - RockBox
   - MENU - Y2 Stock
   - Centre - Boot settings
   - Left - None
   - Right - None
   - Play/Pause - None
6. In Rockbox, find Android/system app entries and open `Y2 Bluetooth Settings`.
7. Pair/test a Bluetooth audio device if available.
8. Open `Y2 FM Radio Probe` and record whether a stock FM UI launches.
9. Enter stock USB storage mode and confirm PC can see `F:\.rockbox\themes`.
10. Copy a test Rockbox theme into the correct `.rockbox` folders.
11. Reboot Rockbox and confirm the copied theme is still present and visible in `Settings -> Theme Settings -> Browse Themes`.
12. Preserve V20 marker files:

```text
F:\y2_rockbox_v20_fm_bt_boot_theme_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v20_fm_bt_boot_theme_marker.txt
```

## Known Risk

The V20 Boot Settings screen initially saves the requested default mapping as a fixed mapping. Per-button editing can be added after the default behavior is physically proven.
