# Y2 Rockbox System Prototype V11 Launch Marker Build

Date: 2026-07-14

## Physical V10 Result

V10 booted normally to stock UI. The stock file-scan dialog appeared in front of the language selection screen. Rockbox then auto-launched: the screen went black while the stock scan dialog remained visible, and Android returned to stock UI with:

```text
Unfortunately, Rockbox has stopped.
```

Interpretation: the V10 boot receiver, delayed launch service, and activity launch path worked. The failure is after Rockbox launch begins, likely around framebuffer/native startup.

## V11 Purpose

V11 is a diagnostic-only rebuild of the V10 Rockbox package. It adds Java-side marker logging around:

- `BOOT_COMPLETED` receiver entry.
- delayed boot launch service start and `RockboxActivity` launch.
- `RockboxActivity.onCreate`, folder checks, service start, resume/pause/stop/destroy.
- `RockboxService.onCreate`, `doStart`, library load, extraction, config generation, framebuffer callback, and native `main()` entry/return.
- uncaught Java exceptions.

No launcher replacement, root behavior, key behavior, or stock app patching was added.

## Package

```text
12_build_outputs/y2-rockbox-system-prototype-rom-v11-launch-marker.zip
```

Reproducible packaging script:

```text
00_tools/build_y2_rockbox_v11_launch_marker_system.sh
```

SHA-256:

```text
D73C607DB71EA051AC856A6D02FE9FC8163CB30AA037493F7BBD99AA460FF863
```

## Rockbox Artifacts

```text
12_build_outputs/rockbox-android-y2-v11/rockbox-y2-v11-launch-marker.apk
12_build_outputs/rockbox-android-y2-v11/rockbox-y2-v11-launch-marker.zip
```

Hashes:

```text
43CFBDF1C70554F91319D196FA2EF091363721DE3DE10D5E3D7E0FCA2E4AEE80  rockbox-y2-v11-launch-marker.apk
7622AD64E78854B4548241D1C3F887AF93702A91888C298DCAAE331D7951D674  rockbox-y2-v11-launch-marker.zip
```

The APK dumped back out of `system.img` matched the built APK:

```text
43CFBDF1C70554F91319D196FA2EF091363721DE3DE10D5E3D7E0FCA2E4AEE80
```

## Marker File

After flashing and allowing the same boot/autolaunch sequence, connect USB storage and look for:

```text
y2_rockbox_v11_launch_marker.txt
```

Expected easiest location:

```text
F:\y2_rockbox_v11_launch_marker.txt
```

Fallback app-specific copy may also appear under:

```text
F:\Android\data\org.rockbox\files\y2_rockbox_v11_launch_marker.txt
```

The most important final lines are whether the marker reaches:

```text
RockboxService:System.loadLibrary rockbox success
RockboxService:RESULT_INVOKING_MAIN before native main
RockboxService:native main begin
RockboxActivity:framebuffer attached before native main display
UNCAUGHT_EXCEPTION
```

If the last entry is before `native main begin`, the crash is still in Java/service setup. If it reaches `native main begin` and no later Java exception is written, the crash is likely native-side or surface/JNI related.

## Physical V11 Result

V11 was physically flashed on 2026-07-14. Rockbox appeared to launch, then the screen dimmed/timed out. Pressing power returned to the stock language selection screen.

Marker files were found:

```text
F:\y2_rockbox_v11_launch_marker.txt
F:\Android\data\org.rockbox\files\y2_rockbox_v11_launch_marker.txt
```

The root marker was preserved as:

```text
Progress logs/y2_rockbox_v11_launch_marker_physical_fail.txt
```

The marker confirmed:

```text
Y2BootReceiver:onReceive action=android.intent.action.BOOT_COMPLETED
Y2BootLaunchService:launching RockboxActivity
RockboxActivity:onCreate start
RockboxActivity:onResume
RockboxActivity:startRockboxService
RockboxService:onCreate
RockboxService:doStart action=android.intent.action.MAIN rockbox_running=false
RockboxService:System.loadLibrary rockbox begin
```

The final failure was:

```text
java.lang.UnsatisfiedLinkError: Couldn't load rockbox from loader dalvik.system.PathClassLoader[DexPathList[[zip file "/system/app/Rockbox.apk"],nativeLibraryDirectories=[/vendor/lib, /system/lib]]]: findLibrary returned null
```

Interpretation: V11 did not reach native `main()` or framebuffer startup. The immediate blocker is Android 4.4 system-app native library visibility. The APK contains `lib/armeabi/librockbox.so`, but the system-app class loader searched `/vendor/lib` and `/system/lib`, so V12 should install Rockbox's native libraries into `/system/lib` in the firmware image.

## Validation

Validation report:

```text
00_project_docs/Y2_ROCKBOX_SYSTEM_PROTOTYPE_V11_LAUNCH_MARKER_VALIDATION.md
```

Validation result:

```text
Valid Y2 package shape: true
Y2 SP Flash config matches expected full-restore plan: true
Changed files vs official: system.img
Changed critical files vs official: none
```

V11 `system.img`:

```text
04BDEA6F5D377DBB8F23DD9EA9CA733A79C0640C4298AD659AA0527339CA91FE
```

Sparse compatibility:

```text
has_fill_chunks: false
```

Dumped stock launcher remained unchanged:

```text
AD39091E24CB0542FFEBF0D2E922860B3A51EA13B5A2F95233FED159F62CB1BD  MyLauncher.apk
```
