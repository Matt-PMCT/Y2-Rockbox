#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-time-date-v2"
V2_APK="rockbox-y2-beta2-time-date-v2.apk"
V2_FULL="rockbox-y2-beta2-time-date-v2-full.zip"
BACKUP="$(mktemp -d)"
HAD_V99=0

restore_v99_output() {
    if [ "$HAD_V99" -eq 1 ]; then
        rm -rf "$V99_OUT"
        mv "$BACKUP/original" "$V99_OUT"
    fi
    rmdir "$BACKUP" 2>/dev/null || true
}
trap restore_v99_output EXIT

if [ -d "$V99_OUT" ]; then
    mv "$V99_OUT" "$BACKUP/original"
    HAD_V99=1
fi

# Reuse the accepted V99 Android build recipe so Java, resources, codecs and
# signing stay unchanged.  The source-tree delta is limited to kernel-unix.c.
bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-time-date-v2") ;;
    *)
        echo "Refusing unsafe Time/Date V2 Android output path: $OUT" >&2
        exit 2
        ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$V99_OUT/rockbox-y2-v99-runtime-completion.apk" "$OUT/$V2_APK"
cp "$V99_OUT/rockbox-y2-v99-full.zip" "$OUT/$V2_FULL"

python3 - "$ROOT" "$OUT/$V2_APK" "$OUT/$V2_FULL" <<'PY'
import hashlib
import io
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

root, apk_path, full_path = map(Path, sys.argv[1:4])
source_path = (
    root / "11_rockbox_android/rockbox-y1/firmware/target/hosted/kernel-unix.c"
)
base_raw = (
    root / "build-intermediates/beta2-05-time-date-v1-system/system.raw.img"
)
source = source_path.read_text(encoding="utf-8")
if source.count("timer_create(CLOCK_MONOTONIC") != 2:
    raise SystemExit("Time/Date V2 must have exactly two monotonic timers")
if "timer_create(CLOCK_REALTIME" in source:
    raise SystemExit("Time/Date V2 retained a realtime Rockbox timer")

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

with tempfile.TemporaryDirectory(prefix="y2-time-date-v2-apk-") as temp_name:
    old_apk = Path(temp_name) / "Rockbox.v1.apk"
    debugfs = shutil.which("debugfs")
    if not debugfs:
        raise SystemExit("debugfs is unavailable for Time/Date V2 validation")
    subprocess.run(
        [debugfs, "-R", f"dump /app/Rockbox.apk {old_apk.name}", str(base_raw)],
        cwd=temp_name, check=True, capture_output=True, text=True,
    )
    with zipfile.ZipFile(old_apk) as old, zipfile.ZipFile(apk_path) as new:
        if old.testzip() is not None or new.testzip() is not None:
            raise SystemExit("Time/Date V2 APK CRC failed")
        old_native = {
            name: old.read(name) for name in old.namelist()
            if name.startswith("lib/armeabi/") and name.endswith(".so")
        }
        new_native = {
            name: new.read(name) for name in new.namelist()
            if name.startswith("lib/armeabi/") and name.endswith(".so")
        }
        changed = sorted(
            name for name in old_native if old_native[name] != new_native.get(name)
        )
        if changed != ["lib/armeabi/librockbox.so"]:
            raise SystemExit(f"unexpected Time/Date V2 native delta: {changed}")
        resources = new.read("lib/armeabi/libmisc.so")

    if Path(full_path).read_bytes() != resources:
        raise SystemExit("Time/Date V2 APK/full resource mismatch")
    print("Time/Date V2 native delta: librockbox.so only")
    print("V1 librockbox SHA-256:", digest(old_native["lib/armeabi/librockbox.so"]))
    print("V2 librockbox SHA-256:", digest(new_native["lib/armeabi/librockbox.so"]))
PY

(cd "$OUT" && shasum -a 256 "$V2_APK" "$V2_FULL" > SHA256SUMS.txt)
echo "Built isolated Time/Date V2 Android payload: $OUT/$V2_APK"
