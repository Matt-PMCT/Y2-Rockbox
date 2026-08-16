#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_rockbox_y2_v92_runtime_repair_wsl.sh"
GENERATED="$ROOT/build-intermediates/.generated-v93-android-build-wrapper.sh"

bash "$ROOT/00_tools/prepare_y2_v92_local_baselines.sh"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("runtime_repair", "runtime_fixes")
text = text.replace("runtime-repair", "runtime-fixes")
text = text.replace("v92", "v93").replace("V92", "V93")
text = text.replace(
    "prepare_y2_v93_local_baselines.sh",
    "prepare_y2_v92_local_baselines.sh",
)
text = text.replace(
    "verified V93 time/date, seek, PictureFlow and Bluetooth test APK",
    "verified V93 JNI time bridge, Bluetooth media route and haptic diagnostics APK",
)
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
