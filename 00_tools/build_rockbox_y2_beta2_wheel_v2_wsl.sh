#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
BASE_OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-time-date-v2"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-wheel-v2"
APK_NAME="rockbox-y2-beta2-wheel-v2.apk"
FULL_NAME="rockbox-y2-beta2-wheel-v2-full.zip"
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

# Reuse the proven V99 Android recipe. Time/Date V2 native libraries and
# resources remain unchanged; Wheel V2 changes only Java and the manifest.
bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-wheel-v2") ;;
    *)
        echo "Refusing unsafe wheel V2 Android output path: $OUT" >&2
        exit 2
        ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$V99_OUT/rockbox-y2-v99-runtime-completion.apk" "$OUT/$APK_NAME"
cp "$V99_OUT/rockbox-y2-v99-full.zip" "$OUT/$FULL_NAME"

python3 - "$ROOT" "$OUT/$APK_NAME" "$OUT/$FULL_NAME" <<'PY'
import hashlib
import zipfile
import sys
from pathlib import Path

root, apk_path, full_path = map(Path, sys.argv[1:4])
base_apk = (root / "build-intermediates/rockbox-android-y2-beta2-time-date-v2"
            / "rockbox-y2-beta2-time-date-v2.apk")
base_full = (root / "build-intermediates/rockbox-android-y2-beta2-time-date-v2"
             / "rockbox-y2-beta2-time-date-v2-full.zip")
activity = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
            / "RockboxActivity.java").read_text(encoding="utf-8")
framebuffer = (root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
               / "RockboxFramebuffer.java").read_text(encoding="utf-8")
manifest = (root / "11_rockbox_android/rockbox-y1/android"
            / "AndroidManifest.xml").read_text(encoding="utf-8")

required_activity = (
    "Settings.System.HAPTIC_FEEDBACK_ENABLED",
    "suppressVendorWheelHaptic(\"onResume\")",
    "restoreVendorWheelHaptic(\"onPause\")",
    "RockboxWheel:vendor-haptic suppress",
    "RockboxWheel:vendor-haptic restore",
)
required_framebuffer = (
    "setHapticFeedbackEnabled(false)",
    "setSoundEffectsEnabled(false)",
    "RockboxWheel:key-down",
)
missing = [token for token in required_activity if token not in activity]
missing += [token for token in required_framebuffer if token not in framebuffer]
if "android.permission.WRITE_SETTINGS" not in manifest:
    missing.append("android.permission.WRITE_SETTINGS")
if missing:
    raise SystemExit(f"wheel V2 source token missing: {missing}")

with zipfile.ZipFile(base_apk) as old, zipfile.ZipFile(apk_path) as new:
    if old.testzip() is not None or new.testzip() is not None:
        raise SystemExit("wheel V2 APK CRC failed")
    names = {
        name for name in set(old.namelist()) | set(new.namelist())
        if not name.startswith("META-INF/")
    }
    changed = sorted(name for name in names if old.read(name) != new.read(name))
    if changed != ["AndroidManifest.xml", "classes.dex"]:
        raise SystemExit(f"unexpected wheel V2 APK delta: {changed}")
    dex = new.read("classes.dex")
    for token in (b"RockboxWheel:vendor-haptic suppress",
                  b"RockboxWheel:vendor-haptic restore",
                  b"RockboxWheel:key-down"):
        if token not in dex:
            raise SystemExit(f"wheel V2 classes.dex token absent: {token!r}")
    old_native = {name: old.read(name) for name in old.namelist()
                  if name.startswith("lib/armeabi/")}
    new_native = {name: new.read(name) for name in new.namelist()
                  if name.startswith("lib/armeabi/")}
    if old_native != new_native:
        raise SystemExit("wheel V2 changed accepted native payloads")

if full_path.read_bytes() != base_full.read_bytes():
    raise SystemExit("wheel V2 changed accepted Rockbox resources")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

print("Wheel V2 APK delta: AndroidManifest.xml and classes.dex only")
print("APK SHA-256:", digest(apk_path))
print("Resources SHA-256:", digest(full_path))
PY

(cd "$OUT" && shasum -a 256 "$APK_NAME" "$FULL_NAME" > SHA256SUMS.txt)
echo "Built isolated wheel-vibration V2 Android payload: $OUT/$APK_NAME"
