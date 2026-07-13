# Y2 Rockbox System Prototype V12 System Libs Build

Date: 2026-07-14

## Purpose

V12 fixes the V11 physical failure where `System.loadLibrary("rockbox")` could not find `librockbox.so` for `/system/app/Rockbox.apk`.

V11 proved the boot receiver, delayed launch service, `RockboxActivity`, and `RockboxService` all ran. The marker stopped at:

```text
RockboxService:System.loadLibrary rockbox begin
java.lang.UnsatisfiedLinkError: Couldn't load rockbox ... nativeLibraryDirectories=[/vendor/lib, /system/lib]]: findLibrary returned null
```

## V12 Changes

- Kept the V11 Java marker instrumentation.
- Changed the marker file name to:

```text
y2_rockbox_v12_launch_marker.txt
```

- Added `/system/lib/libmisc.so` fallback handling in `RockboxService` when `/data/data/org.rockbox/lib/libmisc.so` is absent.
- Installed only the required bootstrap native libraries into `system.img`:

```text
/lib/librockbox.so
/lib/libmisc.so
```

The V12 builder intentionally does not copy all APK `lib/armeabi/*.so` files because those codec-style names are not needed for the immediate Java library-load blocker and would unnecessarily increase the system partition change surface.

## Package

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v12-system-libs.zip
```

SHA-256:

```text
F23A1578015375911F58C3DD789F93E79A6AC68D364632D6F9417746AA11B3CE
```

Reproducible packaging script:

```text
00_tools/build_y2_rockbox_v12_system_libs.sh
```

## Rockbox Artifacts

```text
12_build_outputs/rockbox-android-y2-v12/rockbox-y2-v12-system-libs.apk
12_build_outputs/rockbox-android-y2-v12/rockbox-y2-v12-system-libs.zip
```

Hashes:

```text
1DA438BBD74ED36132B99C8465130D642EFC89042ACC55B6BB292022F0E0C9CC  rockbox-y2-v12-system-libs.apk
E32FED89920D7077869B439F4D0235F79D2AAEDD51E5947261E5F7FE63672FDF  rockbox-y2-v12-system-libs.zip
```

## Local Validation

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V12_SYSTEM_LIBS_VALIDATION.md
```

Validation result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed files vs official: system.img
Changed critical files vs official: none
```

V12 `system.img`:

```text
BCB4A27D7797DE14BE9AC6CFEECD4578800C56C9AC3C61CE64A322EFA6F94895
```

Sparse compatibility:

```text
has_fill_chunks: false
```

Self-audit checks:

- Dumped `/app/Rockbox.apk` from `system.raw.img` matched the V12 APK hash.
- Dumped `/lib/librockbox.so` from `system.raw.img` matched the APK `librockbox.so`.
- Dumped `/lib/libmisc.so` from `system.raw.img` matched the APK `libmisc.so`.
- Both installed system libraries are mode `0644`.
- `e2fsck -n -f` passed on the modified raw system image.
- Final flash zip contains the same required firmware files as prior validated packages, with only `system.img` changed.

## Physical Test Expectation

After flashing V12, connect USB storage after the launch/crash or successful launch and look for:

```text
F:\y2_rockbox_v12_launch_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v12_launch_marker.txt
```

V12 should get past:

```text
RockboxService:System.loadLibrary rockbox success
```

If it fails later, preserve the marker before changing builds.
