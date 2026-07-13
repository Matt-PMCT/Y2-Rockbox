# Y2 Rockbox System Prototype V14 Landscape Build

Date: 2026-07-14

## Purpose

V14 follows the V13 physical result. V13 launched Rockbox, extracted resources, entered native `main()`, created the framebuffer, and reported an Android surface of `360x480` with a forced portrait activity. The device UI remained sideways even after Rockbox crashed.

The V13 marker also showed the app was built as a 320x480 native framebuffer while the default config still contained a 480-wide viewport:

```text
ui viewport: 6,3,468,354,1,000000,FFFFFF
```

That made V13 a risky combination: forced portrait at the Android level, plus a native framebuffer too narrow for the shipped default UI config.

## V14 Changes

- Changed marker file name to:

```text
y2_rockbox_v14_landscape_marker.txt
```

- Restored Android activity orientation to landscape:

```text
android:screenOrientation="landscape"
```

- Rebuilt Android target 201 as:

```text
LCD_WIDTH  480
LCD_HEIGHT 360
LCD_DEPTH  16
RGB565
```

- Updated the Java framebuffer bridge constants to 480x360 while preserving the V13 scale/center drawing path.
- Changed the activity startup gate to wait for mounted, readable, writable external storage instead of waiting for `.rockbox` to already exist. The `.rockbox` directory can be created during resource extraction, so absence before extraction is not a valid failure by itself.
- If storage is still unavailable after the wait, Rockbox now logs and exits instead of starting native code against unavailable storage.

## Package

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v14-landscape.zip
```

SHA-256:

```text
FEAFC0A013402EE9F6B8B4131FE4DD7C5A286AFCFDB699F11F71DA900BA055EC
```

Reproducible build scripts:

```text
00_tools/build_rockbox_y2_v14_landscape_wsl.sh
00_tools/build_rockbox_y2_v14_landscape.sh
00_tools/build_y2_rockbox_v14_landscape.sh
```

## Rockbox Artifacts

```text
12_build_outputs/rockbox-android-y2-v14/rockbox-y2-v14-landscape.apk
12_build_outputs/rockbox-android-y2-v14/rockbox-y2-v14-landscape.zip
```

Hashes:

```text
57513449A2B9B884D0E1551097E97C9D36D486966DC4627A787F4A0D99D9F273  rockbox-y2-v14-landscape.apk
42E8DADF0ABBE6DC3FE37B9A8A9A11E3A60E9ED032CB1F0EFCF3E5C87BFFD474  rockbox-y2-v14-landscape.zip
```

## Local Validation

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V14_LANDSCAPE_VALIDATION.md
```

Validation result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed files vs official: system.img
Changed critical files vs official: none
```

V14 `system.img`:

```text
FB176E566846310B9F1CA46960B3D91B3C963E2F70456FFE68E33A8F32FF3423
```

Sparse compatibility:

```text
has_fill_chunks: false
```

Self-audit checks:

- Dumped `/app/Rockbox.apk` from `system.raw.img` matched the V14 APK.
- Dumped `/lib/librockbox.so` from `system.raw.img` matched the APK `librockbox.so`.
- Dumped `/lib/libmisc.so` from `system.raw.img` matched the APK `libmisc.so`.
- `autoconf-v14.h` confirms `LCD_WIDTH 480` and `LCD_HEIGHT 360`.
- `aapt dump xmltree` reports `screenOrientation=0`, Android's landscape constant.
- `e2fsck -n -f` passed on the modified raw system image.
- Final flash zip contains the same required firmware files as prior validated packages, with only `system.img` changed.

## Physical Test Expectation

After flashing V14, Rockbox should auto-launch after stock boot without rotating the stock UI sideways. It should ideally reach a readable landscape Rockbox UI.

After launch or crash, connect USB storage and preserve:

```text
F:\y2_rockbox_v14_landscape_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v14_landscape_marker.txt
```

Important marker lines:

```text
RockboxActivity:checkExternalStorage ...
RockboxFramebuffer:constructed displayMetrics=...
RockboxFramebuffer:surfaceChanged format=... surface=... native=480x360 dst=...
RockboxFramebuffer:firstUpdate mode=... native=480x360 surface=...
UNCAUGHT_EXCEPTION ...
```
