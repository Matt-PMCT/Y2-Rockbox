#!/usr/bin/env bash
set -euo pipefail

WINDOWS_REPO="$(cd "$(dirname "$0")/.." && pwd)"
WORK_ROOT="$HOME/work/y2-rockbox"
SRC_COPY="$WORK_ROOT/11_rockbox_android/rockbox-y1"
BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build"

export ANDROID_SDK_PATH="$HOME/android/android-sdk"
export ANDROID_NDK_PATH="$HOME/android/android-ndk-r10e"
export JAVA_HOME="/usr/lib/jvm/java-8-openjdk-amd64"
export PATH="$JAVA_HOME/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$ANDROID_SDK_PATH/platform-tools:$ANDROID_SDK_PATH/build-tools/19.1.0"

echo "== Stage patched Rockbox source into Linux-local workspace =="
mkdir -p "$WORK_ROOT/11_rockbox_android" "$WORK_ROOT/12_build_outputs"
rsync -a --delete "$WINDOWS_REPO/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"

echo "== Normalize scripts and Linux NDK host setting in workspace copy =="
find "$SRC_COPY" -type f \( -name "*.sh" -o -name "configure" -o -name "*.mk" -o -name "*.pl" -o -name "*.pm" \) -print0 | xargs -0 dos2unix -q || true
sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' "$SRC_COPY/tools/configure"

echo "== Toolchain =="
make --version | head -1
gcc --version | head -1
java -version 2>&1 | head -1
echo "ANDROID_SDK_PATH=$ANDROID_SDK_PATH"
echo "ANDROID_NDK_PATH=$ANDROID_NDK_PATH"

echo "== Configure and build =="
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

# Android target 201, landscape 800x480 to match the physical Y2 orientation.
printf '201\n800\n480\n' | "$SRC_COPY/tools/configure"

make
make zip
make apk

echo "== Build outputs =="
find "$BUILD_DIR" -maxdepth 3 -type f \( -name "*.apk" -o -name "*.zip" \) -print -exec ls -lh {} \;
