#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE_ROOT="$(cd "$ROOT/../../../.." && pwd)"
V88_PACKAGE="$SOURCE_ROOT/14_test_builds/FLASHABLE_BUILDS/y2-v88-route-readback-repair-innioasis-full.zip"
TOOLS_ROOT="$SOURCE_ROOT/13_external_tools"
BASE="$ROOT/build-intermediates/v92-local-baseline"
STABLE_APK="$ROOT/12_build_outputs/rockbox-android-y2-v65/rockbox-y2-v65-android-unplug-reassert.apk"
BASE_FULL="$ROOT/build-intermediates/rockbox-android-y2-v81-continuous-handoff/rockbox-y2-v81-full.zip"
BASE_RAW="$ROOT/build-intermediates/y2-rockbox-system-prototype-v81-continuous-handoff/system.raw.img"
SIM2IMG="$TOOLS_ROOT/android-sdk-libsparse-utils/local/bin/simg2img"
LIBSPARSE_LIB="$TOOLS_ROOT/android-sdk-libsparse-utils/local/lib"

for required in "$V88_PACKAGE" "$SIM2IMG"; do
    test -f "$required" || {
        echo "Missing V92 baseline input: $required" >&2
        exit 2
    }
done

mkdir -p "$BASE" "$(dirname "$STABLE_APK")" \
    "$(dirname "$BASE_FULL")" "$(dirname "$BASE_RAW")"

if ! test -s "$BASE/Rockbox.v88.apk" \
        || ! test -s "$BASE/rockbox-full.zip" \
        || ! test -s "$BASE/system.raw.img"; then
python3 - "$V88_PACKAGE" "$BASE/system.img" <<'PY'
import sys
import zipfile

package, output = sys.argv[1:3]
with zipfile.ZipFile(package) as archive:
    if archive.testzip() is not None:
        raise SystemExit("V88 baseline package failed CRC")
    with archive.open("system.img") as source, open(output, "wb") as target:
        while True:
            block = source.read(1024 * 1024)
            if not block:
                break
            target.write(block)
PY

LD_LIBRARY_PATH="$LIBSPARSE_LIB" "$SIM2IMG" \
    "$BASE/system.img" "$BASE/system.raw.img"
(
    cd "$BASE"
    debugfs -R "dump /app/Rockbox.apk Rockbox.v88.apk" system.raw.img
)

python3 - "$BASE/Rockbox.v88.apk" "$BASE/rockbox-full.zip" <<'PY'
import sys
import zipfile

apk, output = sys.argv[1:3]
with zipfile.ZipFile(apk) as archive:
    if archive.testzip() is not None:
        raise SystemExit("V88 baseline APK failed CRC")
    payload = archive.read("lib/armeabi/libmisc.so")
with open(output, "wb") as target:
    target.write(payload)
with zipfile.ZipFile(output) as resources:
    if resources.testzip() is not None:
        raise SystemExit("V88 Rockbox resource ZIP failed CRC")
PY
fi

test -s "$STABLE_APK" ||
    cp "$BASE/Rockbox.v88.apk" "$STABLE_APK"
test -s "$BASE_FULL" ||
    cp "$BASE/rockbox-full.zip" "$BASE_FULL"
test -s "$BASE_RAW" ||
    cp "$BASE/system.raw.img" "$BASE_RAW"

sha256sum "$V88_PACKAGE" "$BASE/Rockbox.v88.apk" \
    "$BASE/rockbox-full.zip" "$BASE/system.raw.img" \
    > "$BASE/SHA256SUMS.txt"
echo "Prepared V92 local baselines under $BASE"
