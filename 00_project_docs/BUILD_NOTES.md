# Building the Y2 Rockbox Android app on Linux

These notes record how the Y2 Rockbox APK was built out of tree on a plain
Linux box without root, and how the host-side tagcache test is run. They were
written while fixing Y2-Rockbox#13 (database never builds without a microSD
card) and verified on 2026-12-02.

This is a **development build**. The published Beta packages go through extra
steps in `00_tools/build_rockbox_y2_v*_wsl.sh` that need inputs not in this
repository: a previous release's full resource zip, which carries the Y2
themes, a "stable" APK, and re-signing with the maintainer's key. A dev APK
from these steps is not a drop-in replacement for a release. See "Outputs"
below.

## Host

| Item | Version used |
|---|---|
| OS | Ubuntu 24.04.5 LTS, x86_64, no root needed |
| Host compiler | gcc 13.3.0, GNU Make 4.3 |
| JDK | Temurin OpenJDK 1.8.0_514 (JDK 8; the build passes `-source 1.7 -target 1.7` and uses `dx` from build-tools 19.1.0) |
| Android NDK | r10e (`android-ndk-r10e-linux-x86_64.zip`, SHA-1 `f692681b007071103277f6edc6f91cb5c5494a32`) |
| Android SDK | platform `android-19` rev 4, build-tools `19.1.0`, platform-tools |

## 1. Toolchain

Everything goes under `~/android`, the paths the project's own build scripts
use.

```sh
mkdir -p ~/android/dl && cd ~/android/dl
curl -LO https://dl.google.com/android/repository/android-ndk-r10e-linux-x86_64.zip
sha1sum android-ndk-r10e-linux-x86_64.zip   # f692681b007071103277f6edc6f91cb5c5494a32
unzip -q android-ndk-r10e-linux-x86_64.zip -d ~/android

curl -L -o jdk8.tar.gz \
  'https://api.adoptium.net/v3/binary/latest/8/ga/linux/x64/jdk/hotspot/normal/eclipse'
mkdir -p ~/android/jdk8 && tar -xzf jdk8.tar.gz -C ~/android/jdk8 --strip-components=1

# Any recent cmdline-tools sdkmanager will do (android/installToolchain.sh can
# fetch one). --sdk_root keeps this SDK separate from an Android Studio SDK.
yes | sdkmanager --sdk_root=$HOME/android/android-sdk \
    "platforms;android-19" "build-tools;19.1.0" "platform-tools"
```

**32-bit zlib.** `aapt` and `zipalign` from build-tools 19.1.0 are 32-bit and
need `libz.so.1` for i386. With root, run `sudo apt install lib32z1`. Without
root:

```sh
mkdir -p ~/android/lib32deps && cd ~/android/lib32deps
apt-get download lib32z1 && dpkg-deb -x lib32z1_*.deb root
```

Environment file (`y2-build-env.sh`), sourced before every configure or make:

```sh
export ANDROID_SDK_PATH="$HOME/android/android-sdk"
export ANDROID_NDK_PATH="$HOME/android/android-ndk-r10e"
export JAVA_HOME="$HOME/android/jdk8"
export PATH="$JAVA_HOME/bin:$ANDROID_SDK_PATH/platform-tools:$PATH"
# only needed for the no-root lib32z1 route:
export LD_LIBRARY_PATH="$HOME/android/lib32deps/root/usr/lib32${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
```

## 2. Source preparation

`tools/configure` in this fork hard-codes `--system=windows-x86_64` for the
NDK standalone toolchain. On Linux it must say `linux-x86_64`. The project's
own WSL build scripts make the same substitution on a *copy* of the source
rather than in the repository, so do the same and never commit the change:

```sh
rsync -a --delete --exclude .git/ \
    Y2-Rockbox/11_rockbox_android/rockbox-y1/ src/
sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' src/tools/configure
```

## 3. Configure, out of tree

```sh
. ./y2-build-env.sh
mkdir build && cd build
../src/tools/configure --target=android --lcdwidth=480 --lcdheight=360 --type=n
```

Answers if you run `../src/tools/configure` interactively instead:

| Prompt | Answer |
|---|---|
| Target | `201` (Android) |
| Enter the LCD width (default: 320) | `480` |
| Enter the LCD height (default: 480) | `360` |
| Build type | `N` (normal) |

Expected output includes `Selected 480 x 360 resolution (landscape)`, an NDK
`make-standalone-toolchain.sh ... --toolchain=arm-linux-androideabi-4.9
--platform=android-19` run, `Using arm-linux-androideabi-gcc 4.9 (409)`,
`Created autoconf.h` and `Created Makefile`.

## 4. Build

```sh
make -j"$(nproc)"     # librockbox.so, codecs, plugins (~20 s on 16 cores)
make zip              # rockbox.zip, packed into the APK as libmisc.so
make apk KEYSTORE=$PWD/debug.keystore
```

`KEYSTORE=` makes the build generate a throw-away debug key in the build
directory instead of using or creating `~/.android/debug.keystore`.
`jarsigner` from JDK 8u514 prints warnings that SHA1 is "disabled". The APK is
still signed with SHA1withRSA, which is the scheme Android 4.4 needs.

## 5. Outputs, and what they are not

| File | Notes |
|---|---|
| `build/rockbox.apk` | debug-signed dev APK |
| `build/librockbox.so` | the native Rockbox core; the database code lives here |
| `build/rockbox.zip` | resource zip; inside the APK as `lib/armeabi/libmisc.so` |

Do not treat the dev APK as a release:

* Its `libmisc.so` is the plain `make zip` output. It lacks the Y2 theme set
  that `RockboxService.Y2_REQUIRED_RESOURCE_FILES` expects (iClassic-MOD,
  PodOne, SNAZZ3, OneBitMono, ...). Releases substitute a full resource zip.
* On the Y2, Rockbox is a **system app**: `/system/app/Rockbox.apk`, with
  `librockbox.so`, `libmisc.so` and the codec libraries in `/system/lib`. The
  Android 4.4 loader there does not find the libraries inside the APK; see
  `Y2_FIRMWARE_FLASH_RUNBOOK.md`, V11 and V12. `adb install -r rockbox.apk` is
  therefore not the installation route.
* It is signed with a different key from the released APK.

## 6. Result of the unmodified build

Submodule `rockbox-y1` at `5073cc9d38` (branch
`beta2/p17-centre-context-transport`, `versionCode=127`,
`versionName=1.0-beta2-p17-centre-context-v1`, i.e. Beta V2) built cleanly
with `make`, `make zip` and `make apk`, with zero compiler warnings. The result
was a 3.95 MB APK with 88 entries. The V2.5 (`v0.2.5-beta`) Rockbox source is
not published in this repository, so these notes cover Beta V2 only.

## 7. Host-side database (tagcache) test

`00_tools/tagcache_scan_roots_test/` builds the Rockbox host `database` tool
from a source tree. That tool is `apps/tagcache.c` compiled with
`__PCTOOL__`, configured for the android target so the `APPLICATION` code
paths match the device. The test then scans fake Y2 storage layouts:
`storage/sdcard0`, an optional `storage/sdcard1`, and `sdcard ->
storage/sdcard0`.

The database tool's `configure` insists on `sdl2-config` even though nothing
links SDL. Without root:

```sh
mkdir -p ~/android/sdldeps && cd ~/android/sdldeps
apt-get download libsdl2-dev libsdl2-2.0-0
for d in *.deb; do dpkg-deb -x "$d" root; done
sed -i "s|^prefix=/usr$|prefix=$HOME/android/sdldeps/root/usr|" root/usr/bin/sdl2-config
export PATH=$HOME/android/sdldeps/root/usr/bin:$PATH
export C_INCLUDE_PATH=$HOME/android/sdldeps/root/usr/include
```

Then:

```sh
. ./y2-build-env.sh
00_tools/tagcache_scan_roots_test/run_tests.sh <rockbox-source-dir> <work-dir>
```

Run it on an unfixed and a fixed tree, compare the printed cases, and
`diff -r <work1>/ident <work2>/ident`, which holds database files from runs
where every root exists and must be byte-identical. Results are in
`Y2_DB_SCAN_WITHOUT_MICROSD.md`.

`database-harness.patch` is test-only and must not be committed to the source
tree. It:

* takes the scan roots from `argv`, where upstream hard-codes `/`;
* defines a zeroed `global_settings`. Without it the fork's host database
  tool **does not link**: the playlist-copy-on-scan code in `check_dir()`
  reads `global_settings`. That is pre-existing and unrelated to the fix.

Further quirks:

* Enabling `logf` in `tagcache.c` needs both `-DLOGF_ENABLE` and
  `-DLOGF_CLAUSES`. `LOGF_ENABLE` alone leaves an array initialiser
  unterminated and does not compile. That is upstream behaviour.
* The host gcc 13 build of the fixed tree prints one `-Wformat-truncation`
  warning in the pre-existing `copy_playlist_with_absolute_paths()`. It comes
  from different inlining decisions, not from new code. The ARM (NDK gcc 4.9)
  build has no warnings.
* `logf()` in `tagcache.c` is compiled out of device builds (`LOGF_ENABLE` is
  commented out at the top of the file), so device builds produce no tagcache
  log lines. `database.log` is only written by the SDL simulator build
  (`#ifdef SIMULATOR` in `add_tagcache()`).
