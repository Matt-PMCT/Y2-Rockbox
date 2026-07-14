# Y2 Rockbox System Prototype V25 USB Boot-Key Build

Date: 2026-07-14

V25 was built after reviewing the physical V24 marker logs and USB-storage behavior.

## Output Artifacts

Firmware flash package:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v25-usb-bootkey.zip
```

Rockbox APK:

```text
12_build_outputs/rockbox-android-y2-v25/rockbox-y2-v25-usb-bootkey.apk
```

Rockbox resource zip:

```text
12_build_outputs/rockbox-android-y2-v25/rockbox-y2-v25-usb-bootkey-full.zip
```

## SHA256

```text
46A7D88320DAA354C3ED3FA929A61C1FEA425165E7CA8279510F4F12C023C03B  y2-rockbox-system-prototype-rom-v25-usb-bootkey.zip
C43ECE5D02EBF458E84F758DAF11238DFDE58890CE2482FA2B02DBEE2A63D3F3  rockbox-y2-v25-usb-bootkey.apk
7AB95CBCA9ED4A2731865346287DC804B6D6FFE56C479ABCFAC10511B54EED46  rockbox-y2-v25-usb-bootkey-full.zip
```

## Source Changes

- `Y2Marker` now writes `y2_rockbox_v25_usb_bootkey_marker.txt`.
- `RockboxService` config version is now `25`.
- `Y2StorageReceiver` no longer requests Rockbox reassertion on USB/media storage events.
- `RockboxActivity.onPause()` and `onStop()` no longer call `requestRockboxForeground()` or `Y2BootLaunchService.ACTION_REASSERT_ROCKBOX`.
- `Y2BootKeyCaptureActivity` now logs full Android key dispatch data.
- `Y2BootKeyCaptureActivity` treats early key-up events as held-at-boot evidence.
- `Y2BootKeyCaptureActivity` no longer force-stops stock firmware at capture start.
- `AndroidManifest.xml` now listens for `MEDIA_UNMOUNTED`, `MEDIA_EJECT`, and `UMS_CONNECTED` in addition to the previous media/UMS events so they can be logged and ignored for reassertion.

## Validation

- Rockbox Android APK build completed.
- Firmware package dry-run validation completed with valid Y2 package shape.
- Sparse `system.img` compatibility check passed with no fill chunks.
- V25 sparse `system.img` SHA256:

```text
533DAAC3F759E18C24F1A60AD91D399FF87B40D9B624EEE2CF4362BDDCB1B659
```

## Build Note

The Rockbox APK build emitted the same non-fatal resource-copy warnings seen in earlier builds:

```text
cp: -r not specified; omitting directory '.../icons/'
ERROR: Error opening file: .../fonts/24-Terminus-Bold.bdf
```

The APK and firmware package were still produced successfully and passed offline validation.
