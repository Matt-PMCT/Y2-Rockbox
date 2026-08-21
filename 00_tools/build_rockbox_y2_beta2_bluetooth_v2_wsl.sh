#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_rockbox_y2_beta2_bluetooth_v1_wsl.sh"
GENERATED="$ROOT/build-intermediates/.generated-beta2-bluetooth-v2-android.sh"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
replacements = (
    ("Bluetooth V1", "Bluetooth V2"),
    ("BLUETOOTH-V1", "BLUETOOTH-V2"),
    ("bluetooth-v1", "bluetooth-v2"),
    ("Wheel V2", "Wheel V3"),
    ("wheel-v2", "wheel-v3"),
)
for old, new in replacements:
    text = text.replace(old, new)

required = (
    "rockbox-android-y2-beta2-bluetooth-v2",
    "rockbox-y2-beta2-bluetooth-v2.apk",
    "rockbox-android-y2-beta2-wheel-v3",
    "rockbox-y2-beta2-wheel-v3.apk",
    "beta2-07-bluetooth-v2",
)
missing = [item for item in required if item not in text]
if missing:
    raise SystemExit(f"Bluetooth V2 Android anchors drifted: {missing}")
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
