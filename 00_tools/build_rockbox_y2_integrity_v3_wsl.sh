#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
BASE_OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-bluetooth-v2"
OUT="$ROOT/build-intermediates/rockbox-android-y2-integrity-v3"
APK_NAME="rockbox-y2-integrity-v3.apk"
FULL_NAME="rockbox-y2-integrity-v3-full.zip"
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

# Reuse the proven Android 4.4 recipe. Integrity V3 changes only Java and the
# manifest; the accepted Bluetooth V2 native libraries/resources stay exact.
bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-integrity-v3") ;;
    *)
        echo "Refusing unsafe Integrity V3 Android output path: $OUT" >&2
        exit 2
        ;;
esac
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$V99_OUT/rockbox-y2-v99-runtime-completion.apk" "$OUT/$APK_NAME"
cp "$V99_OUT/rockbox-y2-v99-full.zip" "$OUT/$FULL_NAME"

python3 - "$ROOT" "$OUT/$APK_NAME" "$OUT/$FULL_NAME" <<'PY'
import hashlib
import sys
import zipfile
from pathlib import Path

root, apk_path, full_path = map(Path, sys.argv[1:4])
base_apk = (root / "build-intermediates/rockbox-android-y2-beta2-bluetooth-v2"
            / "rockbox-y2-beta2-bluetooth-v2.apk")
base_full = (root / "build-intermediates/rockbox-android-y2-beta2-bluetooth-v2"
             / "rockbox-y2-beta2-bluetooth-v2-full.zip")
source_root = root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
home = (source_root / "Y2FirmwareHomeActivity.java").read_text(encoding="utf-8")
route = (source_root / "Y2FirmwareRouteReceiver.java").read_text(encoding="utf-8")
route_property = (source_root / "Y2FirmwareRouteProperty.java").read_text(
    encoding="utf-8")
feedback = (source_root / "Y2WheelHapticIsolation.java").read_text(
    encoding="utf-8")
marker = (source_root / "Y2Marker.java").read_text(encoding="utf-8")
manifest = (root / "11_rockbox_android/rockbox-y1/android"
            / "AndroidManifest.xml").read_text(encoding="utf-8")

required = {
    "Y2FirmwareHomeActivity.java": (
        "FirmwareHome:authenticated mapped current-boot route",
        "currentBootRouteAuthenticated",
        "EXTRA_BOOT_ID",
        "readEffectiveRoute()",
    ),
    "Y2FirmwareRouteReceiver.java": (
        "EXTRA_BOOT_ID",
        "currentBootMappedRoute",
        "rootEffectiveRoute",
    ),
    "Y2FirmwareRouteProperty.java": (
        "y2.firmware.effective_route",
        "readEffectiveRoute()",
    ),
    "Y2WheelHapticIsolation.java": (
        "y2_rockbox_saved_stock_sound_effects",
        "Settings.System.SOUND_EFFECTS_ENABLED",
        "suppressSoundObserved",
        "restoreSoundObserved",
    ),
}
texts = {
    "Y2FirmwareHomeActivity.java": home,
    "Y2FirmwareRouteReceiver.java": route,
    "Y2FirmwareRouteProperty.java": route_property,
    "Y2WheelHapticIsolation.java": feedback,
}
missing = [f"{name}:{token}" for name, tokens in required.items()
           for token in tokens if token not in texts[name]]
if "beta2-integrity-v3" not in marker:
    missing.append("Y2Marker.java:beta2-integrity-v3")
if 'android:versionName="1.0-beta2-integrity-v3"' not in manifest:
    missing.append("AndroidManifest.xml:Integrity V3 identity")
if missing:
    raise SystemExit(f"Integrity V3 source token missing: {missing}")

with zipfile.ZipFile(base_apk) as old, zipfile.ZipFile(apk_path) as new:
    if old.testzip() is not None or new.testzip() is not None:
        raise SystemExit("Integrity V3 APK CRC failed")
    names = {name for name in set(old.namelist()) | set(new.namelist())
             if not name.startswith("META-INF/")}
    changed = sorted(name for name in names if old.read(name) != new.read(name))
    if changed != ["AndroidManifest.xml", "classes.dex"]:
        raise SystemExit(f"unexpected Integrity V3 APK delta: {changed}")
    dex = new.read("classes.dex")
    for token in (
            b"beta2-integrity-v3",
            b"FirmwareHome:authenticated mapped current-boot route",
            b"boot_id",
            b"y2.firmware.effective_route",
            b"y2_rockbox_saved_stock_sound_effects",
            b"suppressSoundObserved",
            b"restoreSoundObserved"):
        if token not in dex:
            raise SystemExit(
                f"Integrity V3 classes.dex token absent: {token!r}")
    old_native = {name: old.read(name) for name in old.namelist()
                  if name.startswith("lib/armeabi/")}
    new_native = {name: new.read(name) for name in new.namelist()
                  if name.startswith("lib/armeabi/")}
    if old_native != new_native:
        raise SystemExit("Integrity V3 changed accepted native payloads")

if full_path.read_bytes() != base_full.read_bytes():
    raise SystemExit("Integrity V3 changed accepted Rockbox resources")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

print("Integrity V3 APK delta: AndroidManifest.xml and classes.dex only")
print("APK SHA-256:", digest(apk_path))
print("Resources SHA-256:", digest(full_path))
PY

(cd "$OUT" && shasum -a 256 "$APK_NAME" "$FULL_NAME" > SHA256SUMS.txt)
echo "Built Integrity V3 Android payload: $OUT/$APK_NAME"
