#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BASE_RAW="$ROOT/build-intermediates/y2-rockbox-system-prototype-beta2v3-beta2-boot-v3/system.raw.img"
OUT="$ROOT/build-intermediates/y2-rockbox-system-prototype-beta2v4-native-release"
APK="$ROOT/build-intermediates/rockbox-android-y2-beta2-boot-v4/rockbox-y2-beta2-boot-v4.apk"
DEBUGFS="${DEBUGFS:-/opt/homebrew/opt/e2fsprogs/sbin/debugfs}"
IMG2SIMG="${IMG2SIMG:-$(command -v img2simg || true)}"
export E2FSPROGS_FAKE_TIME=1786690800

for required in "$BASE_RAW" "$APK" "$DEBUGFS" "$IMG2SIMG"; do
    test -e "$required" || {
        echo "Missing required Beta2 boot-v4 system input: $required" >&2
        exit 2
    }
done
case "$OUT" in
    "$ROOT/build-intermediates/y2-rockbox-system-prototype-beta2v4-native-release") ;;
    *)
        echo "Refusing unsafe Beta2 boot-v4 system output path: $OUT" >&2
        exit 2
        ;;
esac

rm -rf "$OUT"
mkdir -p "$OUT"
cp "$BASE_RAW" "$OUT/system.raw.img"
cp "$APK" "$OUT/Rockbox.beta2v4.apk"
printf 'u:object_r:system_file:s0\0' > "$OUT/system-file.selinux"
printf 'u:object_r:bootanimation_exec:s0\0' > "$OUT/bootanimation-file.selinux"

python3 - "$APK" "$OUT/libmisc.so" "$OUT/librockbox.so" <<'PY'
import sys
import zipfile

with zipfile.ZipFile(sys.argv[1]) as archive:
    if archive.testzip() is not None:
        raise SystemExit("Beta2 boot-v4 APK failed CRC")
    payloads = (
        archive.read("lib/armeabi/libmisc.so"),
        archive.read("lib/armeabi/librockbox.so"),
    )
for output_path, payload in zip(sys.argv[2:], payloads):
    with open(output_path, "wb") as output:
        output.write(payload)
PY

pushd "$OUT" >/dev/null
"$DEBUGFS" -R "dump /bin/bootanimation bootanimation.stock" system.raw.img
python3 - bootanimation.stock bootanimation.beta2v4 <<'PY'
import sys

source, output = sys.argv[1:3]
data = open(source, "rb").read()
old = b"service.bootanim.exit"
new = b"y2.bootanim.rootready"
if len(old) != len(new):
    raise SystemExit("Bootanimation property replacement length changed")
if data.count(old) != 1 or new in data:
    raise SystemExit("Bootanimation property anchor drifted")
patched = data.replace(old, new, 1)
if len(patched) != len(data):
    raise SystemExit("Bootanimation binary size changed")
open(output, "wb").write(patched)
PY

"$DEBUGFS" -w -R "rm /app/Rockbox.apk" system.raw.img
"$DEBUGFS" -w -R "write Rockbox.beta2v4.apk /app/Rockbox.apk" system.raw.img
"$DEBUGFS" -w -R "sif /app/Rockbox.apk mode 0100644" system.raw.img
"$DEBUGFS" -w -R "rm /lib/libmisc.so" system.raw.img
"$DEBUGFS" -w -R "write libmisc.so /lib/libmisc.so" system.raw.img
"$DEBUGFS" -w -R "sif /lib/libmisc.so mode 0100644" system.raw.img
"$DEBUGFS" -w -R "ea_set -f system-file.selinux /lib/libmisc.so security.selinux" system.raw.img
"$DEBUGFS" -w -R "rm /lib/librockbox.so" system.raw.img
"$DEBUGFS" -w -R "write librockbox.so /lib/librockbox.so" system.raw.img
"$DEBUGFS" -w -R "sif /lib/librockbox.so mode 0100644" system.raw.img
"$DEBUGFS" -w -R "ea_set -f system-file.selinux /lib/librockbox.so security.selinux" system.raw.img
"$DEBUGFS" -w -R "rm /bin/bootanimation" system.raw.img
"$DEBUGFS" -w -R "write bootanimation.beta2v4 /bin/bootanimation" system.raw.img
"$DEBUGFS" -w -R "sif /bin/bootanimation mode 0100755" system.raw.img
"$DEBUGFS" -w -R "sif /bin/bootanimation uid 0" system.raw.img
"$DEBUGFS" -w -R "sif /bin/bootanimation gid 2000" system.raw.img
"$DEBUGFS" -w -R "ea_set -f bootanimation-file.selinux /bin/bootanimation security.selinux" system.raw.img

"$DEBUGFS" -R "dump /app/Rockbox.apk Rockbox.dump.apk" system.raw.img
"$DEBUGFS" -R "dump /lib/libmisc.so libmisc.dump.so" system.raw.img
"$DEBUGFS" -R "dump /lib/librockbox.so librockbox.dump.so" system.raw.img
"$DEBUGFS" -R "dump /bin/bootanimation bootanimation.dump" system.raw.img
cmp Rockbox.beta2v4.apk Rockbox.dump.apk
cmp libmisc.so libmisc.dump.so
cmp librockbox.so librockbox.dump.so
cmp bootanimation.beta2v4 bootanimation.dump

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
