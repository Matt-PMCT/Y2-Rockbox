# Y2 Rockbox System Prototype V16 iClassic Sticky Build

Date: 2026-07-14

Status: built and validated offline. Not physically flashed yet.

## Purpose

V16 follows the successful V15 physical boot test and targets the next user-reported problems:

- Reduce the long boot wait.
- Keep Rockbox visible after the user selects Rockbox, including after USB storage mode disconnect.
- Use the requested 360p iClassic Rockbox theme by default.
- Preserve normal Rockbox theme selection through Settings -> Theme Settings -> Browse Themes.
- Address music playback skipping by installing the Android Rockbox codec shared libraries into `/system/lib`.

## User-Facing Behavior

- Initial boot dispatch delay is now about 5 seconds.
- If default boot is `ask`, the boot chooser offers:
  - Rockbox
  - Stock
  - Boot Settings
- Boot Settings currently saves one of:
  - Ask every boot
  - Boot Rockbox by default
  - Boot Stock by default
- Selecting Rockbox marks Rockbox as the active firmware for the current boot session.
- After USB storage disconnect/remount, V16 listens for storage mounted/scanner events and reopens Rockbox if Rockbox was selected for that boot session.

## Boundary

V16 is still an Android-level `system.img` prototype.

It does not yet implement true pre-Android power-on held-button mapping. The requested center-button boot settings and per-button boot routing should be treated as the next bootloader/early-boot phase after V16 playback and Rockbox/stock default behavior are tested.

## Theme

Theme source:

```text
https://github.com/y1-community/themes/tree/main/iClassic_v1.2_360p/.rockbox
```

Local path used by the build:

```text
13_external_tools/y1-community-themes/iClassic_v1.2_360p/.rockbox
```

Theme source commit:

```text
b026e4e55889800bd742dbae85f298698ab702f1
```

Packaged files verified in `rockbox-full.zip`:

```text
.rockbox/backdrops/iClassic_bd.bmp
.rockbox/fonts/27-Pragmatica-Bold.fnt
.rockbox/icons/Barebones-4x14.bmp
.rockbox/themes/iClassic.cfg
.rockbox/wps/iClassic.sbs
.rockbox/wps/iClassic.wps
```

License note from the theme header:

```text
CC-BY-SA 3.0
Modified/Derived from iClassic theme for iPod Video (CC-BY-SA 3.0) by Humberto Santana
```

## Playback Packaging Fix

V15 copied only these libraries into `/system/lib`:

```text
librockbox.so
libmisc.so
```

V16 copies all APK `lib/armeabi/*.so` libraries into `/system/lib`. This includes:

```text
libaac.so
libflac.so
libmpa.so
libvorbis.so
librockbox.so
libmisc.so
```

The full V16 manifest contains 43 libraries. The system package build refused to overwrite stock libraries and completed without conflict.

## Build Scripts

APK/resource build:

```text
00_tools/build_rockbox_y2_v16_iclassic_sticky_wsl.sh
00_tools/build_rockbox_y2_v16_iclassic_sticky.sh
```

System package build:

```text
00_tools/build_y2_rockbox_v16_iclassic_sticky.sh
```

## Artifacts

Flash package:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v16-iclassic-sticky.zip
SHA-256: C50F76A84C2A886AA061665A6290810BFCFFBA5F48D6BA4C307A943CEC5DBD46
```

System image inside build folder:

```text
12_build_outputs/y2-rockbox-system-prototype-v16-iclassic-sticky-fullraw/system.img
SHA-256: FC9647D4AAD7CFCB2AB8B7A0AEEE587D4F02D99F863855CC0DEB82E0BA93E250
```

APK:

```text
12_build_outputs/rockbox-android-y2-v16/rockbox-y2-v16-iclassic-sticky.apk
SHA-256: F0A2B2A253B538E5D02CDA4FBB2CEAA591FCEA17A1AD228CA7083E1E2B1838E8
```

Rockbox resource zip:

```text
12_build_outputs/rockbox-android-y2-v16/rockbox-y2-v16-iclassic-sticky-full.zip
SHA-256: D99A47894BEA6DEA5527A6C758B1F34538425E27F3AADBE7B28DBA25814ED574
```

## Offline Validation

Generated validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V16_ICLASSIC_STICKY_VALIDATION.md
```

Validator result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed files vs official: system.img
Changed critical files vs official: none
```

Additional checks:

```text
e2fsck -n -f: passed
sparse has_fill_chunks: false
Rockbox APK dumped from raw system image matches source APK: true
All /system/lib Rockbox library dumps match apk_libs source files: true
```

## Physical Test Plan

1. Flash `12_build_outputs/y2-rockbox-system-prototype-rom-v16-iclassic-sticky.zip`.
2. Confirm boot chooser/default dispatch appears after about 5 seconds.
3. Test Boot Settings:
   - Ask every boot
   - Boot Rockbox by default
   - Boot Stock by default
4. Select Rockbox and confirm the iClassic theme is active.
5. In Rockbox, verify `Settings -> Theme Settings -> Browse Themes` still works.
6. Initialize/update the Database if Rockbox prompts for it.
7. Test playback from Database and from Files.
8. Enter USB storage mode, disconnect/eject, and confirm Rockbox returns to foreground.
9. Preserve marker files:
   - `F:\y2_rockbox_v16_iclassic_sticky_marker.txt`
   - `F:\Android\data\org.rockbox\files\y2_rockbox_v16_iclassic_sticky_marker.txt`
