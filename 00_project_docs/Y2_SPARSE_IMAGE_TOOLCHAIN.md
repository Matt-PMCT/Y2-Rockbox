# Y2 Sparse Image Toolchain

Date: 2026-07-13

## Purpose

Prepare the next offline build step after the raw ext4 system-app insertion smoke test.

The Y2 stock package uses Android sparse images for `system.img`. This report records the project-local sparse image toolchain and the offline validation that converted the modified disposable raw image back into sparse format.

## Current Tool State

Available in WSL:

```text
/usr/sbin/debugfs
/usr/sbin/e2fsck
/usr/bin/file
```

Still not installed globally in WSL:

```text
img2simg
simg2img
```

Project-local no-sudo toolchain now exists:

```text
13_external_tools/android-sdk-libsparse-utils/local/bin/img2simg
13_external_tools/android-sdk-libsparse-utils/local/bin/simg2img
13_external_tools/android-sdk-libsparse-utils/local/lib/libbase.so.0
13_external_tools/android-sdk-libsparse-utils/local/lib/liblog.so.0
13_external_tools/android-sdk-libsparse-utils/local/lib/libsparse.so.0
```

Source packages downloaded and extracted in user space:

```text
android-sdk-libsparse-utils
android-libbase
android-liblog
android-libsparse
```

The tools must be run with:

```bash
TOOLS=/tmp/y2repo/13_external_tools/android-sdk-libsparse-utils/local
LD_LIBRARY_PATH="$TOOLS/lib" "$TOOLS/bin/img2simg" ...
LD_LIBRARY_PATH="$TOOLS/lib" "$TOOLS/bin/simg2img" ...
```

## Verification Results

Tiny disposable ext4 image:

```text
raw.img  SHA-256: 4a9cecc43d50fee339533188f5568dde1230a732b3d3ce9e7293a086b34b2c03
sparse.img SHA-256: 972a8e77c8745869f3089d4b4fded4a9d7a9515cc6a50d4450e880acf5bc7891
raw2.img SHA-256: 4a9cecc43d50fee339533188f5568dde1230a732b3d3ce9e7293a086b34b2c03
cmp raw.img raw2.img: passed
e2fsck -n -f raw2.img: clean
```

Y2 disposable modified raw system image:

```text
Input raw: 12_build_outputs/y2-system-repack-smoke/system_probe_test.raw.img
Sparse output: 12_build_outputs/y2-system-repack-smoke/system_probe_test.sparse.img
Round-trip raw: 12_build_outputs/y2-system-repack-smoke/system_probe_test.roundtrip.raw.img

raw SHA-256: 7a2a1b30be5e46e3d64be773c20fd84dd59d143537169add4988fedab651d419
sparse SHA-256: c823bf21061271f0176bb9be735eae66ef0a793145d8f955c87c6c27c870a66d
round-trip raw SHA-256: 7a2a1b30be5e46e3d64be773c20fd84dd59d143537169add4988fedab651d419

cmp raw round-trip: passed
e2fsck -n -f round-trip raw: clean
```

## Prototype Result

Built offline prototype folder:

```text
12_build_outputs/y2-probe-system-prototype
```

Validation:

- `00_tools/y2_firmware_validator.py --fail-on-critical-diff` passed.
- Only `system.img` differs from official stock.
- Critical restore files remain byte-identical to official stock.
- Prototype `system.img` converts back to raw cleanly.
- `/system/app/Y2Probe.apk` is present and hash-identical to the probe APK.

Safety:

- Do not run SP Flash Tool.
- Do not run MTK write/erase/unlock commands.
- Do not connect this toolchain work to the physical Y2.
- Do not include Rockbox in the first prototype package; keep the first candidate probe-only.
