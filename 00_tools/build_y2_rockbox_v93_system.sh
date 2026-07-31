#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_y2_rockbox_v92_system.sh"
GENERATED="$ROOT/build-intermediates/.generated-v93-system-build.sh"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("runtime-repair", "runtime-fixes")
text = text.replace("v92", "v93").replace("V92", "V93")
text = text.replace(
    "prepare_y2_v93_local_baselines.sh",
    "prepare_y2_v92_local_baselines.sh",
)
text = text.replace(
    'ROOT="$(cd "$(dirname "$0")/.." && pwd)"\n',
    'ROOT="$(cd "$(dirname "$0")/.." && pwd)"\n'
    'SOURCE_ROOT="$(cd "$ROOT/../../../.." && pwd)"\n',
    1,
)
text = text.replace(
    'LIBSPARSE_BIN="$ROOT/13_external_tools/',
    'LIBSPARSE_BIN="$SOURCE_ROOT/13_external_tools/',
)
text = text.replace(
    'LIBSPARSE_LIB="$ROOT/13_external_tools/',
    'LIBSPARSE_LIB="$SOURCE_ROOT/13_external_tools/',
)
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
