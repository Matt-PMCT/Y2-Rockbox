# Y2 Rockbox System Prototype V22 Boot Reliability Validation

Date: 2026-07-14

Status: offline validation passed. Device behavior still needs physical flash testing.

## Package Shape

Command:

```text
python 00_tools/y2_firmware_validator.py 12_build_outputs/y2-rockbox-system-prototype-rom-v22-boot-reliability.zip --out-md 12_build_outputs/y2-rockbox-system-prototype-v22-boot-reliability-validation.md --out-json 12_build_outputs/y2-rockbox-system-prototype-v22-boot-reliability-validation.json
```

Result:

```text
Valid Y2 package shape: True
```

## Resource Payload

Checked `12_build_outputs/rockbox-android-y2-v22/rockbox-y2-v22-boot-reliability-full.zip`.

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

Injected APK hash matched the source V22 APK:

```text
3650A50A0BF1A3B9D3373CC509C40E11BAE9462785FF72A738B3EAAD408857AA  rockbox-y2-v22-boot-reliability.apk
3650A50A0BF1A3B9D3373CC509C40E11BAE9462785FF72A738B3EAAD408857AA  Rockbox.dump.apk
```

Native libraries:

```text
checked_libs=42
status=OK
```

All dumped `/system/lib/*.so` files matched the APK-extracted library source files.

## Filesystem And Sparse Image

`e2fsck` completed:

```text
Pass 1: Checking inodes, blocks, and sizes
Pass 2: Checking directory structure
Pass 3: Checking directory connectivity
Pass 4: Checking reference counts
Pass 5: Checking group summary information
```

Sparse rewrite analysis:

```text
has_fill_chunks: false
fill_patterns_block_totals: {}
```

## Source String Checks

Confirmed source contains the V22 marker/config strings and guard logs:

```text
y2_rockbox_v22_boot_reliability_marker.txt
BUILD_VERSION = "22"
Y2_CONFIG_VERSION = "22"
RockboxLaunchGuard
stockLockoutUntilMs
BootSettings:saved
BOOT_NONE
wps: /.rockbox/wps/MacClassic.wps
backdrop: /.rockbox/backdrops/MacClassic480.bmp
```

## Physical Flash Test Checklist

Film each boot path from reboot/power-on through the final visible state.

1. First boot, no button:
   - Boot-key screen is readable.
   - No-button path launches Rockbox.
   - Rockbox starts at root/Shortcuts.
   - No automatic database prompt appears.
   - Default theme is MacClassic or stock-default looking, not forced iClassic-MOD.
   - Community themes remain selectable in Theme Settings.
2. Reboot and hold MENU:
   - Stock remains active.
   - Rockbox does not foreground itself for at least two minutes.
   - Stock scanner dialogs may appear, but Rockbox must not take over.
3. Reboot and hold Center:
   - Boot Settings opens.
   - Save & Exit does not launch Rockbox.
   - Cancel does not launch Rockbox.
4. In Boot Settings:
   - Confirm No button, MENU, Center, Left, Right, and Play/Pause are editable.
   - Confirm each row can choose Rockbox, Stock, Boot Settings, or None.
5. Mapping test:
   - Set one non-default mapping.
   - Save.
   - Reboot and verify the held-button action follows the saved mapping.
6. From Rockbox:
   - Use `Y2 Switch To Stock`.
   - Stock should remain active.
   - Rockbox should not reassert during the lockout window.

## Marker Files To Preserve

After physical testing, copy both if present:

```text
<Y2 root>\y2_rockbox_v22_boot_reliability_marker.txt
<Y2 root>\Android\data\org.rockbox\files\y2_rockbox_v22_boot_reliability_marker.txt
```

Important lines to inspect:

```text
RockboxLaunchGuard: allow
RockboxLaunchGuard: deny
BootState:blockRockboxLaunch
BootState:prepareRockboxLaunch
BootKey:applyAction
BootKey:stock selected
BootSettings:onCreate
BootSettings:saved
BootSettings:cancel
Y2StorageReceiver:skip reassert reason=launch-guard
Y2BootLaunchService:deny launch
RockboxActivity:finish denied by launch guard
RockboxService:deny start by launch guard
ResourceCheck: decision=extract
ResourceCheck: decision=skip
ConfigState:
DatabaseState:
```
