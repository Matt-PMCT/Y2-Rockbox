# Y2 Rockbox System Prototype V23 Boot Authority Build

Date: 2026-07-14

Status: built and offline-validated; ready for physical flash test.

## Intent

V23 is a boot-flow authority build. It applies the user-defined target flow from `BOOT_FLOW_QUESTIONS.txt` and `Y2_TARGET_BOOT_FLOW_SEQUENCE.md`.

It does not add FM radio, Bluetooth, PictureFlow, or stock-service suppression changes.

## Main Changes

- Build marker changed to `y2_rockbox_v23_boot_authority_marker.txt`.
- Config version changed to `23`.
- Replaced Boot Settings `None` action with `Default`.
- Default mapping is:
  - No button: Rockbox
  - MENU: Stock
  - Center: Boot Settings
  - Left: Default
  - Right: Default
  - Play/Pause: Default
- `Default` resolves to the saved no-button action.
- Explicit Rockbox launch clears stale Stock lockout state.
- Stock selection blocks Rockbox until a later explicit Rockbox route, not for a fixed timer window.
- Boot-key capture is now a quiet Android-level capture window instead of a visible countdown/help screen.
- Boot Settings `Save & Exit` saves mappings and requests a reboot.
- Back with unsaved Boot Settings changes prompts for `Save & Exit` or `Cancel`.
- Rockbox route reasserts Rockbox foreground after storage, USB, media scanner, pause, or stop events.
- Added conservative `Y2SystemControl` foreground/reboot attempts.
- Removed normal Rockbox external entries for `Y2 Boot Settings` and `Y2 Switch To Stock`; Boot Settings is intended for power-up access only.

## Conservative Root/System Policy

V23 uses system/root-style commands only to launch/foreground Rockbox or request reboot after Boot Settings save. It does not disable, kill, hide, or modify stock firmware apps/services.

## Known Boundary

V23 still uses an Android-level quiet capture activity. It does not prove true pre-Android button detection. The marker logs include `quiet-android-level-capture` so physical testing can confirm whether held buttons are delivered early enough on the Y2.

## Build Commands

```text
bash 00_tools/build_rockbox_y2_v23_boot_authority.sh
bash 00_tools/build_y2_rockbox_v23_boot_authority.sh
```

## Artifacts

```text
APK:
12_build_outputs/rockbox-android-y2-v23/rockbox-y2-v23-boot-authority.apk

Resource zip:
12_build_outputs/rockbox-android-y2-v23/rockbox-y2-v23-boot-authority-full.zip

Flash package:
12_build_outputs/y2-rockbox-system-prototype-rom-v23-boot-authority.zip

Raw package dir:
12_build_outputs/y2-rockbox-system-prototype-v23-boot-authority-fullraw
```

## SHA-256

```text
12F31F2AB3C2A29DDED98FB6DD3A6ED4304232B72A4CDA4E57222F524CD40230  rockbox-y2-v23-boot-authority.apk
47994B7606CAC4DF59E400604E2A7201EFBE20E50412B6303EB0927D62F219B1  rockbox-y2-v23-boot-authority-full.zip
DBE7E7FB9BE24BC68C294CBB571F683882FBD2CF759791F4083E4A7F2BDBE09E  y2-rockbox-system-prototype-rom-v23-boot-authority.zip
```

## Build Warnings

The Rockbox Android build still reports existing non-fatal warnings:

- missing bundled `24-Terminus-Bold.bdf`
- `cp: -r not specified; omitting directory .../icons/`
- Java deprecated API warning
- self-signed APK signing warning

These did not stop the APK or firmware package build.

