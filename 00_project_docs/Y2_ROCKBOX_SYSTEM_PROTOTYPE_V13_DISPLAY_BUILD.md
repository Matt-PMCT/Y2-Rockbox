# Y2 Rockbox System Prototype V13 Display Build

Date: 2026-07-14

## Purpose

V13 follows the V12 physical result. V12 fixed native library loading, extracted Rockbox resources, entered native `main()`, and attached the framebuffer, but the visible UI was a repeated striped grid instead of readable Rockbox output.

The working theory is a native framebuffer/display-surface mismatch. V12 was built as a 480x800 Android Rockbox target, while the photographed output looked like a larger native buffer being copied into a smaller Android surface.

## V13 Changes

- Changed marker file name to:

```text
y2_rockbox_v13_display_marker.txt
```

- Rebuilt Android target 201 as:

```text
LCD_WIDTH  320
LCD_HEIGHT 480
LCD_DEPTH  16
RGB565
```

- Updated the Java framebuffer bridge to:
  - create a fixed 320x480 `Bitmap.Config.RGB_565` source bitmap,
  - copy the native framebuffer into that fixed bitmap,
  - scale/center it into whatever Android surface size is reported,
  - request an RGB565 surface format,
  - skip/log an early frame if Android has not reported the surface yet,
  - log display metrics, surface size, destination rectangle, and first update.

The Java bridge is intentionally tolerant: if Android reports a surface larger than 320x480, it should scale instead of throwing a short-buffer copy exception.

## Package

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v13-display.zip
```

SHA-256:

```text
80C88C1FF7772AC604C33F7F3D637D595FB67D4A13CE0322A54DC4E2BC11F32B
```

Reproducible build scripts:

```text
00_tools/build_rockbox_y2_v13_display_wsl.sh
00_tools/build_rockbox_y2_v13_display.sh
00_tools/build_y2_rockbox_v13_display.sh
```

## Rockbox Artifacts

```text
12_build_outputs/rockbox-android-y2-v13/rockbox-y2-v13-display.apk
12_build_outputs/rockbox-android-y2-v13/rockbox-y2-v13-display.zip
```

Hashes:

```text
7C52CA81037E85264ACFDA4D9F9DF6A6D09B1D14D1371E02ACE56A91580428D2  rockbox-y2-v13-display.apk
CE338ED3ECB1B5028C459D594BB4A376CAA83BD444D6F69AC2AD0223DCEC6817  rockbox-y2-v13-display.zip
```

## Local Validation

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V13_DISPLAY_VALIDATION.md
```

Validation result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed files vs official: system.img
Changed critical files vs official: none
```

V13 `system.img`:

```text
80F266928042C7A77B59FAA261ABFBF9B8F41BAB668C08FF746DBFAB6A87E0CD
```

Sparse compatibility:

```text
has_fill_chunks: false
```

Self-audit checks:

- Dumped `/app/Rockbox.apk` from `system.raw.img` matched the V13 APK hash.
- Dumped `/lib/librockbox.so` from `system.raw.img` matched the APK `librockbox.so`.
- Dumped `/lib/libmisc.so` from `system.raw.img` matched the APK `libmisc.so`.
- `autoconf-v13.h` confirms `LCD_WIDTH 320` and `LCD_HEIGHT 480`.
- `aapt dump xmltree` reports `screenOrientation=portrait`.
- `e2fsck -n -f` passed on the modified raw system image.
- Final flash zip contains the same required firmware files as prior validated packages, with only `system.img` changed.

## Physical Test Expectation

After flashing V13, Rockbox should auto-launch after stock boot and should ideally show a readable portrait Rockbox UI rather than the V12 repeated striped display.

After the launch, connect USB storage and preserve:

```text
F:\y2_rockbox_v13_display_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v13_display_marker.txt
```

Important marker lines:

```text
RockboxFramebuffer:constructed displayMetrics=...
RockboxFramebuffer:surfaceChanged format=... surface=... native=320x480 dst=...
RockboxFramebuffer:firstUpdate mode=... native=320x480 surface=...
```

If the display is still wrong, those lines should identify the actual Android surface size and whether V13 is scaling as intended.
