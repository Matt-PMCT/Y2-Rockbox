# Y1 Rockbox Android Source Review

Newest updates go at the top of this file.

## 2026-07-12 - Initial Y1 Fork Inspection

Source acquired:

```text
Path: 11_rockbox_android/rockbox-y1
Remote: https://github.com/multiwirth/rockbox-y1.git
Commit: 8584feb
Form: shallow git submodule
```

Important Android files:

```text
android/AndroidManifest.xml
android/src/org/rockbox/RockboxActivity.java
android/src/org/rockbox/RockboxFramebuffer.java
android/src/org/rockbox/RockboxService.java
android/src/org/rockbox/Helper/MediaButtonReceiver.java
firmware/target/hosted/android/button-android.c
firmware/target/hosted/android/app/button-application.c
firmware/target/hosted/android/app/android_keyevents.h
```

Key findings:

- `android_keyevents.h` has Y1-specific edits:
  - `KEYCODE_DPAD_LEFT` is set to `88`, with `21` commented out.
  - `KEYCODE_DPAD_RIGHT` is set to `87`, with `22` commented out.
  - `KEYCODE_MEDIA_NEXT` is set to `22`, with `87` commented out.
  - `KEYCODE_MEDIA_PREVIOUS` is set to `21`, with `88` commented out.
- `button-application.c` maps:
  - back `4` to `BUTTON_BACK`
  - enter `66` to `BUTTON_DPAD_CENTER`
  - volume `24/25` to Rockbox volume buttons
  - play/pause `85` to multimedia play/pause
  - dpad up/down to `BUTTON_DPAD_UP/DOWN | BUTTON_REL`
  - Y1 left/right behavior is currently routed through the edited keycode constants.
- `button-android.c` also hardcodes media next/previous as `22/21` and special-cases repeat handling.
- `RockboxFramebuffer.java` special-cases center/enter long press and runs `Shell.SU.run("input keyevent POWER")`.
- `RockboxService.java` uses `/sdcard/.rockbox`, writes a default config, and calls root commands for shutdown and setting system time.
- `AndroidManifest.xml` declares HOME/LAUNCHER, `ACCESS_SUPERUSER`, `INTERNET`, `READ_PHONE_STATE`, `VIBRATE`, and `WRITE_EXTERNAL_STORAGE`.

Interpretation for Y2:

- The Y1 fork is a useful reference but is not safe to run on Y2 as-is.
- The first Y2 Rockbox patch should restore normal Android keycode constants for `21/22/87/88` and map Y2 controls explicitly.
- Root paths and HOME replacement must be removed or disabled for the first Y2 build.
- `/sdcard/.rockbox` should not be assumed to cover the Y2 microSD; `/storage/sdcard0` and `/storage/sdcard1` need explicit handling.
