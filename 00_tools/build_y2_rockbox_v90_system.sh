#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE="$ROOT/00_tools/build_y2_rockbox_v88_system.sh"
GENERATED="$ROOT/build-intermediates/.generated-v90-system-build.sh"
RUN_GENERATED="$GENERATED.$$.sh"

test -f "$TEMPLATE" || {
    echo "Missing V88 system-image builder: $TEMPLATE" >&2
    exit 2
}

python3 - "$TEMPLATE" "$RUN_GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("route-readback-repair", "time-seek-controls")
text = text.replace("route_readback_repair", "time_seek_controls")
text = text.replace("v88", "v90").replace("V88", "V90")
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

cp "$RUN_GENERATED" "$GENERATED"
chmod 0755 "$RUN_GENERATED" "$GENERATED"
if bash "$RUN_GENERATED"; then
    rm -f "$RUN_GENERATED"
else
    status=$?
    rm -f "$RUN_GENERATED"
    exit "$status"
fi
