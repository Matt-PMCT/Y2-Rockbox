# Y2 Rockbox System Prototype V22 Boot Reliability Build

Date: 2026-07-14

Status: built and offline-validated; ready for physical flash test.

## Intent

V22 is a small boot-sequence reliability build after V21 showed that Stock and Boot Settings selections could still be followed by Rockbox foregrounding.

It does not attempt new FM radio, Bluetooth, or PictureFlow changes. Those remain separate branches.

## Main Changes

- Build marker changed to `y2_rockbox_v22_boot_reliability_marker.txt`.
- Config/resource version changed to `22`.
- Added centralized `RockboxLaunchGuard` logging and launch gating.
- Added `rockboxLaunchAllowed` and `stockLockoutUntilMs` boot state.
- Stock, Boot Settings, and None actions now explicitly block Rockbox launch/reassert paths.
- Storage reassert now checks the launch guard before starting `Y2BootLaunchService`.
- `RockboxActivity` and `RockboxService` now deny startup when the guard says Rockbox is not the selected/allowed firmware.
- Boot-key `None` is now a real no-op instead of falling back to no-button action.
- Boot Settings now exposes editable per-button actions:
  - No button
  - MENU
  - Center
  - Left
  - Right
  - Play/Pause
- Each Boot Settings action can be:
  - Rockbox
  - Stock
  - Boot Settings
  - None
- Boot Settings Save/Cancel finishes without launching Rockbox.
- `Y2 Switch To Stock` now uses the same stock lockout.
- Default generated Rockbox config now selects the MacClassic WPS/backdrop/font/color set.
- Community themes remain packaged and selectable.

## Build Commands

```text
bash 00_tools/build_rockbox_y2_v22_boot_reliability.sh
bash 00_tools/build_y2_rockbox_v22_boot_reliability.sh
```

## Artifacts

```text
APK:
12_build_outputs/rockbox-android-y2-v22/rockbox-y2-v22-boot-reliability.apk

Resource zip:
12_build_outputs/rockbox-android-y2-v22/rockbox-y2-v22-boot-reliability-full.zip

Flash package:
12_build_outputs/y2-rockbox-system-prototype-rom-v22-boot-reliability.zip

Raw package dir:
12_build_outputs/y2-rockbox-system-prototype-v22-boot-reliability-fullraw
```

## SHA-256

```text
3650A50A0BF1A3B9D3373CC509C40E11BAE9462785FF72A738B3EAAD408857AA  rockbox-y2-v22-boot-reliability.apk
C31A0896A148910F8E235EEE905E937409466CB53877A3400FADC18311A04B75  rockbox-y2-v22-boot-reliability-full.zip
01ED57C89309BD672133A3054D1895B10A25A77FEAD978F0FD21D20FB99EF7E0  y2-rockbox-system-prototype-rom-v22-boot-reliability.zip
```

## Build Warnings

The Rockbox Android build still reports the existing non-fatal warnings seen in earlier builds:

- missing bundled `24-Terminus-Bold.bdf`
- `cp: -r not specified; omitting directory .../icons/`
- Java deprecated API warning
- self-signed APK signing warning

These did not stop the APK or firmware package build.

## Related Docs

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_PHYSICAL_FINDINGS_AND_V22_BOOT_PLAN.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V22_BOOT_RELIABILITY_VALIDATION.md
```
