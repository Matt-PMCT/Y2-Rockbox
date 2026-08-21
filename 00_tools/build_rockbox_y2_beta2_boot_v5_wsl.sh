#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE="$ROOT/build-intermediates/.generated-v99-android-build.sh"
GENERATED="$ROOT/build-intermediates/.generated-beta2-boot-v5-android-build.sh"

test -f "$TEMPLATE" || {
    echo "Missing generated V99 Android baseline: $TEMPLATE" >&2
    exit 2
}

python3 - "$TEMPLATE" "$GENERATED" <<'PY'
import hashlib
import sys

source, output = sys.argv[1:3]
data = open(source, "rb").read()
expected = "d45a3451cb19856c33f9649051a1f1864f3650d7f756b38002bb87899b386e3c"
if hashlib.sha256(data).hexdigest() != expected:
    raise SystemExit("Generated V99 Android baseline drifted")
text = data.decode("utf-8")
replacements = {
    "rockbox-android-y2-v99-runtime-completion":
        "rockbox-android-y2-beta2-boot-v5",
    "rockbox-y2-v99-runtime-completion.apk":
        "rockbox-y2-beta2-boot-v5.apk",
    "rockbox-y2-v99-full.zip": "rockbox-y2-beta2-boot-v5-full.zip",
    "Refusing unsafe V99 Android output path":
        "Refusing unsafe Beta2 boot-v5 Android output path",
}
for old, new in replacements.items():
    if old not in text:
        raise SystemExit("V5 Android template anchor absent: " + old)
    text = text.replace(old, new)
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
