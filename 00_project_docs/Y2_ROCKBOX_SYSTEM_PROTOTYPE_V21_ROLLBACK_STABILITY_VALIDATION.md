# Y2 Rockbox System Prototype V21 Rollback Stability Validation

Date: 2026-07-14

Status: offline validation passed. Device behavior still needs physical flash testing.

## Package Shape

Command:

```text
python 00_tools/y2_firmware_validator.py 12_build_outputs/y2-rockbox-system-prototype-rom-v21-rollback-stability.zip --out-md 12_build_outputs/y2-rockbox-system-prototype-v21-rollback-stability-validation.md --out-json 12_build_outputs/y2-rockbox-system-prototype-v21-rollback-stability-validation.json
```

Result:

```text
Valid Y2 package shape: True
```

Note: this validation was run without an official comparison root, so it confirms package shape and required restore files, not a full official-stock binary diff.

## Resource Payload

Checked `12_build_outputs/rockbox-android-y2-v21/rockbox-y2-v21-rollback-stability-full.zip`.

Required files found:

```text
.rockbox/themes/iClassic-MOD.cfg
.rockbox/wps/iClassic-MOD.wps
.rockbox/wps/iClassic-MOD.sbs
.rockbox/wps/iClassic-MOD.fms
.rockbox/backdrops/iClassic_bd-MOD.bmp
.rockbox/themes/iClassic.cfg
.rockbox/themes/PodOne.cfg
.rockbox/wps/PodOne.wps
.rockbox/themes/SNAZZ3.cfg
.rockbox/wps/SNAZZ3.wps
.rockbox/rocks/demos/pictureflow.rock
```

This directly addresses the V20 failure where only stock/MacClassic themes were present on-device.

## APK And Native Libraries

Injected APK hash matched the source V21 APK:

```text
72C3062342E195582368BDC72AA437F3E8DE11CC66EC6A59F622B91266663C91  Rockbox.v21.apk
72C3062342E195582368BDC72AA437F3E8DE11CC66EC6A59F622B91266663C91  Rockbox.dump.apk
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

## Physical Flash Test Checklist

Film the boot from power-on through Rockbox entry.

1. First boot, no button held:
   - Rockbox starts.
   - No automatic database prompt appears before the root menu.
   - Theme is `iClassic-MOD`, not plain fallback.
   - Root menu starts in the expected Rockbox/Shortcuts-first layout.
2. Theme browser:
   - Go to `Settings -> Theme Settings -> Browse Themes`.
   - Confirm `iClassic`, `iClassic-MOD`, `PodOne`, and `SNAZZ3` are listed.
3. Reboot, no button held:
   - Boot-key screen should stay readable for about 10 seconds.
   - Countdown should be visible.
   - Rockbox should launch only after timeout.
4. Reboot and hold MENU during the boot-key window:
   - Stock launcher should remain active.
   - Rockbox should not force itself over stock.
5. Reboot and hold Center during the boot-key window:
   - Boot Settings should open.
   - Rockbox should not launch underneath it.
6. In Rockbox Shortcuts:
   - `SD Music` and `Internal Music` should appear before PictureFlow.
   - PictureFlow should not be the first database-dependent action.
7. Manually update Database:
   - If prompted, choose update only after confirming normal menu behavior.
   - Watch for freeze/reboot.
   - After completion, preserve marker files.
8. Reboot after database update:
   - Resource extraction progress should not repeat if V21 resources are current.

## Marker Files To Preserve

After physical testing, copy both if present:

```text
<Y2 root>\y2_rockbox_v21_rollback_stability_marker.txt
<Y2 root>\Android\data\org.rockbox\files\y2_rockbox_v21_rollback_stability_marker.txt
```

The important lines to inspect are:

```text
BootKey:onCreate
BootKey:countdown
BootKey:onKeyDown
BootKey:onKeyUp
BootKey:applyAction
BootSettings:onCreate
BootLaunch:skip reassert reason=boot-key-active
BootLaunch:skip reassert reason=boot-settings-active
StorageReceiver:skip reassert reason=boot-key-active
ResourceCheck: decision=extract
ResourceCheck: decision=skip
ThemeState:
ConfigState:
DatabaseState:
```
