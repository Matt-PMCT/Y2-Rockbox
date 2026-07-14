# Y2 Rockbox System Prototype V23 Boot Authority Validation

Date: 2026-07-14

Status: offline validation passed. Device behavior still needs physical flash testing.

## Package Shape

Command:

```text
python 00_tools/y2_firmware_validator.py 12_build_outputs/y2-rockbox-system-prototype-rom-v23-boot-authority.zip --out-md 12_build_outputs/y2-rockbox-system-prototype-v23-boot-authority-validation.md --out-json 12_build_outputs/y2-rockbox-system-prototype-v23-boot-authority-validation.json
```

Result:

```text
Valid Y2 package shape: True
```

## Resource Payload

Checked `12_build_outputs/rockbox-android-y2-v23/rockbox-y2-v23-boot-authority-full.zip`.

Required files found:

```text
.rockbox/themes/MacClassic.cfg
.rockbox/themes/MacClassic-Dark.cfg
.rockbox/wps/MacClassic.wps
.rockbox/backdrops/MacClassic480.bmp
.rockbox/themes/iClassic-MOD.cfg
.rockbox/wps/iClassic-MOD.wps
.rockbox/themes/iClassic.cfg
.rockbox/wps/iClassic.wps
.rockbox/themes/PodOne.cfg
.rockbox/wps/PodOne.wps
.rockbox/themes/SNAZZ3.cfg
.rockbox/wps/SNAZZ3.wps
.rockbox/rocks/demos/pictureflow.rock
```

## APK And Native Libraries

Injected APK hash matched the source V23 APK:

```text
12F31F2AB3C2A29DDED98FB6DD3A6ED4304232B72A4CDA4E57222F524CD40230  rockbox-y2-v23-boot-authority.apk
12F31F2AB3C2A29DDED98FB6DD3A6ED4304232B72A4CDA4E57222F524CD40230  Rockbox.dump.apk
```

Native libraries:

```text
checked_libs=42
mismatches=
```

All dumped `/system/lib/*.so` files matched the APK-extracted source libraries.

## Filesystem And Sparse Image

`e2fsck` completed all five passes.

Sparse rewrite analysis:

```text
has_fill_chunks: false
fill_patterns_block_totals: {}
```

## Source String Checks

Confirmed source contains the V23 marker/config strings and boot-authority markers:

```text
y2_rockbox_v23_boot_authority_marker.txt
BUILD_VERSION = "23"
Y2_CONFIG_VERSION = "23"
BOOT_DEFAULT
quiet-android-level-capture
SystemControl
requestReboot
Long.MAX_VALUE
```

## Physical Flash Test Checklist

Film each boot path from power-on/reboot through final visible state.

1. First boot, no button:
   - No visible Y2 countdown/help screen should appear.
   - Rockbox should launch by default.
   - Rockbox should land at root/Shortcuts.
   - No automatic database prompt should appear.
2. Reboot and hold MENU:
   - Stock firmware should remain visible.
   - Rockbox should not foreground itself afterward.
   - Leave it for at least two minutes and watch for reassert.
3. Reboot and hold Center:
   - Boot Settings should open.
   - Confirm rows show No button, MENU, Center, Left, Right, and Play/Pause.
   - Confirm options are Rockbox, Stock, Boot Settings, and Default.
4. Boot Settings save/reboot:
   - Change one non-default mapping.
   - Press `Save & Exit`.
   - Device should request/reach reboot.
   - After reboot, the saved mapping should control the route.
5. Back prompt:
   - Open Boot Settings again.
   - Change a value.
   - Press Back.
   - Confirm prompt offers `Save & Exit` and `Cancel`.
   - `Cancel` should return to Boot Settings without launching Rockbox.
6. Default mapping:
   - With no-button set to Rockbox, Left/Right/Play should behave like Rockbox.
   - If no-button is later set to Stock, Left/Right/Play should behave like Stock.
7. Rockbox reassert:
   - On a Rockbox-selected route, trigger USB/storage/media interruptions if practical.
   - Rockbox should return to foreground.
8. Stock authority:
   - On a Stock-selected route, storage/media/USB events must not launch Rockbox.
9. Preserve marker files after testing:

```text
F:\y2_rockbox_v23_boot_authority_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v23_boot_authority_marker.txt
```

Important marker lines to inspect:

```text
BootKey:onCreate mode=quiet-android-level-capture
BootAction:detectedButton=
BootKey:applyAction
BootState:prepareRockboxLaunch
BootState:blockRockboxLaunch
RockboxLaunchGuard: allow
RockboxLaunchGuard: deny
SystemControl:rockboxForeground
SystemControl:root-am-start
SystemControl:reboot
BootSettings:saved
BootSettings:back unsaved-prompt
Y2StorageReceiver:request reassert
RockboxActivity:onPause-reassert
RockboxActivity:onStop-reassert
ResourceCheck: decision=extract
ResourceCheck: decision=skip
ConfigState:
DatabaseState:
```

