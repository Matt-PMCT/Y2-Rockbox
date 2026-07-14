# Y2 Rockbox System Prototype V21 Rollback Stability Build

Date: 2026-07-14

Status: built and offline-validated; ready for physical flash test.

## Intent

V21 is a rollback/stability build after the failed V20 physical test.

It keeps the useful V20 boot-selection work, but backs away from the broken theme/resource state by packaging the community themes again and selecting a known-good default.

## Main Changes

- Build marker changed to `y2_rockbox_v21_rollback_stability_marker.txt`.
- Config/resource version changed to `21`.
- Default Rockbox theme changed to `iClassic-MOD`.
- Packaged theme payload now includes:
  - `iClassic_v1.2_360p`
  - `iClassic_Square_Reworked_360p`
  - `SNAZZ3_360p`
  - `PodOne_360p`
- Boot-key timeout increased to `10000 ms`.
- Boot-key screen now shows a countdown.
- Boot-key mapping:
  - no button: Rockbox
  - MENU: stock launcher
  - Center: Boot Settings
  - Left/Right/Play: no alternate action configured
- Storage/reassert logic skips Rockbox foregrounding while boot-key capture or Boot Settings is active.
- Resource extraction cache now checks `y2_resource_version.txt == 21` plus required theme/resource files instead of using `credits.rock`.
- Marker logs now include build version, elapsed/wall timestamps, process ID, external storage state, and boot-key/settings active state.
- Shortcuts order starts with SD/Internal Music before PictureFlow.

## Build Commands

```text
bash 00_tools/build_rockbox_y2_v21_rollback_stability.sh
bash 00_tools/build_y2_rockbox_v21_rollback_stability.sh
```

The first system-package command hit the local command timeout during final packaging. It had already injected and rewrote the system image. The same wrapper was rerun with a longer timeout and completed successfully.

## Artifacts

```text
APK:
12_build_outputs/rockbox-android-y2-v21/rockbox-y2-v21-rollback-stability.apk

Resource zip:
12_build_outputs/rockbox-android-y2-v21/rockbox-y2-v21-rollback-stability-full.zip

Flash package:
12_build_outputs/y2-rockbox-system-prototype-rom-v21-rollback-stability.zip

Raw package dir:
12_build_outputs/y2-rockbox-system-prototype-v21-rollback-stability-fullraw
```

## SHA-256

```text
72C3062342E195582368BDC72AA437F3E8DE11CC66EC6A59F622B91266663C91  rockbox-y2-v21-rollback-stability.apk
A0ADB3B7B3F9DC06C58E62E848C826FC9E34B40A23DBDC40DFD8C6E1FDC5AD09  rockbox-y2-v21-rollback-stability-full.zip
482DFB8D407F9D0BB726C14AC58FB6A145A9EA6B20DDAEE54F97BA2AD9702096  y2-rockbox-system-prototype-rom-v21-rollback-stability.zip
```

## Build Warnings

The Rockbox Android build still reports the existing non-fatal warnings seen in earlier builds:

- missing bundled `24-Terminus-Bold.bdf`
- `cp: -r not specified; omitting directory .../icons/`
- Java deprecated API warning

These did not stop the APK or firmware package build.

## Related Docs

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_BUILD_PLAN.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V21_ROLLBACK_STABILITY_VALIDATION.md
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V20_PHYSICAL_FINDINGS_AND_V21_PLAN.md
```
