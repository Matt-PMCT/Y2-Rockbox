#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
P12_VERSION="${P12_VERSION:-v2}"
case "$P12_VERSION" in v2|v3|v4|v5) ;; *) echo "Invalid P12 version" >&2; exit 2 ;; esac
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
P11_FULL="$ROOT/build-intermediates/rockbox-android-y2-beta2-pictureflow-v8/rockbox-y2-beta2-pictureflow-v8-full.zip"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-p12-volume-longpress-$P12_VERSION"
APK_NAME="rockbox-y2-beta2-p12-volume-longpress-$P12_VERSION.apk"
FULL_NAME="rockbox-y2-beta2-p12-volume-longpress-$P12_VERSION-full.zip"

test "$(shasum -a 256 "$P11_FULL" | awk '{print toupper($1)}')" = \
    "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491"

bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p12-volume-longpress-v2"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p12-volume-longpress-v3"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p12-volume-longpress-v4"|\
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-p12-volume-longpress-v5") ;;
    *) echo "Refusing unsafe P12 output path: $OUT" >&2; exit 2 ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$V99_OUT/rockbox-y2-v99-runtime-completion.apk" "$OUT/$APK_NAME"
cp "$P11_FULL" "$OUT/$FULL_NAME"

# Preserve the exact P11 resource archive and replace only the generated APK's
# embedded resource member. P12's functional delta lives in librockbox.so.
python3 - "$OUT/$APK_NAME" "$OUT/$FULL_NAME" "$OUT/p12-unsigned.apk" <<'PY'
import sys
import zipfile
from pathlib import Path

apk_path, full_path, unsigned_path = map(Path, sys.argv[1:4])
resources = full_path.read_bytes()
fixed_time = (2026, 8, 22, 8, 0, 0)
with zipfile.ZipFile(apk_path) as source, zipfile.ZipFile(
        unsigned_path, "w", zipfile.ZIP_DEFLATED) as output:
    for old in source.infolist():
        if old.filename.startswith("META-INF/"):
            continue
        data = resources if old.filename == "lib/armeabi/libmisc.so" else source.read(old.filename)
        info = zipfile.ZipInfo(old.filename, fixed_time)
        info.compress_type = old.compress_type
        info.external_attr = old.external_attr
        info.internal_attr = old.internal_attr
        info.create_system = old.create_system
        output.writestr(info, data)
PY

jarsigner -keystore "$HOME/.android/debug.keystore" \
    -storepass android -keypass android \
    -signedjar "$OUT/p12-signed.apk" "$OUT/p12-unsigned.apk" androiddebugkey \
    -sigalg SHA1withRSA -digestalg SHA1

python3 - "$OUT/p12-signed.apk" "$OUT/p12-signed-normalized.apk" <<'PY'
import sys
import zipfile
from pathlib import Path

source_path, output_path = map(Path, sys.argv[1:3])
with zipfile.ZipFile(source_path) as source, zipfile.ZipFile(
        output_path, "w", zipfile.ZIP_DEFLATED) as output:
    for old in source.infolist():
        info = zipfile.ZipInfo(old.filename, (2026, 8, 22, 8, 5, 0))
        info.compress_type = old.compress_type
        info.external_attr = old.external_attr
        info.internal_attr = old.internal_attr
        info.create_system = old.create_system
        output.writestr(info, source.read(old.filename))
PY

"$ANDROID_SDK_PATH/build-tools/19.1.0/zipalign" -f 4 \
    "$OUT/p12-signed-normalized.apk" "$OUT/$APK_NAME"
jarsigner -verify "$OUT/$APK_NAME" >/dev/null
rm -f "$OUT/p12-unsigned.apk" "$OUT/p12-signed.apk" \
    "$OUT/p12-signed-normalized.apk"

python3 - "$ROOT" "$OUT/$APK_NAME" "$OUT/$FULL_NAME" "$P12_VERSION" <<'PY'
import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path

root, apk_path, full_path = map(Path, sys.argv[1:4])
version = sys.argv[4]
version_code = {"v2": "115", "v3": "116", "v4": "117", "v5": "118"}[version]
manifest = (root / "11_rockbox_android/rockbox-y1/android/AndroidManifest.xml").read_text()
marker = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/Y2Marker.java").read_text()
service = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox/RockboxService.java").read_text()
if f'android:versionCode="{version_code}"' not in manifest or \
        f'android:versionName="1.0-beta2-p12-volume-longpress-{version}"' not in manifest:
    raise SystemExit("P12 Android identity is absent")
if f'BUILD_VERSION = "beta2-p12-volume-longpress-{version}"' not in marker:
    raise SystemExit("P12 marker identity is absent")
if 'Y2_RESOURCE_VERSION = "29"' not in service:
    raise SystemExit("accepted P11 resource identity drifted")
if hashlib.sha256(full_path.read_bytes()).hexdigest().upper() != \
        "AD5C3E365C54A60473122BA58B91F670E35FA5BB7D9E28B92F7973389FA14491":
    raise SystemExit("accepted P11 resources drifted")
with zipfile.ZipFile(apk_path) as apk:
    if apk.testzip() is not None:
        raise SystemExit("P12 APK CRC failed")
    if apk.read("lib/armeabi/libmisc.so") != full_path.read_bytes():
        raise SystemExit("APK and accepted P11 resources differ")
    dex = apk.read("classes.dex")
    native = apk.read("lib/armeabi/librockbox.so")
tokens = [f"beta2-p12-volume-longpress-{version}".encode()]
if version == "v2":
    tokens += [b"SleepVolumeLongPress:dispatch",
               b"SleepVolumeLongPress:suppressed held repeat"]
elif version in ("v3", "v4"):
    tokens += [b"SleepVolumeLongPress:raw-hold dispatch",
               b"org.rockbox.action.Y2_SLEEP_VOLUME_HOLD"]
else:
    tokens += [b"SleepVolumeLongPress:explicit raw-hold dispatch",
               b"Y2SleepVolumeHoldReceiver"]
for token in tokens:
    if token not in dex:
        raise SystemExit(f"compiled P12 identity absent: {token!r}")
for token in (b"volume_longpress_handle", b"volume_longpress_reset",
              b"Volume Long-Press Track Skip"):
    if token not in native:
        raise SystemExit(f"compiled P12 native token absent: {token!r}")
subprocess.run(["python3", str(root / "00_tools/validate_beta2_p05_volume_longpress.py")],
               check=True)
if version == "v2":
    subprocess.run(["python3", str(root / "00_tools/validate_beta2_p12_sleep_volume_longpress.py")],
                   check=True)
elif version == "v5":
    subprocess.run(["python3", str(root / "00_tools/validate_beta2_p12_explicit_volume_hold.py")],
                   check=True)
else:
    subprocess.run(["python3", str(root / "00_tools/validate_beta2_p12_raw_volume_hold.py")],
                   check=True)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

print("P12 APK SHA-256:", digest(apk_path))
print("Accepted P11 resources SHA-256:", digest(full_path))
PY

(cd "$OUT" && sha256sum "$APK_NAME" "$FULL_NAME" > SHA256SUMS.txt)
echo "Built P12 Android payload: $OUT/$APK_NAME"
