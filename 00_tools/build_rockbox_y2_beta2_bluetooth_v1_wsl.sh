#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
V99_OUT="$ROOT/build-intermediates/rockbox-android-y2-v99-runtime-completion"
BASE_OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-wheel-v2"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-bluetooth-v1"
APK_NAME="rockbox-y2-beta2-bluetooth-v1.apk"
FULL_NAME="rockbox-y2-beta2-bluetooth-v1-full.zip"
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

# Reuse the proven Android 4.4 build recipe. Bluetooth V1 changes only Java
# and the manifest; accepted Wheel V2 native libraries and resources stay exact.
bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"

case "$OUT" in
    "$ROOT/build-intermediates/rockbox-android-y2-beta2-bluetooth-v1") ;;
    *)
        echo "Refusing unsafe Bluetooth V1 Android output path: $OUT" >&2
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
base_apk = (root / "build-intermediates/rockbox-android-y2-beta2-wheel-v2"
            / "rockbox-y2-beta2-wheel-v2.apk")
base_full = (root / "build-intermediates/rockbox-android-y2-beta2-wheel-v2"
             / "rockbox-y2-beta2-wheel-v2-full.zip")
source_root = root / "11_rockbox_android/rockbox-y1/android/src/org/rockbox"
external_apps = (source_root / "Helper/ExternalAppsManager.java").read_text(
    encoding="utf-8")
service = (source_root / "RockboxService.java").read_text(encoding="utf-8")
pcm = (source_root / "RockboxPCM.java").read_text(encoding="utf-8")
media = (source_root / "Helper/MediaButtonReceiver.java").read_text(
    encoding="utf-8")
marker = (source_root / "Y2Marker.java").read_text(encoding="utf-8")
manifest = (root / "11_rockbox_android/rockbox-y1/android"
            / "AndroidManifest.xml").read_text(encoding="utf-8")

required = {
    "ExternalAppsManager.java": (
        "prepareBluetoothIntent(intent)",
        "context.startActivity(intent)",
        "BluetoothSettings:reject unresolved",
        "BluetoothSettings:started route=",
    ),
    "RockboxService.java": (
        "BluetoothSettings:launch context=",
        "new ExternalAppsManager(launchContext)",
    ),
    "RockboxPCM.java": (
        "android.bluetooth.a2dp.action.SINK_STATE_CHANGED",
        "BluetoothAudio:wired fallback applied",
        "previousConnected=",
    ),
    "MediaButtonReceiver.java": (
        "BluetoothMedia:key action=",
        "BluetoothMedia:key-up handled=",
    ),
}
texts = {
    "ExternalAppsManager.java": external_apps,
    "RockboxService.java": service,
    "RockboxPCM.java": pcm,
    "MediaButtonReceiver.java": media,
}
missing = [f"{name}:{token}" for name, tokens in required.items()
           for token in tokens if token not in texts[name]]
if "beta2-07-bluetooth-v1" not in marker:
    missing.append("Y2Marker.java:beta2-07-bluetooth-v1")
if 'android:versionName="1.0-beta2-07-bluetooth-v1"' not in manifest:
    missing.append("AndroidManifest.xml:Bluetooth V1 version")
if missing:
    raise SystemExit(f"Bluetooth V1 source token missing: {missing}")

with zipfile.ZipFile(base_apk) as old, zipfile.ZipFile(apk_path) as new:
    if old.testzip() is not None or new.testzip() is not None:
        raise SystemExit("Bluetooth V1 APK CRC failed")
    names = {
        name for name in set(old.namelist()) | set(new.namelist())
        if not name.startswith("META-INF/")
    }
    changed = sorted(name for name in names if old.read(name) != new.read(name))
    if changed != ["AndroidManifest.xml", "classes.dex"]:
        raise SystemExit(f"unexpected Bluetooth V1 APK delta: {changed}")
    dex = new.read("classes.dex")
    for token in (b"beta2-07-bluetooth-v1",
                  b"BluetoothSettings:launch context=",
                  b"BluetoothSettings:reject unresolved route=",
                  b"BluetoothSettings:started route=",
                  b"BluetoothAudio:wired fallback applied",
                  b"BluetoothMedia:key-up handled="):
        if token not in dex:
            raise SystemExit(f"Bluetooth V1 classes.dex token absent: {token!r}")
    old_native = {name: old.read(name) for name in old.namelist()
                  if name.startswith("lib/armeabi/")}
    new_native = {name: new.read(name) for name in new.namelist()
                  if name.startswith("lib/armeabi/")}
    if old_native != new_native:
        raise SystemExit("Bluetooth V1 changed accepted native payloads")

if full_path.read_bytes() != base_full.read_bytes():
    raise SystemExit("Bluetooth V1 changed accepted Rockbox resources")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

print("Bluetooth V1 APK delta: AndroidManifest.xml and classes.dex only")
print("APK SHA-256:", digest(apk_path))
print("Resources SHA-256:", digest(full_path))
PY

(cd "$OUT" && shasum -a 256 "$APK_NAME" "$FULL_NAME" > SHA256SUMS.txt)
echo "Built isolated Bluetooth V1 Android payload: $OUT/$APK_NAME"
