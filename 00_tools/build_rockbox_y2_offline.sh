#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BUILD_DIR="$ROOT/12_build_outputs/rockbox-android-y2-build"

export ANDROID_SDK_PATH="$ROOT/00_tools/android-sdk"
export ANDROID_NDK_PATH="$ROOT/00_tools/android-ndk-r10e"
export PATH="$ANDROID_NDK_PATH/prebuilt/windows-x86_64/bin:$PATH"

rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

# Android target 201, landscape 800x480 to match the physical Y2 orientation.
printf '201\n800\n480\n' | "$ROOT/11_rockbox_android/rockbox-y1/tools/configure"

make
make zip
make apk
