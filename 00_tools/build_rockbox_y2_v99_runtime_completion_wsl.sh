#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SOURCE="$ROOT/00_tools/build_rockbox_y2_v92_runtime_repair_wsl.sh"
GENERATED="$ROOT/build-intermediates/.generated-v99-android-wrapper.sh"

# A fresh isolated worktree has no ignored build-intermediates directory yet.
# Create only this worktree-local output parent before generating the wrapper.
mkdir -p "$(dirname "$GENERATED")"

python3 - "$SOURCE" "$GENERATED" <<'PY'
import sys

source, output = sys.argv[1:3]
text = open(source, encoding="utf-8").read()
text = text.replace("boot_presentation", "runtime_completion")
text = text.replace("boot-presentation", "runtime-completion")
text = text.replace("v98", "v99").replace("V98", "V99")
text = text.replace("runtime_repair", "runtime_completion")
text = text.replace("runtime-repair", "runtime-completion")
text = text.replace("v92", "v99").replace("V92", "V99")
text = text.replace(
    "prepare_y2_v99_local_baselines.sh",
    "prepare_y2_v92_local_baselines.sh",
)
generator_anchor = 'text = open(source, encoding="utf-8").read()\n'
geometry_build_dir = (
    generator_anchor
    + 'text = text.replace(\n'
    + '    "rockbox-android-y2-build-v29",\n'
    + '    "rockbox-android-y2-build-v99-480x360",\n'
    + ')\n'
)
if text.count(generator_anchor) != 1:
    raise SystemExit("V99 nested Android generator anchor drifted")
text = text.replace(generator_anchor, geometry_build_dir, 1)

anchor = 'text = text.replace(apk_anchor, apk_anchor + pictureflow_inject)\n'
resource_fix = r"""# V99 must package the language binaries generated with the same native build.
# V98 retained V81 languages, shifting every ID after the newly added settings.
pictureflow_inject = pictureflow_inject.replace(
    '    bin/v99-pictureflow.apk <<\'V99PLUGIN\'\n',
    '    "$BUILD_DIR/apps/lang" \\\n'
    '    bin/v99-pictureflow.apk <<\'V99PLUGIN\'\n',
)
pictureflow_inject = pictureflow_inject.replace(
    'import sys\nimport zipfile\n',
    'import sys\nimport zipfile\nfrom pathlib import Path\n',
)
pictureflow_inject = pictureflow_inject.replace(
    'apk_path, plugin_path, output_path = sys.argv[1:4]',
    'apk_path, plugin_path, lang_dir, output_path = sys.argv[1:5]',
)
language_anchor = '''if plugin_member not in resource_members:
    raise SystemExit("V99 PictureFlow resource member is absent")
'''
language_injection = language_anchor + '''for language_path in sorted(Path(lang_dir).glob("*.lng")):
    member = ".rockbox/langs/" + language_path.name
    if member not in resource_members:
        raise SystemExit("V99 language resource member is absent: " + member)
    old_info, _ = resource_members[member]
    resource_members[member] = (old_info, language_path.read_bytes())
'''
if pictureflow_inject.count(language_anchor) != 1:
    raise SystemExit("V99 language injection anchor drifted")
pictureflow_inject = pictureflow_inject.replace(
    language_anchor, language_injection, 1)
write_anchor = '''apk_members["lib/armeabi/libmisc.so"] = (
    resource_info, resource_output.getvalue())
'''
write_replacement = write_anchor + '''with open("rockbox-full.zip", "wb") as full_output:
    full_output.write(resource_output.getvalue())
'''
if pictureflow_inject.count(write_anchor) != 1:
    raise SystemExit("V99 full-resource write anchor drifted")
pictureflow_inject = pictureflow_inject.replace(write_anchor, write_replacement, 1)
"""
if text.count(anchor) != 1:
    raise SystemExit("V99 nested resource anchor drifted")
text = text.replace(anchor, resource_fix + anchor, 1)

outer_write_anchor = 'open(output, "w", encoding="utf-8", newline="\\n").write(text)\n'
validation_fix = r"""old_full_validation = '''if open(base_full, "rb").read() != open(new_full, "rb").read():
    raise SystemExit("V99 full Rockbox resource ZIP drifted from V81")
'''
new_full_validation = '''if open(base_full, "rb").read() == open(new_full, "rb").read():
    raise SystemExit("V99 full resources did not update")
'''
if text.count(old_full_validation) != 1:
    raise SystemExit("V99 full-resource validation anchor drifted")
text = text.replace(old_full_validation, new_full_validation, 1)
old_resource_context = '''with zipfile.ZipFile(io.BytesIO(resources)) as resource_zip:
    if b"%Vi(menu,0,48,480,268,-)" not in resource_zip.read(
            ".rockbox/wps/OneBitMono.sbs"):
'''
new_resource_context = '''with zipfile.ZipFile(io.BytesIO(resources)) as resource_zip, \\
        zipfile.ZipFile(new_full) as full_resources:
    if resource_zip.read(".rockbox/langs/english.lng") != full_resources.read(
            ".rockbox/langs/english.lng"):
        raise SystemExit("V99 APK/full English language mismatch")
    if b"%Vi(menu,0,48,480,268,-)" not in resource_zip.read(
            ".rockbox/wps/OneBitMono.sbs"):
'''
if text.count(old_resource_context) != 1:
    raise SystemExit("V99 resource context anchor drifted")
text = text.replace(old_resource_context, new_resource_context, 1)
"""
if text.count(outer_write_anchor) != 1:
    raise SystemExit("V99 nested wrapper write anchor drifted")
text = text.replace(outer_write_anchor,
                    validation_fix + outer_write_anchor, 1)
text = text.replace(
    "verified V99 continuous runtime-completion APK",
    "verified V99 matched languages, native runtime and resources",
)
open(output, "w", encoding="utf-8", newline="\n").write(text)
PY

chmod 0755 "$GENERATED"
exec bash "$GENERATED"
