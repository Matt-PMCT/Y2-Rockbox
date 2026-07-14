# Y2 Rockbox System Prototype V24 Stock Lockout Build

Date: 2026-07-14

V24 was built after reviewing the physical V23 marker logs from the connected Y2.

## Output Artifacts

Firmware flash package:

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v24-stock-lockout.zip
```

Rockbox APK:

```text
12_build_outputs/rockbox-android-y2-v24/rockbox-y2-v24-stock-lockout.apk
```

Rockbox resource zip:

```text
12_build_outputs/rockbox-android-y2-v24/rockbox-y2-v24-stock-lockout-full.zip
```

## SHA256

```text
6EC18B2C59F59AEF675A208DEF6004DC7D3B55CB9ADE0357DACFD79AD09122D0  y2-rockbox-system-prototype-rom-v24-stock-lockout.zip
B984745214435E96768CCB76C5561307079439BE4E959938CB29FEDE0DD1F9CA  rockbox-y2-v24-stock-lockout.apk
2F43B04E872C7116692B12347444D0AD69DE9B3CFC9668C58A915D58BAE4B2A5  rockbox-y2-v24-stock-lockout-full.zip
```

## Source Changes

- `Y2Marker` now writes `y2_rockbox_v24_stock_lockout_marker.txt`.
- `RockboxService` config version is now `24`.
- `Y2BootLaunchService` always launches `Y2BootKeyCaptureActivity`; it no longer falls back to `Y2BootChoiceActivity` during normal boot.
- `Y2BootState.ensureV24Defaults` resets migrated boot defaults to:
  - no button: Rockbox
  - MENU: Stock
  - Center: Boot Settings
  - Left/Right/Play: Default
- `Y2BootKeyCaptureActivity` now:
  - has a 6 second capture window
  - starts normal and root `getevent -lt` probes
  - logs raw input lines
  - maps raw MENU/CENTER/LEFT/RIGHT/PLAY events to boot routes
- `Y2BootKeyCaptureActivity` is registered as a high-priority HOME/default activity.
- `Y2SystemControl` now:
  - force-stops stock package `com.innioasis.y2` at boot capture start
  - attempts to disable stock on Rockbox route
  - attempts to re-enable and start stock on Stock route

## Build Note

The Rockbox APK build emitted the same non-fatal resource-copy warnings seen in earlier builds:

```text
cp: -r not specified; omitting directory '.../icons/'
ERROR: Error opening file: .../fonts/24-Terminus-Bold.bdf
```

The APK and firmware package were still produced successfully and passed offline validation.
