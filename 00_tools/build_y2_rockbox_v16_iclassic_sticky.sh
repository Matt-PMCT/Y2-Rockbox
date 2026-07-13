#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/12_build_outputs/y2-rockbox-system-prototype-v16-iclassic-sticky-fullraw"
BASE="$ROOT/12_build_outputs/y2-probe-system-prototype-nofill-0644"
RAW_STOCK="$ROOT/09_vendor_firmware_extracted/system_raw.img"
ROCKBOX_APK="$ROOT/12_build_outputs/rockbox-android-y2-v16/rockbox-y2-v16-iclassic-sticky.apk"
LIBSPARSE_BIN="$ROOT/13_external_tools/android-sdk-libsparse-utils/local/bin"
LIBSPARSE_LIB="$ROOT/13_external_tools/android-sdk-libsparse-utils/local/lib"
ZIP_OUT="$ROOT/12_build_outputs/y2-rockbox-system-prototype-rom-v16-iclassic-sticky.zip"

rm -rf "$OUT"
mkdir -p "$OUT/apk_libs"
cp -r "$BASE"/. "$OUT"/
cp "$RAW_STOCK" "$OUT/system.raw.img"
cp "$ROCKBOX_APK" "$OUT/Rockbox.v16.apk"

python3 - "$ROCKBOX_APK" "$OUT/apk_libs" <<'PY'
import sys
import zipfile
from pathlib import Path

apk = Path(sys.argv[1])
out = Path(sys.argv[2])
with zipfile.ZipFile(apk) as zf:
    names = sorted(
        name for name in zf.namelist()
        if name.startswith("lib/armeabi/") and name.endswith(".so")
    )
    required = {
        "lib/armeabi/librockbox.so",
        "lib/armeabi/libmisc.so",
        "lib/armeabi/libmpa.so",
        "lib/armeabi/libflac.so",
        "lib/armeabi/libaac.so",
        "lib/armeabi/libvorbis.so",
    }
    missing = sorted(required.difference(names))
    if missing:
        raise SystemExit("Missing required APK native libraries: " + ", ".join(missing))
    for name in names:
        dest = out / Path(name).name
        dest.write_bytes(zf.read(name))
    (out.parent / "system_libs_manifest.txt").write_text(
        "\n".join(Path(n).name for n in names) + "\n",
        encoding="utf-8",
    )
PY

pushd "$OUT" >/dev/null

debugfs -w -R "rm /app/Rockbox.apk" system.raw.img >/dev/null 2>&1 || true
debugfs -w -R "write Rockbox.v16.apk /app/Rockbox.apk" system.raw.img
debugfs -w -R "sif /app/Rockbox.apk mode 0100644" system.raw.img

while IFS= read -r lib; do
    stat_out="$(debugfs -R "stat /lib/$lib" system.raw.img 2>&1 || true)"
    if ! printf '%s\n' "$stat_out" | grep -q "File not found"; then
        echo "Refusing to overwrite existing /system/lib/$lib" >&2
        printf '%s\n' "$stat_out" >&2
        exit 10
    fi
done < system_libs_manifest.txt

while IFS= read -r lib; do
    debugfs -w -R "write apk_libs/$lib /lib/$lib" system.raw.img
    debugfs -w -R "sif /lib/$lib mode 0100644" system.raw.img
done < system_libs_manifest.txt

debugfs -R "stat /app/Rockbox.apk" system.raw.img > Rockbox.debugfs.stat.txt
debugfs -R "dump /app/Rockbox.apk Rockbox.dump.apk" system.raw.img
debugfs -R "dump /priv-app/MyLauncher.apk MyLauncher.stock.dump.apk" system.raw.img
while IFS= read -r lib; do
    debugfs -R "stat /lib/$lib" system.raw.img >> system_libs.debugfs.stat.txt
    debugfs -R "dump /lib/$lib $lib.dump" system.raw.img
done < system_libs_manifest.txt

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
    -x "Rockbox.v16.apk" \
    -x "apk_libs/*" \
    -x "*.dump" \
    -x "e2fsck.txt" \
    -x "Rockbox.debugfs.stat.txt" \
    -x "system_libs.debugfs.stat.txt" \
    -x "system_libs_manifest.txt" \
    -x "sparse_analysis.txt" \
    -x "sparse_rewrite.txt" \
    -x "validation.json")
