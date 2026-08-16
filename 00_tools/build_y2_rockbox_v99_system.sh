#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_y2_rockbox_v98_system.sh"
# Generate outside the macOS bind mount. Executing a just-replaced script from
# the bind-mounted build-intermediates directory can expose a stale/truncated
# shell view inside the legacy amd64 container.
GENERATED="${TMPDIR:-/tmp}/y2-generated-v99-system-build-${UID}.sh"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace(
    'ROOT="$(cd "$(dirname "$0")/.." && pwd)"',
    'ROOT="${Y2_PROJECT_ROOT:-$(pwd)}"',
    1,
)
text = text.replace("boot_presentation", "runtime_completion")
text = text.replace("boot-presentation", "runtime-completion")
text = text.replace("v98", "v99").replace("V98", "V99")
old = 'BROKER="$ROOT/00_tools/y2_v96_boot_save_broker.sh"'
new = 'BROKER="$ROOT/00_tools/y2_v99_system_broker.sh"'
if text.count(old) != 1:
    raise SystemExit("V99 broker anchor drifted")
text = text.replace(old, new, 1)
text = text.replace("E2FSPROGS_FAKE_TIME=1786350600",
                    "E2FSPROGS_FAKE_TIME=1786600800")
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
