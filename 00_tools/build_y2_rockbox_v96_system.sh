#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_y2_rockbox_v92_system.sh"
GENERATED="$ROOT/build-intermediates/.generated-v96-system-build.sh"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("runtime_repair", "save_readiness")
text = text.replace("runtime-repair", "save-readiness")
text = text.replace("v92", "v96").replace("V92", "V96")
text = text.replace(
    "prepare_y2_v96_local_baselines.sh",
    "prepare_y2_v92_local_baselines.sh",
)
old_broker = 'BROKER="$ROOT/00_tools/y2_v87_boot_save_broker.sh"'
new_broker = 'BROKER="$ROOT/00_tools/y2_v96_boot_save_broker.sh"'
if text.count(old_broker) != 1:
    raise SystemExit("V96 broker input anchor drifted")
text = text.replace(old_broker, new_broker, 1)
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
