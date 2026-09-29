#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
P14_VARIANT="${Y2_P14_VARIANT:-v1}"
case "$P14_VARIANT" in
    v1)
        BUILD_ID="beta2-p14-boot-presentation-v1"
        VERSION_CODE="119"
        ;;
    v2)
        BUILD_ID="beta2-p14-boot-presentation-v2"
        VERSION_CODE="120"
        ;;
    v3)
        BUILD_ID="beta2-p14-boot-presentation-v3"
        VERSION_CODE="121"
        ;;
    v4)
        BUILD_ID="beta2-p14-boot-presentation-v4"
        VERSION_CODE="122"
        ;;
    v5)
        BUILD_ID="beta2-p14-boot-presentation-v5"
        VERSION_CODE="123"
        ;;
    v6)
        BUILD_ID="beta2-p14-boot-presentation-v6"
        VERSION_CODE="124"
        ;;
    v7)
        BUILD_ID="beta2-p14-boot-presentation-v7"
        VERSION_CODE="125"
        ;;
    v8)
        BUILD_ID="beta2-p14-boot-presentation-v8"
        VERSION_CODE="126"
        ;;
    p17)
        BUILD_ID="beta2-p17-centre-context-v1"
        VERSION_CODE="127"
        ;;
    v25fm)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v1"
        VERSION_CODE="128"
        ;;
    v25fm2)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v2"
        VERSION_CODE="129"
        ;;
    v25fm3)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v3"
        VERSION_CODE="130"
        ;;
    v25fm4)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v4"
        VERSION_CODE="131"
        ;;
    v25fm5)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v5"
        VERSION_CODE="132"
        ;;
    v25fm6)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v6"
        VERSION_CODE="133"
        ;;
    v25fm7)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v7"
        VERSION_CODE="134"
        ;;
    v25fm8)
        BUILD_ID="beta-v2.5-fm-stock-3.2.0-v8"
        VERSION_CODE="135"
        ;;
    v25darkrc1)
        BUILD_ID="beta-v2.5-stock-3.2.0-dark-default-rc1"
        VERSION_CODE="137"
        ;;
    *) echo "Unsupported P14 Android variant: $P14_VARIANT" >&2; exit 2 ;;
esac
OUT="$ROOT/build-intermediates/rockbox-android-y2-$BUILD_ID"
APK_NAME="rockbox-y2-$BUILD_ID.apk"
FULL_NAME="rockbox-y2-$BUILD_ID-full.zip"
ACCEPTED_P12_FULL="/workspace/accepted-p12/rockbox-y2-beta2-p12-volume-longpress-v5-full.zip"
ACCEPTED_P12_FULL_SHA256="ad5c3e365c54a60473122ba58b91f670e35fa5bb7d9e28b92f7973389fa14491"
NDK_BIN="$ANDROID_NDK_PATH/toolchains/arm-linux-androideabi-4.9/prebuilt/linux-x86_64/bin"
SYSROOT="$ANDROID_NDK_PATH/platforms/android-19/arch-arm"
MONITOR="$OUT/y2_volume_hold"

test "$(sha256sum "$ACCEPTED_P12_FULL" | awk '{print $1}')" = \
    "$ACCEPTED_P12_FULL_SHA256"
bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v1"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v2"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v3"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v4"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v5"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v6"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v7"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p14-boot-presentation-v8"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p17-centre-context-v1"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v1"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v2"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v3"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v4"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v5"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v6"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v7"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-fm-stock-3.2.0-v8"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta-v2.5-stock-3.2.0-dark-default-rc1") ;;
    *) echo "Refusing unsafe P14 Android output path: $OUT" >&2; exit 2 ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$V99_OUT/rockbox-y2-v99-runtime-completion.apk" "$OUT/p14-source.apk"
cp "$ACCEPTED_P12_FULL" "$OUT/$FULL_NAME"

# Preserve the exact physically accepted P12 Rockbox resource archive while
# retaining every freshly compiled P14 Java/native member.
python3 - "$OUT/p14-source.apk" "$OUT/$FULL_NAME" "$OUT/p14-unsigned.apk" <<'PY'
import sys
import zipfile
from pathlib import Path

source_path, full_path, output_path = map(Path, sys.argv[1:4])
resources = full_path.read_bytes()
fixed_time = (2026, 8, 27, 8, 0, 0)
with zipfile.ZipFile(source_path) as source, zipfile.ZipFile(
        output_path, "w", zipfile.ZIP_DEFLATED) as output:
    for old in source.infolist():
        if old.filename.startswith("META-INF/"):
            continue
        data = resources if old.filename == "lib/armeabi/libmisc.so" \
            else source.read(old.filename)
        info = zipfile.ZipInfo(old.filename, fixed_time)
        info.compress_type = old.compress_type
        info.external_attr = old.external_attr
        info.internal_attr = old.internal_attr
        info.create_system = old.create_system
        output.writestr(info, data)
PY

jarsigner -keystore "$HOME/.android/debug.keystore" \
    -storepass android -keypass android \
    -signedjar "$OUT/p14-signed.apk" "$OUT/p14-unsigned.apk" androiddebugkey \
    -sigalg SHA1withRSA -digestalg SHA1

python3 - "$OUT/p14-signed.apk" "$OUT/p14-signed-normalized.apk" <<'PY'
import sys
import zipfile
from pathlib import Path

source_path, output_path = map(Path, sys.argv[1:3])
with zipfile.ZipFile(source_path) as source, zipfile.ZipFile(
        output_path, "w", zipfile.ZIP_DEFLATED) as output:
    for old in source.infolist():
        info = zipfile.ZipInfo(old.filename, (2026, 8, 27, 8, 5, 0))
        info.compress_type = old.compress_type
        info.external_attr = old.external_attr
        info.internal_attr = old.internal_attr
        info.create_system = old.create_system
        output.writestr(info, source.read(old.filename))
PY

"$ANDROID_SDK_PATH/build-tools/19.1.0/zipalign" -f 4 \
    "$OUT/p14-signed-normalized.apk" "$OUT/$APK_NAME"
jarsigner -verify "$OUT/$APK_NAME" >/dev/null

"$NDK_BIN/arm-linux-androideabi-gcc" \
    --sysroot="$SYSROOT" -march=armv7-a -mfloat-abi=softfp \
    -Os -fPIE -pie -Wall -Wextra -Werror \
    "$ROOT/00_tools/y2_volume_hold_monitor_v5.c" -o "$MONITOR"
"$NDK_BIN/arm-linux-androideabi-strip" "$MONITOR"
chmod 0755 "$MONITOR"

python3 - "$ROOT" "$OUT/$APK_NAME" "$OUT/$FULL_NAME" "$MONITOR" \
    "$BUILD_ID" "$VERSION_CODE" <<'PY'
import hashlib
import sys
import zipfile
from pathlib import Path

root, apk_path, full_path, monitor = map(Path, sys.argv[1:5])
build_id, version_code = sys.argv[5:7]
manifest = (root / "11_rockbox_android/rockbox-y1/android/AndroidManifest.xml").read_text()
marker = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2Marker.java").read_text()
main = (root / "11_rockbox_android/rockbox-y1/apps/main.c").read_text()
service = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxService.java").read_text()
provider = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2BootRouteProvider.java").read_text()
if ('android:versionCode="%s"' % version_code) not in manifest or \
        ('android:versionName="1.0-%s"' % build_id) not in manifest:
    raise SystemExit("P14 Android identity is absent")
if ('BUILD_VERSION = "%s"' % build_id) not in marker:
    raise SystemExit("P14 marker identity is absent")
for token in ("android_rockbox_title_ready();", "notifyRockboxTitleReady",
              "TITLE_READY_URI", "TITLE_READY_SIGNAL"):
    if token not in main + service + provider:
        raise SystemExit("P14 title handoff source token absent: " + token)
with zipfile.ZipFile(apk_path) as apk:
    if apk.testzip() is not None:
        raise SystemExit("P14 APK CRC failed")
    if apk.read("lib/armeabi/libmisc.so") != full_path.read_bytes():
        raise SystemExit("P14 APK resources differ from accepted P12")
    dex = apk.read("classes.dex")
    native = apk.read("lib/armeabi/librockbox.so")
for token in (build_id.encode(), b"title_ready", b"notifyRockboxTitleReady",
              b"SleepVolumeLongPress:explicit raw-hold dispatch"):
    if token not in dex:
        raise SystemExit("compiled P14 Java token absent: %r" % (token,))
for token in (b"android_rockbox_title_ready", b"volume_longpress_handle",
              b"volume_longpress_reset"):
    if token not in native:
        raise SystemExit("compiled P14 native token absent: %r" % (token,))
if monitor.read_bytes()[:4] != b"\x7fELF":
    raise SystemExit("P14 volume monitor is not ELF")
print("P14 APK SHA-256:", hashlib.sha256(apk_path.read_bytes()).hexdigest())
print("Accepted P12 resources SHA-256:", hashlib.sha256(full_path.read_bytes()).hexdigest())
print("P14 volume monitor SHA-256:", hashlib.sha256(monitor.read_bytes()).hexdigest())
PY

rm -f "$OUT/p14-source.apk" "$OUT/p14-unsigned.apk" \
    "$OUT/p14-signed.apk" "$OUT/p14-signed-normalized.apk"
(cd "$OUT" && sha256sum "$APK_NAME" "$FULL_NAME" y2_volume_hold > SHA256SUMS.txt)
echo "Built P14 Android payload: $OUT/$APK_NAME"
