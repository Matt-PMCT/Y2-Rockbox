#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-pictureflow-v8"
APK_NAME="rockbox-y2-beta2-pictureflow-v8.apk"
FULL_NAME="rockbox-y2-beta2-pictureflow-v8-full.zip"

bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-pictureflow-v8") ;;
    *) echo "Refusing unsafe PictureFlow V8 output path: $OUT" >&2; exit 2 ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$V99_OUT/rockbox-y2-v99-runtime-completion.apk" "$OUT/$APK_NAME"
cp "$V99_OUT/rockbox-y2-v99-full.zip" "$OUT/$FULL_NAME"

# V99's compatibility packager intentionally carries forward its accepted
# resource ZIP. Replace only PictureFlow's missing-art bitmap, then re-sign the
# APK so the V8 candidate and its standalone resource archive are identical.
python3 - "$ROOT" "$OUT/$APK_NAME" "$OUT/$FULL_NAME" "$OUT/v8-unsigned.apk" <<'PY'
import io
import sys
import zipfile
from pathlib import Path

root, apk_path, full_path, unsigned_path = map(Path, sys.argv[1:5])
member = ".rockbox/rocks/demos/pictureflow_emptyslide.bmp"
source_bmp = (root / "11_rockbox_android/rockbox-y1/apps/plugins/bitmaps/native"
              / "pictureflow_emptyslide.100x100x16.bmp").read_bytes()
fixed_time = (2026, 8, 22, 6, 0, 0)

with zipfile.ZipFile(full_path) as source:
    resources = {info.filename: (info, source.read(info.filename))
                 for info in source.infolist()}
if member not in resources:
    raise SystemExit("PictureFlow missing-art resource member is absent")
old_info, _ = resources[member]
resources[member] = (old_info, source_bmp)
resource_output = io.BytesIO()
with zipfile.ZipFile(resource_output, "w", zipfile.ZIP_DEFLATED) as output:
    for name in sorted(resources):
        info_old, data = resources[name]
        info = zipfile.ZipInfo(name, fixed_time)
        info.compress_type = info_old.compress_type
        info.external_attr = info_old.external_attr
        info.internal_attr = info_old.internal_attr
        info.create_system = info_old.create_system
        output.writestr(info, data)
full_path.write_bytes(resource_output.getvalue())

with zipfile.ZipFile(apk_path) as source, zipfile.ZipFile(
        unsigned_path, "w", zipfile.ZIP_DEFLATED) as output:
    for info_old in source.infolist():
        if info_old.filename.startswith("META-INF/"):
            continue
        data = (resource_output.getvalue()
                if info_old.filename == "lib/armeabi/libmisc.so"
                else source.read(info_old.filename))
        info = zipfile.ZipInfo(info_old.filename, fixed_time)
        info.compress_type = info_old.compress_type
        info.external_attr = info_old.external_attr
        info.internal_attr = info_old.internal_attr
        info.create_system = info_old.create_system
        output.writestr(info, data)
PY

jarsigner -keystore "$HOME/.android/debug.keystore" \
    -storepass android -keypass android \
    -signedjar "$OUT/v8-signed.apk" "$OUT/v8-unsigned.apk" androiddebugkey \
    -sigalg SHA1withRSA -digestalg SHA1

python3 - "$OUT/v8-signed.apk" "$OUT/v8-signed-normalized.apk" <<'PY'
import sys
import zipfile
from pathlib import Path

source_path, output_path = map(Path, sys.argv[1:3])
with zipfile.ZipFile(source_path) as source, zipfile.ZipFile(
        output_path, "w", zipfile.ZIP_DEFLATED) as output:
    for info_old in source.infolist():
        info = zipfile.ZipInfo(info_old.filename, (2026, 8, 22, 6, 5, 0))
        info.compress_type = info_old.compress_type
        info.external_attr = info_old.external_attr
        info.internal_attr = info_old.internal_attr
        info.create_system = info_old.create_system
        output.writestr(info, source.read(info_old.filename))
PY

"$ANDROID_SDK_PATH/build-tools/19.1.0/zipalign" -f 4 \
    "$OUT/v8-signed-normalized.apk" "$OUT/$APK_NAME"
jarsigner -verify "$OUT/$APK_NAME" >/dev/null
rm -f "$OUT/v8-unsigned.apk" "$OUT/v8-signed.apk" \
    "$OUT/v8-signed-normalized.apk"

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
service = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
           / "RockboxService.java").read_text(encoding="utf-8")
android_config = (root / "11_rockbox_android/rockbox-y1/firmware/export/config"
                  / "android.h").read_text(encoding="utf-8")
empty_slide = (root / "11_rockbox_android/rockbox-y1/apps/plugins/bitmaps/native"
               / "pictureflow_emptyslide.100x100x16.bmp").read_bytes()

# A 32-bit 192x192 BMP makes Rockbox reserve an additional alpha plane and
# exceeds PictureFlow's slide buffer. Keep the supplied pixels opaque and use
# a decoder-safe 24-bit Windows BMP instead.
if empty_slide[:2] != b"BM":
    raise SystemExit("PictureFlow V8 missing-art resource is not a BMP")
width = int.from_bytes(empty_slide[18:22], "little", signed=True)
height = int.from_bytes(empty_slide[22:26], "little", signed=True)
depth = int.from_bytes(empty_slide[28:30], "little")
compression = int.from_bytes(empty_slide[30:34], "little")
if (width, height, depth, compression) != (192, -192, 24, 0):
    raise SystemExit("PictureFlow V8 missing-art BMP is not decoder-safe 24-bit RGB")

required = (
    "#define CACHE_VERSION 9", "#define PFRAW_MAGIC 0x39524650U",
    "bmph.crc32 = rb->crc_32", "load_albumart_on_demand",
    "visible_slides_resident", "free_all_slide_prio(pf_cfg.num_slides)",
    "rb->queue_remove_from_head(&thread_q, EV_WAKEUP)",
    "pictureflow-cache-v1.log", "build=beta2-p11-pictureflow-v8",
    "atomic_replace_fallbacks", "empty_slide_memory_fallbacks",
    "if (!rb->file_exists(filename) || rb->remove(filename) < 0",
    "hid = alloc_bitmap_slide(&aa_cache.input_bmp, 0)",
    "empty_slide_generated_fallbacks", "empty_slide_size_probe_result",
    "rb->memset(aa_cache.input_bmp.data, 0",
    "#define VISIBLE_CACHE_RADIUS 3", "slide_buffer_bytes",
    "max_resident_slides",
)
missing = [token for token in required if token not in source]
if missing:
    raise SystemExit(f"PictureFlow V8 source anchor absent: {missing}")
if 'android:versionCode="113"' not in manifest or \
        'android:versionName="1.0-beta2-p11-pictureflow-v8"' not in manifest:
    raise SystemExit("PictureFlow V8 Android identity is absent")
if 'BUILD_VERSION = "beta2-p11-pictureflow-v8"' not in marker:
    raise SystemExit("PictureFlow V8 marker identity is absent")
if 'Y2_RESOURCE_VERSION = "29"' not in service:
    raise SystemExit("PictureFlow V8 resource refresh identity is absent")
if '#define PLUGIN_BUFFER_SIZE 0x400000' not in android_config:
    raise SystemExit("PictureFlow V8 Android plugin buffer is absent")
for required_resource in ('"rocks/demos/pictureflow_emptyslide.bmp"',
                          '"rocks/demos/pictureflow_splash.bmp"'):
    if required_resource not in service:
        raise SystemExit("PictureFlow V8 required resource guard is absent")

with zipfile.ZipFile(apk_path) as apk, zipfile.ZipFile(full_path) as full:
    if apk.testzip() is not None or full.testzip() is not None:
        raise SystemExit("PictureFlow V8 APK/resource CRC failed")
    resources = apk.read("lib/armeabi/libmisc.so")
    if resources != full_path.read_bytes():
        raise SystemExit("APK and full-resource archives differ")
    dex = apk.read("classes.dex")
    plugin = full.read(".rockbox/rocks/demos/pictureflow.rock")
    if full.read(".rockbox/rocks/demos/pictureflow_emptyslide.bmp") != empty_slide:
        raise SystemExit("PictureFlow V8 SPYCE missing-art resource differs")
    forbidden_state = (".rockbox/config.cfg", ".rockbox/rocks.data/")
    if any(name == forbidden_state[0] or name.startswith(forbidden_state[1])
           for name in full.namelist()):
        raise SystemExit("resource archive contains user-owned state")
for token in (b"beta2-p11-pictureflow-v8", b"pictureflow-cache-v1.log",
              b"atomic_replace_fallbacks", b"empty_slide_memory_fallbacks",
              b"empty_slide_generated_fallbacks"):
    if token not in dex + plugin:
        raise SystemExit(f"compiled PictureFlow V8 token absent: {token!r}")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

print("PictureFlow V8 APK SHA-256:", digest(apk_path))
print("PictureFlow V8 resources SHA-256:", digest(full_path))
PY

(cd "$OUT" && sha256sum "$APK_NAME" "$FULL_NAME" > SHA256SUMS.txt)
echo "Built V8 PictureFlow Android payload: $OUT/$APK_NAME"
