#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_rockbox_y2_v92_runtime_repair_wsl.sh"
GENERATED="$ROOT/build-intermediates/.generated-v96-android-wrapper.sh"

call_prepare="$ROOT/00_tools/prepare_y2_v92_local_baselines.sh"
bash "$call_prepare"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
generator_anchor = 'text = open(source, encoding="utf-8").read()\n'
geometry_build_dir = (
    generator_anchor
    + 'text = text.replace(\n'
    + '    "rockbox-android-y2-build-v29",\n'
    + '    "rockbox-android-y2-build-v96-480x360",\n'
    + ')\n'
)
if text.count(generator_anchor) != 1:
    raise SystemExit("V96 nested Android generator anchor drifted")
text = text.replace(generator_anchor, geometry_build_dir, 1)
text = text.replace("runtime_repair", "save_readiness")
text = text.replace("runtime-repair", "save-readiness")
text = text.replace("v92", "v96").replace("V92", "V96")
text = text.replace(
    "prepare_y2_v96_local_baselines.sh",
    "prepare_y2_v92_local_baselines.sh",
)
text = text.replace(
    "verified V96 time/date, seek, PictureFlow and Bluetooth test APK",
    "verified V96 boot-save readiness APK",
)
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
