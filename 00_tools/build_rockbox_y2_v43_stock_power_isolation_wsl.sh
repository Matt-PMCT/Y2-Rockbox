#!/usr/bin/env bash
set -euo pipefail

WINDOWS_REPO="$(cd "$(dirname "$0")/.." && pwd)"
WORK_ROOT="$HOME/work/y2-rockbox"
SRC_COPY="$WORK_ROOT/11_rockbox_android/rockbox-y1"
BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v29"
OUT="$WINDOWS_REPO/12_build_outputs/rockbox-android-y2-v43"

export ANDROID_SDK_PATH="$HOME/android/android-sdk"
export ANDROID_NDK_PATH="$HOME/android/android-ndk-r10e"
export JAVA_HOME="/usr/lib/jvm/java-8-openjdk-amd64"
export PATH="$JAVA_HOME/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:$ANDROID_SDK_PATH/platform-tools:$ANDROID_SDK_PATH/build-tools/19.1.0"
# V43 changes only the Android Java wrapper. Keep the proven native stamp so
# every Rockbox shared library remains byte-identical to V39-V42.
export VERSION="-260715"

if [ ! -f "$BUILD_DIR/Makefile" ] || [ ! -f "$BUILD_DIR/rockbox-full.zip" ]; then
    echo "Missing the proven V29 Rockbox build cache: $BUILD_DIR" >&2
    exit 2
fi

mkdir -p "$WORK_ROOT/11_rockbox_android" "$OUT"
rsync -a --delete "$WINDOWS_REPO/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"
find "$SRC_COPY" -type f \( -name "*.sh" -o -name "configure" -o -name "*.mk" -o -name "*.make" -o -name "*.pl" -o -name "*.pm" \) -print0 | xargs -0 dos2unix -q || true
sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' "$SRC_COPY/tools/configure"

cd "$BUILD_DIR"
rm -f bin/AndroidManifest.xml bin/classes.jar bin/classes.dex bin/_rockbox.apk bin/__rockbox.apk rockbox.apk
rm -rf bin/classes/org/rockbox
make BUILDDATE='-DYEAR=2026 -DMONTH=07 -DDAY=15' apk

cp rockbox.apk "$OUT/rockbox-y2-v43-stock-power-isolation.apk"
cp rockbox-full.zip "$OUT/rockbox-y2-v43-full.zip"

python3 - "$OUT/rockbox-y2-v43-stock-power-isolation.apk" <<'PY'
import sys
import zipfile

apk = sys.argv[1]
required = {
    "classes.dex",
    "lib/armeabi/librockbox.so",
    "lib/armeabi/libmisc.so",
}
with zipfile.ZipFile(apk) as zf:
    names = set(zf.namelist())
missing = sorted(required - names)
if missing:
    raise SystemExit("Missing V43 APK entries: " + ", ".join(missing))
PY

(cd "$OUT" && sha256sum rockbox-y2-v43-stock-power-isolation.apk rockbox-y2-v43-full.zip > SHA256SUMS.txt)
