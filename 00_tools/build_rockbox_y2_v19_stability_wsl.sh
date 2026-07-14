#!/usr/bin/env bash
set -euo pipefail

WINDOWS_REPO="$(cd "$(dirname "$0")/.." && pwd)"
WORK_ROOT="$HOME/work/y2-rockbox"
SRC_COPY="$WORK_ROOT/11_rockbox_android/rockbox-y1"
BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v19"
WINDOWS_ARTIFACT_DIR="$WINDOWS_REPO/12_build_outputs/rockbox-android-y2-v19"
ICLASSIC_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_v1.2_360p"
SQUARE_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p"

export ANDROID_SDK_PATH="$HOME/android/android-sdk"
export ANDROID_NDK_PATH="$HOME/android/android-ndk-r10e"
export JAVA_HOME="/usr/lib/jvm/java-8-openjdk-amd64"
export PATH="$JAVA_HOME/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$ANDROID_SDK_PATH/platform-tools:$ANDROID_SDK_PATH/build-tools/19.1.0"

if [ ! -f "$ICLASSIC_THEME_DIR/.rockbox/themes/iClassic.cfg" ]; then
    echo "Missing iClassic theme at $ICLASSIC_THEME_DIR" >&2
    echo "Expected the y1-community/themes sparse checkout from the V16 notes." >&2
    exit 2
fi

if [ ! -f "$SQUARE_THEME_DIR/.rockbox/themes/iClassic-MOD.cfg" ]; then
    echo "Missing iClassic Square Reworked theme at $SQUARE_THEME_DIR" >&2
    echo "Expected the y1-community/themes sparse checkout from the V19 notes." >&2
    exit 2
fi

echo "== Stage patched Rockbox source into Linux-local workspace =="
mkdir -p "$WORK_ROOT/11_rockbox_android" "$WORK_ROOT/12_build_outputs" "$WINDOWS_ARTIFACT_DIR"
rsync -a --delete "$WINDOWS_REPO/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"

echo "== Normalize scripts and Linux NDK host setting in workspace copy =="
find "$SRC_COPY" -type f \( -name "*.sh" -o -name "configure" -o -name "*.mk" -o -name "*.make" -o -name "*.pl" -o -name "*.pm" \) -print0 | xargs -0 dos2unix -q || true
sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' "$SRC_COPY/tools/configure"

echo "== Configure and build V19 stability prototype =="
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

printf '201\n480\n360\n' | "$SRC_COPY/tools/configure"

make
make fullzip

echo "== Overlay iClassic themes into rockbox-full.zip before APK packaging =="
(cd "$ICLASSIC_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$SQUARE_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)

make apk

echo "== Copy V19 artifacts back to Windows workspace =="
cp "$BUILD_DIR/rockbox.apk" "$WINDOWS_ARTIFACT_DIR/rockbox-y2-v19-stability.apk"
cp "$BUILD_DIR/rockbox-full.zip" "$WINDOWS_ARTIFACT_DIR/rockbox-y2-v19-stability.zip"
cp "$BUILD_DIR/rockbox-full.zip" "$WINDOWS_ARTIFACT_DIR/rockbox-y2-v19-stability-full.zip"
cp "$BUILD_DIR/autoconf.h" "$WINDOWS_ARTIFACT_DIR/autoconf-v19.h"
(cd "$WINDOWS_ARTIFACT_DIR" && sha256sum \
    rockbox-y2-v19-stability.apk \
    rockbox-y2-v19-stability.zip \
    rockbox-y2-v19-stability-full.zip \
    > SHA256SUMS.txt)
