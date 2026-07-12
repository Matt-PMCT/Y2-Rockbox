# Baseline Rockbox Build Notes

Newest updates go at the top of this file.

## 2026-07-12 - Offline Build Prep Findings

Status: documented, not built

The first Rockbox APK should wait until the probe APK has been tested on the Y2. The source tree and build scripts are ready for planning, but the original Android Rockbox build path expects older Android tooling than the modern probe-app build used.

## Source Location

```text
11_rockbox_android/rockbox-y1
```

The source is currently reference code. Do not install or run its APK output on the Y2 without first applying the Y2 safety patch plan.

## Android Target

The Y1 Rockbox Android project targets Android 4.4 / SDK 19:

```text
android/project.properties -> target=android-19
firmware/export/config/android.h -> CONFIG_PLATFORM includes PLATFORM_ANDROID
tools/configure -> Android target 201 uses androidcc 19 armeabi
```

## Build System Expectations

The Rockbox Android build is not a modern Gradle project. It expects:

- Android SDK path in `ANDROID_SDK_PATH`.
- Android NDK path in `ANDROID_NDK_PATH`.
- NDK standalone toolchain creation via `make-standalone-toolchain.sh`.
- Old Android build tools such as `aapt`, `dx`, `zipalign`, and `jarsigner`.
- Java compilation with `javac -source 1.7 -target 1.7`.
- A separate Rockbox build directory configured through `tools/configure`.

Relevant files:

```text
android/README
android/android.make
android/buildapk.sh
android/installToolchain.sh
tools/configure
```

## Practical Local Build Note

The current probe APK was built using local modern Android command-line tooling. That is enough for the probe app, but the Rockbox Android build scripts expect older tools and NDK behavior.

Before the first Rockbox APK build, prepare one of these environments:

1. WSL/Linux shell with Android NDK r10e-r17 and SDK platform/build-tools for API 19.
2. A Windows-compatible equivalent that provides the old `aapt`, `dx`, `zipalign`, `javac`, `jarsigner`, and NDK standalone toolchain flow.

WSL/Linux is likely the least surprising route because the Rockbox scripts use shell tools and symlink behavior.

## First Baseline Build Rules

Do not build a Y2 test APK from unmodified Y1 Android source. First apply the documented safety patch direction:

- Remove or gate root/SU calls.
- Remove `ACCESS_SUPERUSER`.
- Remove HOME launcher category.
- Restore normal Android key constants.
- Map Y2 keycodes directly.
- Add Y2 storage roots.
- Preserve normal `MAIN` + `LAUNCHER` app behavior only.

## Build Command Shape

This is documentation only, not an instruction to run on the device.

Expected source-side flow after patching:

```sh
mkdir build-android-y2
cd build-android-y2
../tools/configure
# choose Android target 201 and the desired screen size when prompted
make
make zip
make apk
```

The `make install` target uses ADB and is not part of the first Y2 plan.
