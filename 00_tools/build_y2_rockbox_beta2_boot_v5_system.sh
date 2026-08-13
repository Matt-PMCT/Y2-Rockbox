#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE_RAW="$ROOT/build-intermediates/y2-rockbox-system-prototype-beta2v4-native-release/system.raw.img"
OUT="$ROOT/build-intermediates/y2-rockbox-system-prototype-beta2v5-native-wakelock"
APK="$ROOT/build-intermediates/rockbox-android-y2-beta2-boot-v5/rockbox-y2-beta2-boot-v5.apk"
DEBUGFS="${DEBUGFS:-/opt/homebrew/opt/e2fsprogs/sbin/debugfs}"
IMG2SIMG="${IMG2SIMG:-$(command -v img2simg || true)}"
BASE_RAW_SHA256="56ae6f4bac59e1a1024e339efd953b800dd65e92dd5d318766e110bcebdab4ef"
export E2FSPROGS_FAKE_TIME=1786777200

for required in "$BASE_RAW" "$APK" "$DEBUGFS" "$IMG2SIMG"; do
    test -e "$required" || {
        echo "Missing required Beta2 boot-v5 system input: $required" >&2
        exit 2
    }
done
test "$(shasum -a 256 "$BASE_RAW" | awk '{print $1}')" = "$BASE_RAW_SHA256" || {
    echo "Immutable Beta2 boot-v4 raw system preimage drifted" >&2
    exit 2
}
case "$OUT" in
    "$ROOT/build-intermediates/y2-rockbox-system-prototype-beta2v5-native-wakelock") ;;
    *)
        echo "Refusing unsafe Beta2 boot-v5 system output path: $OUT" >&2
        exit 2
        ;;
esac

rm -rf "$OUT"
mkdir -p "$OUT"
cp "$BASE_RAW" "$OUT/system.raw.img"
cp "$APK" "$OUT/Rockbox.beta2v5.apk"
printf 'u:object_r:system_file:s0\0' > "$OUT/system-file.selinux"

python3 - "$APK" "$OUT/libmisc.so" "$OUT/librockbox.so" <<'PY'
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    if archive.testzip() is not None:
        raise SystemExit("Beta2 boot-v5 APK failed CRC")
    payloads = (
        archive.read("lib/armeabi/libmisc.so"),
        archive.read("lib/armeabi/librockbox.so"),
    )
for output_path, payload in zip(sys.argv[2:], payloads):
    with open(output_path, "wb") as output:
        output.write(payload)
PY

pushd "$OUT" >/dev/null
"$DEBUGFS" -R "dump /bin/bootanimation bootanimation.preimage" system.raw.img
"$DEBUGFS" -w -R "rm /app/Rockbox.apk" system.raw.img
"$DEBUGFS" -w -R "write Rockbox.beta2v5.apk /app/Rockbox.apk" system.raw.img
"$DEBUGFS" -w -R "sif /app/Rockbox.apk mode 0100644" system.raw.img
"$DEBUGFS" -w -R "rm /lib/libmisc.so" system.raw.img
"$DEBUGFS" -w -R "write libmisc.so /lib/libmisc.so" system.raw.img
"$DEBUGFS" -w -R "sif /lib/libmisc.so mode 0100644" system.raw.img
"$DEBUGFS" -w -R "ea_set -f system-file.selinux /lib/libmisc.so security.selinux" system.raw.img
"$DEBUGFS" -w -R "rm /lib/librockbox.so" system.raw.img
"$DEBUGFS" -w -R "write librockbox.so /lib/librockbox.so" system.raw.img
"$DEBUGFS" -w -R "sif /lib/librockbox.so mode 0100644" system.raw.img
"$DEBUGFS" -w -R "ea_set -f system-file.selinux /lib/librockbox.so security.selinux" system.raw.img

"$DEBUGFS" -R "dump /app/Rockbox.apk Rockbox.dump.apk" system.raw.img
"$DEBUGFS" -R "dump /lib/libmisc.so libmisc.dump.so" system.raw.img
"$DEBUGFS" -R "dump /lib/librockbox.so librockbox.dump.so" system.raw.img
"$DEBUGFS" -R "dump /bin/bootanimation bootanimation.dump" system.raw.img
cmp Rockbox.beta2v5.apk Rockbox.dump.apk
cmp libmisc.so libmisc.dump.so
cmp librockbox.so librockbox.dump.so
cmp bootanimation.preimage bootanimation.dump

for path in /lib/libmisc.so /lib/librockbox.so /bin/bootanimation; do
    safe_name="${path//\//-}"
    "$DEBUGFS" -R "stat $path" system.raw.img > "${safe_name#-}-stat.txt"
    "$DEBUGFS" -R "ea_list $path" system.raw.img > "${safe_name#-}-xattr.txt"
done
grep -q "Mode:  0644" lib-libmisc.so-stat.txt
grep -q "Mode:  0644" lib-librockbox.so-stat.txt
grep -q "Mode:  0755" bin-bootanimation-stat.txt
grep -q "User:     0   Group:  2000" bin-bootanimation-stat.txt
grep -q "u:object_r:system_file:s0" lib-libmisc.so-xattr.txt
grep -q "u:object_r:system_file:s0" lib-librockbox.so-xattr.txt
grep -q "u:object_r:bootanimation_exec:s0" bin-bootanimation-xattr.txt
popd >/dev/null

PATH="/opt/homebrew/opt/e2fsprogs/sbin:$PATH" \
    e2fsck -n -f "$OUT/system.raw.img" > "$OUT/e2fsck.txt"
"$IMG2SIMG" "$OUT/system.raw.img" "$OUT/system.fill.img"
python3 "$ROOT/00_tools/y2_sparse_compat.py" "$OUT/system.fill.img" \
    --rewrite-no-fill "$OUT/system.img" > "$OUT/sparse_rewrite.txt"
python3 "$ROOT/00_tools/y2_sparse_compat.py" "$OUT/system.img" \
    > "$OUT/sparse_analysis.txt"
shasum -a 256 "$OUT/system.img" > "$OUT/system.img.sha256.txt"
