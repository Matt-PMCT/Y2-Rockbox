#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
BASE_OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-bluetooth-v2"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-pictureflow-v1"
APK_NAME="rockbox-y2-beta2-pictureflow-v1.apk"
FULL_NAME="rockbox-y2-beta2-pictureflow-v1-full.zip"

bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-pictureflow-v1") ;;
    *)
        echo "Refusing unsafe PictureFlow V1 output path: $OUT" >&2
        exit 2
        ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$V99_OUT/rockbox-y2-v99-runtime-completion.apk" "$OUT/$APK_NAME"
cp "$V99_OUT/rockbox-y2-v99-full.zip" "$OUT/$FULL_NAME"

python3 - "$ROOT" "$OUT/$APK_NAME" "$OUT/$FULL_NAME" <<'PY'
import hashlib
import io
import sys
import zipfile
from pathlib import Path

root, apk_path, full_path = map(Path, sys.argv[1:4])
base_apk = (root / "build-intermediates/rockbox-android-y2-beta2-bluetooth-v2"
            / "rockbox-y2-beta2-bluetooth-v2.apk")
base_full = (root / "build-intermediates/rockbox-android-y2-beta2-bluetooth-v2"
             / "rockbox-y2-beta2-bluetooth-v2-full.zip")
source = (root / "11_rockbox_android/rockbox-y1/apps/plugins/pictureflow"
          / "pictureflow.c").read_text(encoding="utf-8")
manifest = (root / "11_rockbox_android/rockbox-y1/android"
            / "AndroidManifest.xml").read_text(encoding="utf-8")
marker = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
          / "Y2Marker.java").read_text(encoding="utf-8")

required_source = (
    "#define CACHE_VERSION 6",
    "#define PFRAW_MAGIC",
    "bmph.crc32 = rb->crc_32",
    "load_albumart_on_demand",
    "visible_slides_resident",
    "free_all_slide_prio(pf_cfg.num_slides)",
    "buf_ctx_lock();",
    "pictureflow-cache-v1.log",
)
missing = [token for token in required_source if token not in source]
if missing:
    raise SystemExit(f"PictureFlow V1 source anchor absent: {missing}")
if 'android:versionCode="108"' not in manifest or \
        'android:versionName="1.0-beta2-08-pictureflow-v1"' not in manifest:
    raise SystemExit("PictureFlow V1 Android identity is absent")
if 'BUILD_VERSION = "beta2-08-pictureflow-v1"' not in marker:
    raise SystemExit("PictureFlow V1 marker identity is absent")

with zipfile.ZipFile(base_apk) as old, zipfile.ZipFile(apk_path) as new:
    if old.testzip() is not None or new.testzip() is not None:
        raise SystemExit("PictureFlow V1 APK CRC failed")
    names = {name for name in set(old.namelist()) | set(new.namelist())
             if not name.startswith("META-INF/")}
    changed = sorted(name for name in names if old.read(name) != new.read(name))
    expected = ["AndroidManifest.xml", "classes.dex", "lib/armeabi/libmisc.so"]
    if changed != expected:
        raise SystemExit(f"unexpected PictureFlow V1 APK delta: {changed}")
    dex = new.read("classes.dex")
    if b"beta2-08-pictureflow-v1" not in dex:
        raise SystemExit("PictureFlow V1 compiled identity is absent")
    old_native = {name: old.read(name) for name in old.namelist()
                  if name.startswith("lib/armeabi/") and name.endswith(".so")
                  and name != "lib/armeabi/libmisc.so"}
    new_native = {name: new.read(name) for name in new.namelist()
                  if name.startswith("lib/armeabi/") and name.endswith(".so")
                  and name != "lib/armeabi/libmisc.so"}
    if old_native != new_native:
        raise SystemExit("PictureFlow V1 changed accepted core/codec libraries")
    nested_resources = new.read("lib/armeabi/libmisc.so")

plugin_member = ".rockbox/rocks/demos/pictureflow.rock"
with zipfile.ZipFile(base_full) as old, zipfile.ZipFile(full_path) as new:
    if old.testzip() is not None or new.testzip() is not None:
        raise SystemExit("PictureFlow V1 resource ZIP CRC failed")
    names = sorted(set(old.namelist()) | set(new.namelist()))
    changed = [name for name in names if old.read(name) != new.read(name)]
    if changed != [plugin_member]:
        raise SystemExit(f"unexpected PictureFlow V1 resource delta: {changed}")
    plugin = new.read(plugin_member)
    if old.read(plugin_member) == plugin:
        raise SystemExit("PictureFlow V1 plugin payload did not change")

with zipfile.ZipFile(io.BytesIO(nested_resources)) as nested:
    if nested.read(plugin_member) != plugin:
        raise SystemExit("APK and full-resource PictureFlow plugins differ")
for token in (b"beta2-08-pictureflow-v1", b"pictureflow-cache-v1.log"):
    if token not in plugin:
        raise SystemExit(f"compiled PictureFlow V1 token absent: {token!r}")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

print("PictureFlow V1 APK delta: identity plus libmisc resource archive")
print("PictureFlow V1 resource delta: pictureflow.rock only")
print("APK SHA-256:", digest(apk_path))
print("Resources SHA-256:", digest(full_path))
PY

(cd "$OUT" && sha256sum "$APK_NAME" "$FULL_NAME" > SHA256SUMS.txt)
echo "Built isolated PictureFlow V1 Android payload: $OUT/$APK_NAME"
