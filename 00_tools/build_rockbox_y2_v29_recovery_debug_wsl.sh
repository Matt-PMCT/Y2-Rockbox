#!/usr/bin/env bash
set -euo pipefail

WINDOWS_REPO="$(cd "$(dirname "$0")/.." && pwd)"
WORK_ROOT="$HOME/work/y2-rockbox"
SRC_COPY="$WORK_ROOT/11_rockbox_android/rockbox-y1"
BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v29"
WINDOWS_ARTIFACT_DIR="$WINDOWS_REPO/12_build_outputs/rockbox-android-y2-v29"
ICLASSIC_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_v1.2_360p"
SQUARE_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/iClassic_Square_Reworked_360p"
SNAZZ3_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/SNAZZ3_360p"
PODONE_THEME_DIR="$WINDOWS_REPO/13_external_tools/y1-community-themes/PodOne_360p"

export ANDROID_SDK_PATH="$HOME/android/android-sdk"
export ANDROID_NDK_PATH="$HOME/android/android-ndk-r10e"
export JAVA_HOME="/usr/lib/jvm/java-8-openjdk-amd64"
export PATH="$JAVA_HOME/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$ANDROID_SDK_PATH/platform-tools:$ANDROID_SDK_PATH/build-tools/19.1.0"

for required in \
    "$ICLASSIC_THEME_DIR/.rockbox/themes/iClassic.cfg" \
    "$SQUARE_THEME_DIR/.rockbox/themes/iClassic-MOD.cfg" \
    "$SNAZZ3_THEME_DIR/.rockbox/themes/SNAZZ3.cfg" \
    "$PODONE_THEME_DIR/.rockbox/themes/PodOne.cfg"; do
    if [ ! -f "$required" ]; then
        echo "Missing required v29 theme file: $required" >&2
        exit 2
    fi
done

echo "== Stage patched Rockbox source into Linux-local workspace =="
mkdir -p "$WORK_ROOT/11_rockbox_android" "$WORK_ROOT/12_build_outputs" "$WINDOWS_ARTIFACT_DIR"
rsync -a --delete "$WINDOWS_REPO/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"

echo "== Normalize scripts and Linux NDK host setting in workspace copy =="
find "$SRC_COPY" -type f \( -name "*.sh" -o -name "configure" -o -name "*.mk" -o -name "*.make" -o -name "*.pl" -o -name "*.pm" \) -print0 | xargs -0 dos2unix -q || true
sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' "$SRC_COPY/tools/configure"

echo "== Configure and build v29 recovery debug prototype =="
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

printf '201\n480\n360\n' | "$SRC_COPY/tools/configure"

make
make fullzip

echo "== Overlay community themes into rockbox-full.zip before APK packaging =="
(cd "$ICLASSIC_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$SQUARE_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$SNAZZ3_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)
(cd "$PODONE_THEME_DIR" && zip -q -r "$BUILD_DIR/rockbox-full.zip" .rockbox)

echo "== Validate v29 resource zip theme contents =="
python3 - "$BUILD_DIR/rockbox-full.zip" <<'PY'
import sys
import zipfile

zip_path = sys.argv[1]
required = [
    ".rockbox/themes/MacClassic.cfg",
    ".rockbox/themes/MacClassic-Dark.cfg",
    ".rockbox/themes/iClassic-MOD.cfg",
    ".rockbox/wps/iClassic-MOD.wps",
    ".rockbox/wps/iClassic-MOD.sbs",
    ".rockbox/themes/iClassic.cfg",
    ".rockbox/wps/iClassic.wps",
    ".rockbox/themes/PodOne.cfg",
    ".rockbox/wps/PodOne.wps",
    ".rockbox/themes/SNAZZ3.cfg",
    ".rockbox/wps/SNAZZ3.wps",
    ".rockbox/rocks/demos/pictureflow.rock",
]
with zipfile.ZipFile(zip_path) as zf:
    names = set(zf.namelist())
missing = [name for name in required if name not in names]
if missing:
    raise SystemExit("Missing v29 resource zip entries: " + ", ".join(missing))
PY

make apk

echo "== Copy v29 artifacts back to Windows workspace =="
cp "$BUILD_DIR/rockbox.apk" "$WINDOWS_ARTIFACT_DIR/rockbox-y2-v29-recovery-debug.apk"
cp "$BUILD_DIR/rockbox-full.zip" "$WINDOWS_ARTIFACT_DIR/rockbox-y2-v29-recovery-debug.zip"
cp "$BUILD_DIR/rockbox-full.zip" "$WINDOWS_ARTIFACT_DIR/rockbox-y2-v29-recovery-debug-full.zip"
cp "$BUILD_DIR/autoconf.h" "$WINDOWS_ARTIFACT_DIR/autoconf-v29.h"
(cd "$WINDOWS_ARTIFACT_DIR" && sha256sum \
    rockbox-y2-v29-recovery-debug.apk \
    rockbox-y2-v29-recovery-debug.zip \
    rockbox-y2-v29-recovery-debug-full.zip \
    > SHA256SUMS.txt)
