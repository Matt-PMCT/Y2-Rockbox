#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE="$ROOT/12_build_outputs/y2-rockbox-system-prototype-v42-boot-scoped-usb"
OUT="$ROOT/12_build_outputs/y2-rockbox-system-prototype-v43-stock-power-isolation"
V42_APK="$BASE/Rockbox.v42.apk"
V43_APK="$ROOT/12_build_outputs/rockbox-android-y2-v43/rockbox-y2-v43-stock-power-isolation.apk"
LIBSPARSE_BIN="$ROOT/13_external_tools/android-sdk-libsparse-utils/local/bin"
LIBSPARSE_LIB="$ROOT/13_external_tools/android-sdk-libsparse-utils/local/lib"

for required in "$BASE/system.raw.img" "$V42_APK" "$V43_APK"; do
    if [ ! -f "$required" ]; then
        echo "Missing required input: $required" >&2
        exit 2
    fi
done

rm -rf "$OUT"
mkdir -p "$OUT/apk_libs"
cp "$BASE/system.raw.img" "$OUT/system.raw.img"
cp "$V43_APK" "$OUT/Rockbox.v43.apk"

python3 - "$V42_APK" "$V43_APK" "$OUT/apk_libs" "$OUT/native-library-diff.txt" <<'PY'
import hashlib
import sys
import zipfile
from pathlib import Path

def native_payload(path):
    with zipfile.ZipFile(path) as zf:
        return {
            name: zf.read(name)
            for name in zf.namelist()
            if name.startswith("lib/armeabi/") and name.endswith(".so")
        }

old = native_payload(sys.argv[1])
new = native_payload(sys.argv[2])
if set(old) != set(new):
    raise SystemExit("V43 native library inventory differs from V42")

out = Path(sys.argv[3])
changed = []
for name, data in sorted(new.items()):
    (out / Path(name).name).write_bytes(data)
    if hashlib.sha256(data).digest() != hashlib.sha256(old[name]).digest():
        changed.append(name)

Path(sys.argv[4]).write_text(
    f"library_count={len(new)}\n"
    f"changed_count={len(changed)}\n"
    + "\n".join(changed)
    + "\n",
    encoding="utf-8",
)
if changed:
    raise SystemExit("V43 unexpectedly changed native libraries")
print(f"staged {len(new)} unchanged native libraries")
PY

pushd "$OUT" >/dev/null
debugfs -w -R "rm /app/Rockbox.apk" system.raw.img
debugfs -w -R "write Rockbox.v43.apk /app/Rockbox.apk" system.raw.img
debugfs -w -R "sif /app/Rockbox.apk mode 0100644" system.raw.img
for library in apk_libs/*.so; do
    name="$(basename "$library")"
    debugfs -w -R "rm /lib/$name" system.raw.img
    debugfs -w -R "write $library /lib/$name" system.raw.img
    debugfs -w -R "sif /lib/$name mode 0100644" system.raw.img
done
debugfs -R "stat /app/Rockbox.apk" system.raw.img > Rockbox.debugfs.stat.txt
debugfs -R "dump /app/Rockbox.apk Rockbox.dump.apk" system.raw.img
cmp Rockbox.v43.apk Rockbox.dump.apk
for library in apk_libs/*.so; do
    name="$(basename "$library")"
    debugfs -R "dump /lib/$name $name.dump" system.raw.img
    cmp "$library" "$name.dump"
done
popd >/dev/null

e2fsck -n -f "$OUT/system.raw.img" > "$OUT/e2fsck.txt"
LD_LIBRARY_PATH="$LIBSPARSE_LIB" "$LIBSPARSE_BIN/img2simg" "$OUT/system.raw.img" "$OUT/system.fill.img"
python3 "$ROOT/00_tools/y2_sparse_compat.py" "$OUT/system.fill.img" --rewrite-no-fill "$OUT/system.img" > "$OUT/sparse_rewrite.txt"
python3 "$ROOT/00_tools/y2_sparse_compat.py" "$OUT/system.img" > "$OUT/sparse_analysis.txt"
sha256sum "$OUT/system.img" > "$OUT/system.img.sha256.txt"
