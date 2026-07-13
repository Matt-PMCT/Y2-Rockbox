# Y2 Rockbox Offline Build Status

Date: 2026-07-13

## 2026-07-13 Update

The WSL build path is now complete.

Artifacts:

```text
12_build_outputs/rockbox-android-y2-wsl/rockbox-y2-safe-debug.apk
12_build_outputs/rockbox-android-y2-wsl/rockbox-y2-safe.zip
12_build_outputs/rockbox-android-y2-wsl/manifest.xmltree.txt
```

See:

```text
00_project_docs/Y2_ROCKBOX_WSL_BUILD_REPORT.md
```

The earlier Windows/Git Bash build blocker remains useful context, but it is no longer the active blocker. The active blocker is now Y2 install access.

## Result

The local Y1 Rockbox Android source has been patched toward a first Y2-safe APK build, and the old Android SDK/NDK dependencies have been staged locally.

The Windows build is not finished. It reaches Rockbox `configure`, creates the standalone Android toolchain, and stops at the native `make` stage because the Windows host path/toolchain mix is unsuitable. This was resolved by building inside WSL Ubuntu.

## Patched Source

Source root:

```text
11_rockbox_android/rockbox-y1
```

Safety changes applied:

- Removed the `HOME` intent filter from `android/AndroidManifest.xml`.
- Removed `android.permission.ACCESS_SUPERUSER`.
- Restored normal Android keycodes:
  - `KEYCODE_DPAD_LEFT = 21`
  - `KEYCODE_DPAD_RIGHT = 22`
  - `KEYCODE_MEDIA_NEXT = 87`
  - `KEYCODE_MEDIA_PREVIOUS = 88`
- Mapped DPAD left/right directly instead of Y1's up/down wheel substitution.
- Removed root `input keyevent POWER` behavior from center long-press handling.
- Replaced root shutdown and root time-set calls with log-only no-ops.
- Switched first `.rockbox` lookup from `/sdcard/.rockbox` to `/storage/sdcard0/.rockbox`.

Verification scan found no remaining matches in the patched Rockbox app/source files for:

```text
ACCESS_SUPERUSER
android.intent.category.HOME
Shell.SU
reboot -p
date -s
input keyevent POWER
/sdcard/.rockbox
Y1-swapped DPAD/media key constants
```

## Local Tooling Staged

Available:

```text
00_tools/android-sdk/platform-tools/adb.exe
Android Debug Bridge version 1.0.41 / 37.0.0

00_tools/android-sdk/build-tools/19.1.0
dx.bat
aapt.exe
zipalign.exe

00_tools/android-ndk-r10e
make-standalone-toolchain.sh
prebuilt/windows-x86_64/bin/make.exe
```

Build helper:

```text
00_tools/build_rockbox_y2_offline.sh
```

Path workaround used:

```text
R: -> C:\Users\<user>\OneDrive\Documents\Github\Y2 RockBox
```

Reason: Rockbox `configure` refuses source/build paths containing spaces.

## Configure Result

Running the build helper from the `R:` path now gets through configure:

```text
target: Android
selected target id: 201
selected display: 480 x 800 portrait
standalone Android toolchain created under 12_build_outputs/rockbox-android-y2-build/android-toolchain
autoconf.h created
Makefile created
```

Local source patch required for Windows NDK host tooling:

```text
11_rockbox_android/rockbox-y1/tools/configure
```

Change:

```text
--system=linux-x86_64 -> --system=windows-x86_64
```

## Current Build Blocker

Build stops after configure:

```text
Makefile:86: /r/11_rockbox_android/rockbox-y1/tools/root.make: No such file or directory
make: *** No rule to make target '/r/11_rockbox_android/rockbox-y1/tools/root.make'. Stop.
```

Interpretation:

- Git Bash supplies `/r/...` MSYS-style paths.
- The NDK r10e `make.exe` is Windows-native and does not understand `/r/...` paths.
- No MSYS-compatible `make.exe` was found under Git for Windows.
- No host `gcc` was found.
- WSL is not installed.
- Chocolatey `msys2` install was attempted but failed due non-elevated filesystem permissions.

## Next Offline Build Step

Use one of these build hosts:

1. WSL/Linux with `make`, `bash`, host `gcc`, Java, Android SDK, and NDK r10e.
2. MSYS2 on Windows with MSYS `make`, host `gcc`, Java, Android SDK, and NDK r10e.
3. A Linux VM/container using the local source tree and staged SDK/NDK paths.

After that:

```text
cd 12_build_outputs/rockbox-android-y2-build
../../00_tools/build_rockbox_y2_offline.sh
```

Then inspect the generated APK manifest and payload before any device install attempt.

## Safety Status

The patched source is safer than the imported Y1 source, but it is still not approved for device installation.

Installation remains blocked until:

- `probe.apk` can be installed and tested, or
- a separately approved firmware-package path exists after read-only backup planning.

No Rockbox APK has been installed on the Y2.
