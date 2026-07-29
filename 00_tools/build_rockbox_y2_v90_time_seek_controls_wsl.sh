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
    "verified V90 time/date, seek, PictureFlow and Bluetooth test APK",
)

# V84-V88 deliberately kept the physically stable native libraries because
# those builds changed only Java routing. V90 changes the native keymap,
# Android button bridge, RTC JNI bridge, and time screen, so retaining the old
# native payload would silently remove most of this test.
write_anchor = 'open(output, "w", encoding="utf-8", newline="\\n").write(text)'
native_override = r'''
# The stable Android wrapper carries forward the accepted Rockbox resource
# archive. Inject only V90's freshly compiled PictureFlow plugin into the
# nested libmisc ZIP before the normal deterministic signing pass.
apk_anchor = "make BUILDDATE='-DYEAR=2026 -DMONTH=07 -DDAY=28' apk\n\n"
pictureflow_inject = r"""python3 - rockbox.apk \
    "$BUILD_DIR/apps/plugins/pictureflow/pictureflow.rock" \
    bin/v90-pictureflow.apk <<'V90PLUGIN'
import io
import sys
import zipfile

apk_path, plugin_path, output_path = sys.argv[1:4]
plugin_member = ".rockbox/rocks/demos/pictureflow.rock"
fixed_time = (2026, 7, 30, 4, 0, 0)

with zipfile.ZipFile(apk_path) as apk:
    apk_members = {
        info.filename: (info, apk.read(info.filename))
        for info in apk.infolist()
    }

resource_info, resource_data = apk_members["lib/armeabi/libmisc.so"]
with zipfile.ZipFile(io.BytesIO(resource_data)) as resources:
    resource_members = {
        info.filename: (info, resources.read(info.filename))
        for info in resources.infolist()
    }
if plugin_member not in resource_members:
    raise SystemExit("V90 PictureFlow resource member is absent")

plugin_info, _ = resource_members[plugin_member]
resource_members[plugin_member] = (
    plugin_info, open(plugin_path, "rb").read())
resource_output = io.BytesIO()
with zipfile.ZipFile(
        resource_output, "w", compression=zipfile.ZIP_DEFLATED) as resources:
    for name in sorted(resource_members):
        old_info, data = resource_members[name]
        info = zipfile.ZipInfo(name, fixed_time)
        info.compress_type = old_info.compress_type
        info.external_attr = old_info.external_attr
        info.internal_attr = old_info.internal_attr
        info.create_system = old_info.create_system
        resources.writestr(info, data)
apk_members["lib/armeabi/libmisc.so"] = (
    resource_info, resource_output.getvalue())

with zipfile.ZipFile(
        output_path, "w", compression=zipfile.ZIP_DEFLATED) as output:
    for name in sorted(apk_members):
        old_info, data = apk_members[name]
        info = zipfile.ZipInfo(name, fixed_time)
        info.compress_type = old_info.compress_type
        info.external_attr = old_info.external_attr
        info.internal_attr = old_info.internal_attr
        info.create_system = old_info.create_system
        output.writestr(info, data)
V90PLUGIN
mv bin/v90-pictureflow.apk rockbox.apk

"""
if text.count(apk_anchor) != 1:
    raise SystemExit("V90 APK build anchor drifted")
text = text.replace(apk_anchor, apk_anchor + pictureflow_inject)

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
