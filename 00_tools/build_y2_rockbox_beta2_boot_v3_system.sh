#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_y2_rockbox_v92_system.sh"
GENERATED="${TMPDIR:-/tmp}/y2-generated-beta2-boot-v3-system-${UID}.sh"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace(
    'ROOT="$(cd "$(dirname "$0")/.." && pwd)"',
    'ROOT="${Y2_PROJECT_ROOT:-$(pwd)}"',
    1,
)
text = text.replace("runtime_repair", "beta2_boot_v3")
text = text.replace("runtime-repair", "beta2-boot-v3")
text = text.replace("v92", "beta2v3").replace("V92", "BETA2V3")
text = text.replace(
    "prepare_y2_beta2v3_local_baselines.sh",
    "prepare_y2_v92_local_baselines.sh",
)
old_apk = ('APK="$ROOT/build-intermediates/rockbox-android-y2-beta2v3-'
           'beta2-boot-v3/rockbox-y2-beta2v3-beta2-boot-v3.apk"')
new_apk = ('APK="$ROOT/build-intermediates/rockbox-android-y2-beta2-boot-v3/'
           'rockbox-y2-beta2-boot-v3.apk"')
if old_apk not in text:
    raise SystemExit("Beta2 boot-v3 APK anchor drifted")
text = text.replace(old_apk, new_apk, 1)
old_broker = 'BROKER="$ROOT/00_tools/y2_v87_boot_save_broker.sh"'
new_broker = 'BROKER="$ROOT/00_tools/y2_v99_system_broker.sh"'
if text.count(old_broker) != 1:
    raise SystemExit("Beta2 boot-v3 broker anchor drifted")
text = text.replace(old_broker, new_broker, 1)
text = text.replace("E2FSPROGS_FAKE_TIME=1785342600",
                    "E2FSPROGS_FAKE_TIME=1786604400")
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
