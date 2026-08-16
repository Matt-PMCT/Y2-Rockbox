#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE="$ROOT/00_tools/build_y2_rockbox_v90_system.sh"
GENERATED="$ROOT/build-intermediates/.generated-v91-system-wrapper.sh"

"$ROOT/00_tools/prepare_y2_v91_local_baselines.sh"

python3 - "$TEMPLATE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("time-seek-controls", "runtime-fixes")
text = text.replace("time_seek_controls", "runtime_fixes")
text = text.replace("v90", "v91").replace("V90", "V91")
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec "$GENERATED"
