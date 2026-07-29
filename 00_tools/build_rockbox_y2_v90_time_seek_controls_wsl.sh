#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE="$ROOT/00_tools/build_rockbox_y2_v87_vendor_shell_save_wsl.sh"
GENERATED="$ROOT/build-intermediates/.generated-v90-android-wrapper.sh"

test -f "$TEMPLATE" || {
    echo "Missing V87 Android build wrapper: $TEMPLATE" >&2
    exit 2
}

python3 - "$TEMPLATE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("vendor-shell-save", "time-seek-controls")
text = text.replace("vendor_shell_save", "time_seek_controls")
text = text.replace("v87", "v90").replace("V87", "V90")
text = text.replace(
    "verified V90 minimal UI, vendor-shell save and stable playback/resources",
    "verified V90 time/date and seek-control test APK",
)

# V84-V88 deliberately kept the physically stable native libraries because
# those builds changed only Java routing. V90 changes the native keymap,
# Android button bridge, RTC JNI bridge, and time screen, so retaining the old
# native payload would silently remove most of this test.
write_anchor = 'open(output, "w", encoding="utf-8", newline="\\n").write(text)'
native_override = r'''
text = text.replace(
    "data = stable_native.get(name, source.read(name))",
    """data = (source.read(name)
                if name in (
                    "lib/armeabi/librockbox.so",
                    "lib/armeabi/libmisc.so",
                )
                else stable_native.get(name, source.read(name)))""",
)
text = text.replace(
    """if native_payload(old_apk) != native_payload(new_apk):
    raise SystemExit("V90 unexpectedly changed stable playback libraries")
""",
    """old_native = native_payload(old_apk)
new_native = native_payload(new_apk)
rockbox_library = "lib/armeabi/librockbox.so"
if old_native.get(rockbox_library) == new_native.get(rockbox_library):
    raise SystemExit("V90 librockbox.so did not change for the native control test")
for name, old_hash in old_native.items():
    if name != rockbox_library and new_native.get(name) != old_hash:
        raise SystemExit(f"V90 unexpectedly changed stable codec library: {name}")
""",
)
'''
if text.count(write_anchor) != 1:
    raise SystemExit("V90 native-payload override anchor drifted")
text = text.replace(write_anchor, native_override + "\n" + write_anchor)
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec "$GENERATED"
