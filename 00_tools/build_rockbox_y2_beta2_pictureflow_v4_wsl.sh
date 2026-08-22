#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-pictureflow-v4"
APK_NAME="rockbox-y2-beta2-pictureflow-v4.apk"
FULL_NAME="rockbox-y2-beta2-pictureflow-v4-full.zip"

bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-pictureflow-v4") ;;
    *) echo "Refusing unsafe PictureFlow V4 output path: $OUT" >&2; exit 2 ;;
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
source = (root / "11_rockbox_android/rockbox-y1/apps/plugins/pictureflow"
          / "pictureflow.c").read_text(encoding="utf-8")
manifest = (root / "11_rockbox_android/rockbox-y1/android"
            / "AndroidManifest.xml").read_text(encoding="utf-8")
marker = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
          / "Y2Marker.java").read_text(encoding="utf-8")

required = (
    "#define CACHE_VERSION 6", "#define PFRAW_MAGIC",
    "bmph.crc32 = rb->crc_32", "load_albumart_on_demand",
    "visible_slides_resident", "free_all_slide_prio(pf_cfg.num_slides)",
    "rb->queue_remove_from_head(&thread_q, EV_WAKEUP)",
    "pictureflow-cache-v1.log", "build=beta2-p11-pictureflow-v4",
    "atomic_replace_fallbacks", "empty_slide_memory_fallbacks",
    "if (!rb->file_exists(filename) || rb->remove(filename) < 0",
    "hid = alloc_bitmap_slide(&aa_cache.input_bmp, 0)",
)
missing = [token for token in required if token not in source]
if missing:
    raise SystemExit(f"PictureFlow V4 source anchor absent: {missing}")
if 'android:versionCode="109"' not in manifest or \
        'android:versionName="1.0-beta2-p11-pictureflow-v4"' not in manifest:
    raise SystemExit("PictureFlow V4 Android identity is absent")
if 'BUILD_VERSION = "beta2-p11-pictureflow-v4"' not in marker:
    raise SystemExit("PictureFlow V4 marker identity is absent")

with zipfile.ZipFile(apk_path) as apk, zipfile.ZipFile(full_path) as full:
    if apk.testzip() is not None or full.testzip() is not None:
        raise SystemExit("PictureFlow V4 APK/resource CRC failed")
    resources = apk.read("lib/armeabi/libmisc.so")
    if resources != full_path.read_bytes():
        raise SystemExit("APK and full-resource archives differ")
    dex = apk.read("classes.dex")
    plugin = full.read(".rockbox/rocks/demos/pictureflow.rock")
for token in (b"beta2-p11-pictureflow-v4", b"pictureflow-cache-v1.log",
              b"atomic_replace_fallbacks", b"empty_slide_memory_fallbacks"):
    if token not in dex + plugin:
        raise SystemExit(f"compiled PictureFlow V4 token absent: {token!r}")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

print("PictureFlow V4 APK SHA-256:", digest(apk_path))
print("PictureFlow V4 resources SHA-256:", digest(full_path))
PY

(cd "$OUT" && sha256sum "$APK_NAME" "$FULL_NAME" > SHA256SUMS.txt)
echo "Built V4 PictureFlow Android payload: $OUT/$APK_NAME"
