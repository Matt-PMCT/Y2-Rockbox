#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TEMPLATE="$ROOT/00_tools/build_rockbox_y2_v84_coherent_boot_settings_wsl.sh"
GENERATED="$ROOT/build-intermediates/.generated-v92-android-build.sh"

bash "$ROOT/00_tools/prepare_y2_v92_local_baselines.sh"

test -f "$TEMPLATE" || {
    echo "Missing V84 Android build template: $TEMPLATE" >&2
    exit 2
}

python3 - "$TEMPLATE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("coherent-boot-settings", "runtime-repair")
text = text.replace("v84", "v92").replace("V84", "V92")

# The legacy Android rule uses every prerequisite ($^) as compiler input.
# Once make.dep exists, that includes headers and GCC rejects the command.
configure_anchor = '''sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' \\
    "$SRC_COPY/tools/configure"
'''
cpufeatures_fix = '''sed -i 's/-c \\$^ \\$(GCCOPTS)/-c \\$< \\$(GCCOPTS)/' \\
    "$SRC_COPY/android/android.make"
'''
if text.count(configure_anchor) != 1:
    raise SystemExit("V92 configure portability anchor drifted")
text = text.replace(configure_anchor, configure_anchor + cpufeatures_fix)

old = '''for token in (
    b"y2_rockbox_v92_coherent_boot_settings_marker.txt",
    b"y2-v92-runtime-repair",
    b"content://org.rockbox.y2.bootroutes/status",
    b"protocol_version",
    b"broker_build",
    b"current_boot_id",
    b"Firmware update incomplete",
    b"Retry Firmware Check",
    b"boot-route IPC request submitted",
    b"boot-route IPC broker confirmed",
    b"Saved - restarting...",
):'''
new = '''for token in (
    b"y2_rockbox_v92_runtime_repair_marker.txt",
    b"content://org.rockbox.y2.bootroutes/request",
    b"protocol_version",
    b"normal_boot",
    b"Normal boot",
    b"Rockbox",
    b"Y2 Stock",
    b"Save & Restart",
    b"Could not save. Try again.",
    b"normal-boot request submitted",
    b"normal-boot save confirmed",
    b"Saved - restarting...",
):'''
if text.count(old) != 1:
    raise SystemExit("V92 token-check template anchor drifted")
text = text.replace(old, new)

anchor = '''    if token not in dex:
        raise SystemExit(f"V92 classes.dex token absent: {token!r}")
for token in (
    "android.intent.category.HOME",'''
replacement = '''    if token not in dex:
        raise SystemExit(f"V92 classes.dex token absent: {token!r}")
for forbidden in (
    b"When the player is powered on normally, start:",
    b"Holding Volume Up at power-on will start ",
    b"Hold Volume Down at power-on",
    b"firmware compatibility",
):
    if forbidden in dex:
        raise SystemExit(f"V92 verbose UI token retained: {forbidden!r}")
for token in (
    "android.intent.category.HOME",'''
if text.count(anchor) != 1:
    raise SystemExit("V92 forbidden-token anchor drifted")
text = text.replace(anchor, replacement)
text = text.replace(
    "verified V92 boot-ID handshake, coherence gate and stable playback/resources",
    "verified V92 time/date, seek, PictureFlow and Bluetooth test APK",
)

# The stable Android wrapper carries forward the accepted Rockbox resource
# archive. Inject only V92's freshly compiled PictureFlow plugin into the
# nested libmisc ZIP before the normal deterministic signing pass.
apk_anchor = "make BUILDDATE='-DYEAR=2026 -DMONTH=07 -DDAY=28' apk\n\n"
pictureflow_inject = r"""python3 - rockbox.apk \
    "$BUILD_DIR/apps/plugins/pictureflow/pictureflow.rock" \
    bin/v92-pictureflow.apk <<'V92PLUGIN'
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
    raise SystemExit("V92 PictureFlow resource member is absent")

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
V92PLUGIN
mv bin/v92-pictureflow.apk rockbox.apk

"""
if text.count(apk_anchor) != 1:
    raise SystemExit("V92 APK build anchor drifted")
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
    raise SystemExit("V92 unexpectedly changed stable playback libraries")
""",
    """old_native = native_payload(old_apk)
new_native = native_payload(new_apk)
rockbox_library = "lib/armeabi/librockbox.so"
if old_native.get(rockbox_library) == new_native.get(rockbox_library):
    raise SystemExit("V92 librockbox.so did not change for the native control test")
for name, old_hash in old_native.items():
    if name != rockbox_library and new_native.get(name) != old_hash:
        raise SystemExit(f"V92 unexpectedly changed stable codec library: {name}")
""",
)

open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
