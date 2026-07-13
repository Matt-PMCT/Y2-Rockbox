# Y2 Rockbox Android Patch Plan

Newest updates go at the top of this file.

## 2026-07-13 - V10 Baseline Implemented

Status: built and validated offline

V10 implements the first Rockbox-bearing Y2 package:

- Adds a Rockbox-owned `BOOT_COMPLETED` receiver and delayed launch service.
- Builds Android target 201 as `800x480` landscape.
- Keeps stock `MyLauncher.apk` unchanged.
- Injects Rockbox as `/app/Rockbox.apk`.
- Keeps normal `MAIN` plus `LAUNCHER` behavior, with no HOME category.
- Maps V9-confirmed Y2 keycodes into the Rockbox Android target.
- Adds WPS previous/next handling for Y2 `DPAD_LEFT` and `DPAD_RIGHT`.

## 2026-07-12 - Minimal Safe Patch Set Draft

Do not patch or run Rockbox on the Y2 until the harmless probe APK has been built and a safe install path is confirmed.

## Required Y2 Key Mapping

Target keycodes:

```text
19 = wheel/up movement
20 = wheel/down movement
21 = left / previous
22 = right / next
4  = back
85 = play/pause
66 = center / OK
24 = volume up
25 = volume down
```

Rockbox patch targets:

```text
firmware/target/hosted/android/app/android_keyevents.h
firmware/target/hosted/android/app/button-application.c
firmware/target/hosted/android/button-android.c
android/src/org/rockbox/RockboxFramebuffer.java
android/src/org/rockbox/RockboxService.java
android/AndroidManifest.xml
```

## First Y2 Rockbox Build Rules

- Restore Android key constants so `KEYCODE_DPAD_LEFT = 21`, `KEYCODE_DPAD_RIGHT = 22`, `KEYCODE_MEDIA_NEXT = 87`, and `KEYCODE_MEDIA_PREVIOUS = 88`.
- Map Y2 `21` and `22` as left/previous and right/next directly, instead of relying on the Y1 media/dpad swap.
- Keep `19` and `20` as wheel/up and wheel/down.
- Keep `66` as center/OK.
- Keep `85` as play/pause.
- Keep `24/25` as volume up/down.
- Remove or feature-gate root calls before any Y2 test:
  - `Shell.SU.run("input keyevent POWER")`
  - `Shell.SU.run("reboot -p")`
  - `Shell.SU.run("date -s ...")`
- Remove `ACCESS_SUPERUSER` from the first Y2 manifest.
- Remove the HOME intent from the first Y2 manifest; keep only normal LAUNCHER until launcher replacement is proven safe.
- Do not write `/proc/tpd_keys_enable`.
- Do not write `/system`.

## Storage Patch Direction

First Y2 Rockbox build should prefer visible, normal Android storage roots:

```text
/storage/sdcard0
/storage/sdcard0/Music
/storage/sdcard1
/storage/sdcard1/Music
```

Do not assume `/sdcard/.rockbox` is enough for browsing music or for microSD access. If Rockbox still requires `.rockbox` resources, keep that separate from browser roots.

## Acceptance Criteria Before Rockbox Edits

- Probe APK builds locally.
- Probe APK is confirmed to request no root and no HOME launcher replacement.
- Offline install-path investigation is documented.
- Any real-device install attempt is explicitly approved by the user.
