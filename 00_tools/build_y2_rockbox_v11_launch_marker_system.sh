#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/12_build_outputs/y2-rockbox-system-prototype-v11-launch-marker-fullraw"
BASE="$ROOT/12_build_outputs/y2-probe-system-prototype-nofill-0644"
RAW_STOCK="$ROOT/09_vendor_firmware_extracted/system_raw.img"
ROCKBOX_APK="$ROOT/12_build_outputs/rockbox-android-y2-v11/rockbox-y2-v11-launch-marker.apk"
LIBSPARSE_BIN="$ROOT/13_external_tools/android-sdk-libsparse-utils/local/bin"
LIBSPARSE_LIB="$ROOT/13_external_tools/android-sdk-libsparse-utils/local/lib"
ZIP_OUT="$ROOT/12_build_outputs/y2-rockbox-system-prototype-rom-v11-launch-marker.zip"

rm -rf "$OUT"
mkdir -p "$OUT"
cp -r "$BASE"/. "$OUT"/
cp "$RAW_STOCK" "$OUT/system.raw.img"
cp "$ROCKBOX_APK" "$OUT/Rockbox.v11.apk"

pushd "$OUT" >/dev/null

debugfs -w -R "rm /app/Rockbox.apk" system.raw.img >/dev/null 2>&1 || true
debugfs -w -R "write Rockbox.v11.apk /app/Rockbox.apk" system.raw.img
debugfs -w -R "sif /app/Rockbox.apk mode 0100644" system.raw.img

debugfs -R "stat /app/Rockbox.apk" system.raw.img > Rockbox.debugfs.stat.txt
debugfs -R "dump /app/Rockbox.apk Rockbox.dump.apk" system.raw.img
debugfs -R "dump /priv-app/MyLauncher.apk MyLauncher.stock.dump.apk" system.raw.img

popd >/dev/null

e2fsck -n -f "$OUT/system.raw.img" > "$OUT/e2fsck.txt"

rm -f "$OUT/system.fill.img" "$OUT/system.img" "$ZIP_OUT"
LD_LIBRARY_PATH="$LIBSPARSE_LIB" "$LIBSPARSE_BIN/img2simg" "$OUT/system.raw.img" "$OUT/system.fill.img"
python3 "$ROOT/00_tools/y2_sparse_compat.py" "$OUT/system.fill.img" --rewrite-no-fill "$OUT/system.img" > "$OUT/sparse_rewrite.txt"
python3 "$ROOT/00_tools/y2_sparse_compat.py" "$OUT/system.img" > "$OUT/sparse_analysis.txt"

(cd "$OUT" && zip -q -r "$ZIP_OUT" . \
    -x "system.raw.img" \
    -x "system.fill.img" \
    -x "MyLauncher.stock.dump.apk" \
    -x "Rockbox.dump.apk" \
    -x "Rockbox.v11.apk" \
    -x "e2fsck.txt" \
    -x "Rockbox.debugfs.stat.txt" \
    -x "sparse_analysis.txt" \
    -x "sparse_rewrite.txt" \
    -x "validation.json")
